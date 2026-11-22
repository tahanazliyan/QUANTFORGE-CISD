#requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-fA-F]{40}$')][string]$CommitSha,
    [Parameter(Mandatory)][string]$ValidationReportPath,
    [Parameter(Mandatory)][string]$ContextReportId,
    [Parameter(Mandatory)][string]$ModelAReportId,
    [Parameter(Mandatory)][string]$ModelBReportId
)

$ErrorActionPreference = "Stop"

$TerminalRoot = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB"
$ControlDir = Join-Path $TerminalRoot "MQL5\HERMES\00_CONTROL_CENTER"
$MasterPath = Join-Path $ControlDir "QUANTFORGE_AI_Master_Context_and_Roadmap_FA.md"
$ChecklistPath = Join-Path $ControlDir "QUANTFORGE_AI_Execution_Checklist_FA.md"

if (-not (Test-Path -LiteralPath $MasterPath -PathType Leaf) -or
    -not (Test-Path -LiteralPath $ChecklistPath -PathType Leaf)) {
    Write-Output "CONTROL_DOCS_UPDATE_SKIPPED: one or both HERMES control documents were not found."
    Write-Output "Expected directory: $ControlDir"
    exit 0
}

$VerifiedAt = [DateTime]::UtcNow.ToString("o")
$Marker = "<!-- QF-RP07-PHASE5B4-VALIDATED-$($CommitSha.ToLowerInvariant()) -->"
$Section = @"
$Marker
## QUANTFORGE CISD — ثبت اعتبارسنجی محلی Phase 5B4

- وضعیت: **PHASE5B4_IMPLEMENTATION_VALIDATION_PASSED**
- زمان تأیید (UTC): $VerifiedAt
- شاخه: assistant/direct-development
- Commit محلی تأییدشده: $($CommitSha.ToLowerInvariant())
- گزارش اصلی: $ValidationReportPath
- Validation Context: $ContextReportId
- Model A: $ModelAReportId
- Model B: $ModelBReportId
- رفتار Fail-Closed: Bundle خالی با وضعیت BLOCKED رد شد.
- دامنه تأیید: Context Resolver و مسیرهای مثبت Model A/B و تست‌های واحد Phase 5B4.
- خارج از دامنه: اعتبارسنجی مثبت کامل C1/C2، انطباق کامل متخصصان RP-01 تا RP-06، کامپایل EA، Strategy Tester و مجوز معامله زنده.

### گام بعدی
تکمیل بسته‌های مثبت/منفی C1 و C2، سپس ممیزی تخصصی RP-01 تا RP-06 و در نهایت طراحی/اعتبارسنجی Adapter داده MT5. هیچ‌یک از نتایج این مرحله مجوز اجرای معامله نیست.
"@

function Read-TextWithDetectedEncoding {
    param([Parameter(Mandatory)][string]$Path)
    $Reader = [System.IO.StreamReader]::new($Path, [System.Text.Encoding]::UTF8, $true)
    try {
        $Content = $Reader.ReadToEnd()
        $Encoding = $Reader.CurrentEncoding
    }
    finally {
        $Reader.Dispose()
    }
    [pscustomobject]@{ Content = $Content; Encoding = $Encoding }
}

$Targets = @($MasterPath, $ChecklistPath)
$Backups = @{}
foreach ($Target in $Targets) {
    $Stamp = [DateTime]::UtcNow.ToString("yyyyMMdd_HHmmss_fff")
    $Backup = "$Target.phase5b4.$Stamp.bak"
    [System.IO.File]::Copy($Target, $Backup, $false)
    $Backups[$Target] = $Backup
}

try {
    foreach ($Target in $Targets) {
        $ReadResult = Read-TextWithDetectedEncoding -Path $Target
        if ($ReadResult.Content.Contains($Marker)) {
            Write-Output "ALREADY_RECORDED: $Target"
            continue
        }
        $Updated = $ReadResult.Content.TrimEnd() + [Environment]::NewLine + [Environment]::NewLine + $Section + [Environment]::NewLine
        [System.IO.File]::WriteAllText($Target, $Updated, $ReadResult.Encoding)
    }

    foreach ($Target in $Targets) {
        $Verified = (Read-TextWithDetectedEncoding -Path $Target).Content
        if (-not $Verified.Contains($Marker) -or -not $Verified.Contains($CommitSha.ToLowerInvariant())) {
            throw "Control document verification failed: $Target"
        }
    }

    Write-Output "CONTROL_DOCS_UPDATE_PASSED"
    foreach ($Target in $Targets) {
        Write-Output "UPDATED: $Target"
        Write-Output "BACKUP: $($Backups[$Target])"
    }
}
catch {
    foreach ($Target in $Targets) {
        $Backup = $Backups[$Target]
        if (Test-Path -LiteralPath $Backup -PathType Leaf) {
            [System.IO.File]::Copy($Backup, $Target, $true)
        }
    }
    throw
}
