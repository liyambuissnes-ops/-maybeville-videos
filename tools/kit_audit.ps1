# Maybeville kit audit (bug guard step 8, Dec 10, 2026): every public move in kit/library/motions.py + handling.py,
# played in 5 rooms (living, kitchen_day, boy_bedroom, stairs, backyard), scanned for POP / CLIP / ROOM / POSE bugs.
# No render. Writes plans/AUDIT.md (move x room: OK / BUGS + worst finding, worst first).
#   powershell -ExecutionPolicy Bypass -File tools\kit_audit.ps1                 (all: ~1-2 h, 2 Blenders at once)
#   powershell -ExecutionPolicy Bypass -File tools\kit_audit.ps1 -Only living_pair*   (some stories)
#   powershell -ExecutionPolicy Bypass -File tools\kit_audit.ps1 -Resume         (skip stories that already have a scan)
#   powershell -ExecutionPolicy Bypass -File tools\kit_audit.ps1 -ReportOnly     (just rebuild plans/AUDIT.md)
# Steps: 1 tools/audit/gen_audit.py writes kit/stories/audit/<room>_<group>/story.py + audit.json (frame windows per move)
#        2 tools/bug_check.ps1 -Step 2 on them (Jobs at once), every scan line kept (SCAN_LINES=2000) in scan.txt
#        3 tools/audit/report.py -> plans/AUDIT.md
# New move in the kit? Add it to the tables in tools/audit/gen_audit.py (else AUDIT.md lists it under 'Not covered').
# New room? blender -b --factory-startup -P tools/audit/probe_rooms.py -- tools/audit/free_spots.json <room>
param(
  [string]$Only = "*",
  [int]$Jobs = 2,
  [int]$Step = 2,
  [switch]$Resume,
  [switch]$ReportOnly,
  [switch]$NoGen
)
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$py = "C:\Program Files\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe"
$aud = Join-Path $root "kit\stories\audit"
$logs = Join-Path $root "tools\audit\logs"
New-Item -ItemType Directory -Force $logs | Out-Null

if (-not $ReportOnly) {
  if (-not $NoGen -and -not $Resume -and $Only -eq "*") {
    & $py (Join-Path $root "tools\audit\gen_audit.py") | Select-Object -Last 1
  }
  $files = Get-ChildItem (Join-Path $aud "$Only\story.py") | ForEach-Object { $_.FullName }
  if ($Resume) {
    $files = $files | Where-Object { $sf = Join-Path (Split-Path $_) "scan.txt"; -not ((Test-Path $sf) -and (Select-String -Path $sf -Pattern "^SCAN " -Quiet)) }   # (a missing scan.txt used to count as done)
  }
  if (-not $files) { Write-Host "nothing to run"; } else {
    # balance the jobs by cost (frames x people, from the story text), longest first
    $cost = @{}
    foreach ($f in $files) {
      $t = Get-Content $f -Raw
      $fr = [int]([regex]::Match($t, "frames=(\d+)").Groups[1].Value)
      $np = ([regex]::Matches($t, "'id': ")).Count
      $cost[$f] = 60 + 0.1 * $fr * [math]::Max(1, $np) * [math]::Max(1, $np / 2)
    }
    $lists = @(); for ($i = 0; $i -lt $Jobs; $i++) { $lists += , (New-Object System.Collections.ArrayList); }
    $load = @(0.0) * $Jobs
    foreach ($f in ($files | Sort-Object { - $cost[$_] })) {
      $k = 0; for ($j = 1; $j -lt $Jobs; $j++) { if ($load[$j] -lt $load[$k]) { $k = $j } }   # (IndexOf int vs double min gave -1: every story went to the last job)
      [void]$lists[$k].Add($f); $load[$k] += $cost[$f]
    }
    Write-Host ("{0} stories, {1} jobs, ~{2:N0} min" -f $files.Count, $Jobs, (($load | Measure-Object -Maximum).Maximum / 60))
    $env:SCAN_LINES = "2000"
    $procs = @()
    for ($i = 0; $i -lt $Jobs; $i++) {
      if ($lists[$i].Count -eq 0) { continue }
      $argl = @("-ExecutionPolicy", "Bypass", "-File", (Join-Path $root "tools\bug_check.ps1"), "-Step", "$Step") + ($lists[$i] | ForEach-Object { "`"$_`"" })
      $procs += Start-Process powershell -ArgumentList $argl -NoNewWindow -PassThru `
        -RedirectStandardOutput (Join-Path $logs "job$i.log") -RedirectStandardError (Join-Path $logs "job$i.err")
    }
    $procs | Wait-Process
    Remove-Item Env:SCAN_LINES -ErrorAction SilentlyContinue
  }
}
& $py (Join-Path $root "tools\audit\report.py")
