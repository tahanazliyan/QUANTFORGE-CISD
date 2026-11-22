#requires -Version 7.0
[CmdletBinding()]
param(
    [ValidatePattern('^[0-9a-fA-F]{40}$')]
    [string]$CommitSha = "cecaddd7e6161d607a779e1ba0216a50a9115bdd",
    [string]$ValidationReportPath = "",
    [string]$ValidationTimestampUtc = "2026-11-22T13:50:36.1236001Z",
    [ValidatePattern('^[0-9a-f]{64}$')]
    [string]$C1ReportId = "1536db26d94a2710c33895ff2afb63027ec77a6f21d5069927e0d316f796d895",
    [ValidatePattern('^[0-9a-f]{64}$')]
    [string]$C2ReportId = "beb8b6009c81b8c188e596029163c8dcad98f7812065d8a89e67eec8098e6e4c"
)

$ErrorActionPreference = "Stop"
$CommitSha = $CommitSha.ToLowerInvariant()
$C1ReportId = $C1ReportId.ToLowerInvariant()
$C2ReportId = $C2ReportId.ToLowerInvariant()

$TerminalRoot = Join-Path $env:APPDATA "MetaQuotes\Terminal\065434634B76DD288A1DDF20131E8DDB"
$ControlDir = Join-Path $TerminalRoot "MQL5\HERMES\00_CONTROL_CENTER"
$MasterPath = Join-Path $ControlDir "QUANTFORGE_AI_Master_Context_and_Roadmap_FA.md"
$ChecklistPath = Join-Path $ControlDir "QUANTFORGE_AI_Execution_Checklist_FA.md"

foreach ($RequiredPath in @($MasterPath, $ChecklistPath)) {
    if (-not (Test-Path -LiteralPath $RequiredPath -PathType Leaf)) {
        throw "Required HERMES control document not found: $RequiredPath"
    }
}

$Marker = "<!-- QF-RP07-PHASE5B5-VALIDATED-$CommitSha -->"
$ReportLine = ""
if (-not [string]::IsNullOrWhiteSpace($ValidationReportPath)) {
    $ReportLine = "- فایل گزارش محلی: $ValidationReportPath" + [Environment]::NewLine
}

$Section = @"
$Marker
## QUANTFORGE CISD — ثبت اعتبارسنجی محلی Phase 5B5

- وضعیت: **PHASE5B5_C1_C2_END_TO_END_VALIDATION_PASSED**
- زمان گزارش اعتبارسنجی (UTC): $ValidationTimestampUtc
- شاخه: assistant/direct-development
- Commit محلی تأییدشده: $CommitSha
- وضعیت Sync در آغاز اجرا: SYNCED
- Working Tree در آغاز اجرا: CLEAN
$ReportLine- پیش‌نیاز Phase 4F: موفق؛ Schema 36/36 مثبت و 58/58 منفی، Phase 4E برابر 13/13 و JCS/Identity برابر 21/21.
- پیش‌نیاز Phase 5B3: موفق؛ Evidence Schema برابر 15/15 مثبت و 37/37 منفی، Hash tests برابر 22/22.
- پیش‌نیاز Phase 5B4: موفق؛ Cross-Record Resolver برابر 63/63.
- Phase 5B4 Positive Context: CROSS_RECORD_VALIDATION_PASSED؛ یک Context، 16 رکورد، صفر Error و Blocker.
- Phase 5B4 Model A/B smoke: هر دو VERIFIED؛ این وضعیت فقط به Fixtureهای قطعی همان مرحله تعلق دارد.
- Phase 5B4 Empty Bundle: با کدهای CONTEXT_REQUEST_REQUIRED و VALIDATION_CONTEXT_REQUIRED به‌صورت مورد انتظار BLOCKED شد.
- Phase 5B5 End-to-End tests: 11/11 موفق.
- Model C1: CROSS_RECORD_VALIDATION_PASSED؛ Qualification برابر VERIFIED؛ صفر Finding.
- Model C1 Report ID: qf-cisd-cross-record:sha256:$C1ReportId
- Model C2: CROSS_RECORD_VALIDATION_PASSED؛ Qualification برابر VERIFIED؛ صفر Finding.
- Model C2 Report ID: qf-cisd-cross-record:sha256:$C2ReportId
- Error / Blocker در دو مسیر مثبت C1/C2: صفر.
- دامنه تأیید: رفتار Resolver و Qualification Fixtureهای قطعی C1/C2 با شواهد H1 و MSS مطابق مسیر هر مدل.
- خارج از دامنه: ارتقای Specialistهای RP-01 تا RP-06، اعتبار تجربی/سودآوری استراتژی، کامپایل EA، Strategy Tester، Backtest، اتصال Broker، AutoTrading و معامله زنده.

### گام بعدی
اجرای ممیزی مستقل انطباق Specialistهای RP-01 تا RP-06 بر پایه قراردادها، Invariantها و آزمون‌های مثبت/منفی. هیچ Specialistی صرفاً بر اساس Qualificationهای C1/C2 ارتقا نمی‌یابد. پس از بستن Gapها و Regressionهای مرتبط، طراحی MT5 Data Adapter بررسی می‌شود. این ثبت به‌هیچ‌وجه مجوز معامله زنده نیست.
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
    $Backup = "$Target.phase5b5.$Stamp.bak"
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
        $Updated = $ReadResult.Content.TrimEnd() + [Environment]::NewLine +
            [Environment]::NewLine + $Section + [Environment]::NewLine
        [System.IO.File]::WriteAllText($Target, $Updated, $ReadResult.Encoding)
    }

    foreach ($Target in $Targets) {
        $Verified = (Read-TextWithDetectedEncoding -Path $Target).Content
        foreach ($RequiredText in @(
            $Marker,
            $CommitSha,
            "PHASE5B5_C1_C2_END_TO_END_VALIDATION_PASSED",
            $C1ReportId,
            $C2ReportId,
            "11/11",
            "RP-01 تا RP-06"
        )) {
            if (-not $Verified.Contains($RequiredText)) {
                throw "Control document verification failed for '$RequiredText': $Target"
            }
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
