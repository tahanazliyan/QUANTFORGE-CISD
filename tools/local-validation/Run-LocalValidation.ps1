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

$CollectedOutput += "=== QUANTFORGE CISD METAEDITOR COMPILATION ==="
$CompileScript = Join-Path $Here "compile_ea.py"
$argsList = @($CompileScript, "--repo", $RepoPath)
if ($MetaEditorPath) { $argsList += @("--metaeditor", $MetaEditorPath) }

$CompileOutput = & $PythonPath @argsList 2>&1
$CompileExit = $LASTEXITCODE
$CollectedOutput += ($CompileOutput | Out-String).TrimEnd()
$CompileStatus = if ($CompileExit -eq 0) { "COMPILE_PROCESS_EXIT_ZERO" } else { "COMPILE_PROCESS_NONZERO" }
$CollectedOutput += "SchemaStatus: $SchemaStatus"
$CollectedOutput += "CompileProcessStatus: $CompileStatus"

$Summary = $CollectedOutput -join [Environment]::NewLine
Write-Output $Summary
try { Set-Clipboard -Value $Summary } catch {}

if ($CompileExit -ne 0) {
    Write-Warning "Compilation did not pass. Inspect the compiler report and log under %LOCALAPPDATA%\QUANTFORGE-CISD\validation."
}
exit $CompileExit
