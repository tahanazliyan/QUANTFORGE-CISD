[CmdletBinding()]
param(
    [string]$RepoPath = $(if ($env:QUANTFORGE_CISD_HOME) { $env:QUANTFORGE_CISD_HOME } else { Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB\MQL5\Experts\QUANTFORGE-CISD" }),
    [string]$Branch = "assistant/direct-development"
)
$ErrorActionPreference = "Stop"
function Invoke-Git {
    param([string[]]$GitArgs)

    # Windows PowerShell 5.1 can promote redirected native stderr records to
    # terminating errors when ErrorActionPreference is Stop. Keep the native
    # invocation non-terminating and make the actual Git exit code authoritative.
    $PreviousErrorActionPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        $output = @(& git @GitArgs 2>&1)
        $code = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $PreviousErrorActionPreference
    }

    $outputText = ($output | ForEach-Object { $_.ToString() }) -join [Environment]::NewLine
    if ($code -ne 0) {
        throw ("Git failed (" + $code + "): " + $outputText)
    }

    return $outputText.Trim()
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "Git CLI is not installed or not available in PATH." }
if (-not $env:APPDATA) { throw "APPDATA is unavailable; set QUANTFORGE_CISD_HOME explicitly." }
$RepoPath = [System.IO.Path]::GetFullPath($RepoPath)
$Parent = Split-Path -Parent $RepoPath
if (-not (Test-Path -LiteralPath $Parent)) { New-Item -ItemType Directory -Path $Parent -Force | Out-Null }

if (-not (Test-Path -LiteralPath (Join-Path $RepoPath ".git"))) {
    if (Test-Path -LiteralPath $RepoPath) {
        $items = @(Get-ChildItem -LiteralPath $RepoPath -Force -ErrorAction SilentlyContinue)
        if ($items.Count -gt 0) { throw "Destination exists and is not an empty Git repository. No files changed: $RepoPath" }
    } else { New-Item -ItemType Directory -Path $RepoPath -Force | Out-Null }
    Write-Host "Cloning private repository branch $Branch ..."
    Invoke-Git -GitArgs @("clone", "--branch", $Branch, "--single-branch", "https://github.com/tahanazliyan/QUANTFORGE-CISD.git", $RepoPath) | Out-Host
}
$remote = Invoke-Git -GitArgs @("-C", $RepoPath, "remote", "get-url", "origin")
if ($remote -notmatch "github\.com[:/]tahanazliyan/QUANTFORGE-CISD(\.git)?$") { throw "Unexpected origin URL. Sync refused: $remote" }
$status = Invoke-Git -GitArgs @("-C", $RepoPath, "status", "--porcelain")
if ($status) { throw "Working tree is dirty. Sync aborted to protect local changes. Review with: git -C $RepoPath status" }
$current = Invoke-Git -GitArgs @("-C", $RepoPath, "branch", "--show-current")
if ($current -and $current -ne $Branch) { throw "Current branch '$current' differs from expected '$Branch'. No automatic branch switch." }
Invoke-Git -GitArgs @("-C", $RepoPath, "fetch", "origin", $Branch) | Out-Host
if (-not $current) {
    Invoke-Git -GitArgs @("-C", $RepoPath, "checkout", "-b", $Branch, "--track", "origin/$Branch") | Out-Host
} else {
    Invoke-Git -GitArgs @("-C", $RepoPath, "pull", "--ff-only", "origin", $Branch) | Out-Host
}
$head = Invoke-Git -GitArgs @("-C", $RepoPath, "rev-parse", "HEAD")
$subject = Invoke-Git -GitArgs @("-C", $RepoPath, "log", "-1", "--pretty=%s")
$result = [PSCustomObject]@{ Status="SYNCED"; Repository="tahanazliyan/QUANTFORGE-CISD"; Branch=$Branch; RepoPath=$RepoPath; Commit=$head; CommitSubject=$subject; WorkingTree="CLEAN" }
$result | Format-List
try { Set-Clipboard -Value ($result | Format-List | Out-String) } catch {}
