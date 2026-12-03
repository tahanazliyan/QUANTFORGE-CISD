[CmdletBinding()]
param(
    [string]$RepoPath = $(if ($env:QUANTFORGE_CISD_HOME) { $env:QUANTFORGE_CISD_HOME } else { Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD" }),
    [string]$MetaEditorPath = $env:QUANTFORGE_METAEDITOR,
    [switch]$SkipSync
)

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not $SkipSync) {
    & (Join-Path $Here "Sync-Repository.ps1") -RepoPath $RepoPath
    if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { throw "Repository synchronization failed." }
}

# Schema validation must use the dedicated isolated environment.
# Do not fall back to global Python: that would make validation environment-dependent.
$SchemaVenvPython = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\schema-venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $SchemaVenvPython -PathType Leaf)) {
    $BlockedOutput = @(
        "Status: BLOCKED_ISOLATED_SCHEMA_ENVIRONMENT_MISSING"
        "ExpectedPython: $SchemaVenvPython"
        "GlobalPythonFallback: DISABLED"
        "Create the environment and install dependencies with:"
        "python -m venv `"$env:LOCALAPPDATA\QUANTFORGE-CISD\schema-venv`""
        "& `"$env:LOCALAPPDATA\QUANTFORGE-CISD\schema-venv\Scripts\python.exe`" -m pip install -r `"$RepoPath\tools\cisd-validation\requirements-schema.txt`""
    ) -join [Environment]::NewLine
    Write-Output $BlockedOutput
    try { Set-Clipboard -Value $BlockedOutput } catch {}
    exit 2
}
$PythonPath = $SchemaVenvPython
$PythonEnvironment = "ISOLATED_SCHEMA_VENV"

$SchemaValidator = Join-Path $RepoPath "tools\cisd-validation\validate_schema.py"
$SchemaRequirements = Join-Path $RepoPath "tools\cisd-validation\requirements-schema.txt"
if (-not (Test-Path -LiteralPath $SchemaValidator -PathType Leaf)) {
    throw "Schema validator not found: $SchemaValidator"
}
if (-not (Test-Path -LiteralPath $SchemaRequirements -PathType Leaf)) {
    throw "Schema validation requirements file not found: $SchemaRequirements"
}

$CollectedOutput = @()
$CollectedOutput += "=== QUANTFORGE CISD SCHEMA VALIDATION ==="
$CollectedOutput += "Python: $PythonPath"
$CollectedOutput += "PythonEnvironment: $PythonEnvironment"

$DependencyOutput = & $PythonPath -c "import jsonschema; print('jsonschema dependency available')" 2>&1
$DependencyExit = $LASTEXITCODE
if ($DependencyExit -ne 0) {
    $BlockedOutput = @(
        "Status: BLOCKED_SCHEMA_DEPENDENCY_MISSING"
        "Python: $PythonPath"
        "Install the schema validator dependency with:"
        "python -m pip install -r tools\cisd-validation\requirements-schema.txt"
        ""
        ($DependencyOutput | Out-String).TrimEnd()
    ) -join [Environment]::NewLine
    Write-Output $BlockedOutput
    try { Set-Clipboard -Value $BlockedOutput } catch {}
    exit 2
}

$SchemaOutput = & $PythonPath $SchemaValidator 2>&1
$SchemaExit = $LASTEXITCODE
$SchemaText = ($SchemaOutput | Out-String).TrimEnd()
$CollectedOutput += $SchemaText
$SchemaStatus = if ($SchemaExit -eq 0) { "SCHEMA_VALIDATION_PASSED" } else { "SCHEMA_VALIDATION_FAILED" }
$CollectedOutput += "SchemaStatus: $SchemaStatus"
$CollectedOutput += ""

if ($SchemaExit -ne 0) {
    $Summary = $CollectedOutput -join [Environment]::NewLine
    Write-Output $Summary
    try { Set-Clipboard -Value $Summary } catch {}
    exit $SchemaExit
}

# Phase 4E semantic unit tests and coherent multi-event bundle run only after schema passes.
$CollectedOutput += "=== QUANTFORGE CISD PHASE 4E SEMANTIC UNIT TESTS ==="
$SemanticTests = Join-Path $RepoPath "tools\cisd-validation\test_validate_semantics.py"
$SemanticValidator = Join-Path $RepoPath "tools\cisd-validation\validate_semantics.py"
$SemanticBundle = Join-Path $RepoPath "tools\cisd-validation\semantic_smoke_bundle.json"
$SemanticReportPath = Join-Path $env:LOCALAPPDATA "QUANTFORGE-CISD\validation\RP07_SemanticValidation_Latest.json"
New-Item -ItemType Directory -Force -Path (Split-Path -Parent $SemanticReportPath) | Out-Null

foreach ($RequiredPath in @($SemanticTests, $SemanticValidator, $SemanticBundle)) {
    if (-not (Test-Path -LiteralPath $RequiredPath -PathType Leaf)) {
        $CollectedOutput += "SemanticStatus: BLOCKED_REQUIRED_FILE_MISSING"
        $CollectedOutput += "MissingPath: $RequiredPath"
        $Summary = $CollectedOutput -join [Environment]::NewLine
        Write-Output $Summary
        try { Set-Clipboard -Value $Summary } catch {}
        exit 2
    }
}

$TestOutput = & $PythonPath -m unittest discover -s (Join-Path $RepoPath "tools\cisd-validation") -p "test_*.py" 2>&1
$TestExit = $LASTEXITCODE
$CollectedOutput += ($TestOutput | Out-String).TrimEnd()
$CollectedOutput += "SemanticUnitTestExit: $TestExit"
if ($TestExit -ne 0) {
    $CollectedOutput += "SemanticStatus: SEMANTIC_UNIT_TESTS_FAILED"
    $Summary = $CollectedOutput -join [Environment]::NewLine
    Write-Output $Summary
    try { Set-Clipboard -Value $Summary } catch {}
    exit 1
}

$CollectedOutput += "=== QUANTFORGE CISD PHASE 4E SEMANTIC BUNDLE VALIDATION ==="
$SemanticOutput = & $PythonPath $SemanticValidator --bundle $SemanticBundle --report $SemanticReportPath 2>&1
$SemanticExit = $LASTEXITCODE
$CollectedOutput += ($SemanticOutput | Out-String).TrimEnd()
$SemanticStatus = switch ($SemanticExit) {
    0 { "SEMANTIC_VALIDATION_PASSED" }
    1 { "SEMANTIC_VALIDATION_FAILED" }
    2 { "SEMANTIC_VALIDATION_BLOCKED" }
    default { "SEMANTIC_VALIDATION_UNCLASSIFIED_EXIT_$SemanticExit" }
}
$CollectedOutput += "SemanticStatus: $SemanticStatus"
$CollectedOutput += "SemanticReport: $SemanticReportPath"
if ($SemanticExit -ne 0) {
    $Summary = $CollectedOutput -join [Environment]::NewLine
    Write-Output $Summary
    try { Set-Clipboard -Value $Summary } catch {}
    exit $SemanticExit
}

$CollectedOutput += "=== QUANTFORGE CISD METAEDITOR COMPILATION ==="
$CompileScript = Join-Path $Here "compile_ea.py"
$argsList = @($CompileScript, "--repo", $RepoPath)
if ($MetaEditorPath) { $argsList += @("--metaeditor", $MetaEditorPath) }

$CompileOutput = & $PythonPath @argsList 2>&1
$CompileExit = $LASTEXITCODE
$CollectedOutput += ($CompileOutput | Out-String).TrimEnd()
$CompileStatus = switch ($CompileExit) {
    0 { "COMPILE_PASSED" }
    1 { "COMPILE_FAILED" }
    2 { "COMPILE_BLOCKED" }
    3 { "COMPILE_INDETERMINATE" }
    4 { "COMPILE_RUNNER_ERROR" }
    default { "COMPILE_UNCLASSIFIED_EXIT_$CompileExit" }
}
$CollectedOutput += "SchemaStatus: $SchemaStatus"
$CollectedOutput += "CompileStatus: $CompileStatus"

$Summary = $CollectedOutput -join [Environment]::NewLine
Write-Output $Summary
try { Set-Clipboard -Value $Summary } catch {}

switch ($CompileExit) {
    0 { exit 0 }
    1 {
        Write-Warning "MetaEditor reported compilation errors. Inspect the compiler report and log under %LOCALAPPDATA%\QUANTFORGE-CISD\validation."
        exit 1
    }
    2 {
        Write-Host "Compilation was not attempted or could not start because a prerequisite is unavailable. This is a BLOCKED state, not a compiler failure."
        exit 2
    }
    3 {
        Write-Warning "Compiler result is indeterminate. Inspect the compiler report and log under %LOCALAPPDATA%\QUANTFORGE-CISD\validation."
        exit 3
    }
    default {
        Write-Warning "The compile runner encountered an internal or unclassified error."
        exit 4
    }
}
