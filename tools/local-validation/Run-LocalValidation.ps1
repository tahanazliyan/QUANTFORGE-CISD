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
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Python was not found in PATH." }
$argsList = @((Join-Path $Here "compile_ea.py"), "--repo", $RepoPath)
if ($MetaEditorPath) { $argsList += @("--metaeditor", $MetaEditorPath) }
$output = & python @argsList 2>&1
$code = $LASTEXITCODE
$output | ForEach-Object { Write-Output $_ }
try { Set-Clipboard -Value ($output | Out-String) } catch {}
if ($code -ne 0) { Write-Warning "Validation did not pass. Inspect JSON and compiler logs in %LOCALAPPDATA%\QUANTFORGE-CISD\validation." }
exit $code
