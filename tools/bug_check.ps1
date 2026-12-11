# Maybeville bug checker: scan story files for bugs WITHOUT rendering (Dec 10, 2026). 0% Claude usage to run.
#   powershell -File tools\bug_check.ps1 kit\stories\test_hug_gap\story.py
#   powershell -File tools\bug_check.ps1 kit\stories\test_*\story.py      (many at once)
# Finds: POP (a joint jumps between frames), CLIP (body inside body, heads touching),
#        ROOM (body inside furniture/walls), POSE (broken neck, spine, elbow/knee bent backwards).
# Each story gets scan.txt next to it. Last line per story: OK or BUGS.  Takes ~30-60 s per story.
# Options: -Step 2 (check every 2nd frame, faster)  -Measure (LIMITS=0: don't auto-fix necks, show the raw pose)
param(
  [Parameter(Mandatory = $true, ValueFromRemainingArguments = $true)][string[]]$Stories,
  [int]$Step = 1,
  [switch]$Measure
)
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$run = Join-Path $root "kit\story_run.py"
$tmp = Join-Path $env:TEMP "maybeville_scan"
$files = foreach ($s in $Stories) { Get-ChildItem $s -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName } }
if (-not $files) { Write-Host "No story files found: $Stories"; exit 1 }
$env:SCAN = "1"; $env:CSTEP = "$Step"
if ($Measure) { $env:LIMITS = "0" } else { Remove-Item Env:LIMITS -ErrorAction SilentlyContinue }
$bad = 0
foreach ($f in $files) {
  $name = Split-Path -Leaf (Split-Path -Parent $f)
  $out = & $bl -b --factory-startup -P $run -- $f $tmp 2>&1 | ForEach-Object { "$_" }
  $hits = $out | Where-Object { $_ -match '^(POP|CLIP|ROOM|POSE|SCAN|STAIRS)' -or $_ -match 'Traceback|Error:' }
  $hits | Out-File (Join-Path (Split-Path -Parent $f) "scan.txt") -Encoding utf8
  $sum = $hits | Where-Object { $_ -match '^SCAN' } | Select-Object -Last 1
  $ok = $sum -match 'pops=0 clips=0 room=0 poses=0'
  if (-not $ok) { $bad++ }
  Write-Host ""
  Write-Host ("== {0}  {1}" -f $name, $(if ($ok) { "OK" } elseif ($sum) { "BUGS" } else { "CRASHED (see scan.txt)" }))
  $hits | Select-Object -First 12 | ForEach-Object { Write-Host "   $_" }
}
Remove-Item Env:SCAN, Env:CSTEP -ErrorAction SilentlyContinue
Write-Host ""
Write-Host "$($files.Count) stories, $bad with bugs"
exit $(if ($bad) { 2 } else { 0 })
