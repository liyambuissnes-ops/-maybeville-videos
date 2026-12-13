# Maybeville: several story folders (one per shot) -> ONE 1080x1920 MP4 with captions + label across the whole video +
# one sound.wav. Costs 0% Claude usage to run.
#   powershell -File tools\join_shots.ps1 -Video <name>            (shots already rendered with make_video.ps1)
#   powershell -File tools\join_shots.ps1 -Video <name> -Render    (scan every shot, stop on any bug, then render)  -AllowClips = join anyway
# Setup: kit\stories\<name>\video.py with VIDEO = dict(shots=[...], text=dict(...)) (see tools\join_shots.py), or just
#        folders kit\stories\<name>_s1, <name>_s2 ... plus kit\stories\<name>\text.json. Put sound.wav in kit\stories\<name>\.
# Output in kit\stories\<name>\: frames\ (linked), <name>.mp4, <name>_sheet.png (first + last frame of every shot), shots.txt
param(
  [Parameter(Mandatory = $true)][string]$Video,
  [switch]$Render,
  [int]$Samples = 0,
  [switch]$AllowClips
)
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
$vd = Join-Path $root "kit\stories\$Video"
New-Item -ItemType Directory -Force $vd | Out-Null
$log = Join-Path $vd "log.txt"
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
"== join $Video  $(Get-Date)" | Out-File $log -Encoding utf8
function Invoke-Blender([string[]]$a) {
  & $bl @a 2>&1 | Tee-Object -Variable out | Out-File $log -Append -Encoding utf8
  if ($LASTEXITCODE -ne 0) { Write-Host "Blender failed, see $log"; exit 1 }
  return $out
}
$t = Get-Date

# shot list = video.py order (same rule as join_shots.py)
$list = & $bl -b --factory-startup --python-expr "import runpy,os,glob;vd=r'$vd';p=os.path.join(vd,'video.py');V=runpy.run_path(p)['VIDEO'] if os.path.exists(p) else {};s=V.get('shots') or sorted(os.path.basename(x) for x in glob.glob(vd+'_*') if os.path.isdir(x));print('SHOTLIST '+'|'.join((x['story'] if isinstance(x,dict) else x if isinstance(x,str) else x[0]) for x in s))" 2>$null
$shots = (($list | Select-String "^SHOTLIST (.*)").Matches.Groups[1].Value) -split '\|'
$run = Join-Path $root "kit\story_run.py"

if ($Render) {      # scan EVERY shot first, so a bad shot stops the job before anything renders
  foreach ($s in $shots) {
    Write-Host "== scan shot $s"
    $sd = Join-Path $root "kit\stories\$s"
    $env:SCAN = "1"
    $o = Invoke-Blender @("-b", "--factory-startup", "-P", $run, "--", (Join-Path $sd "story.py"), (Join-Path $sd "frames"))
    Remove-Item Env:SCAN
    ($o | Select-String "^(POP|CLIP|ROOM|POSE|SCAN) ") | ForEach-Object { $_.Line } | Out-File (Join-Path $sd "scan.txt") -Encoding utf8
  }
}

# bug guard: every shot needs a clean scan (make_video.ps1 writes scan.txt) before anything is joined
foreach ($s in $shots) {
  $sf = Join-Path $root "kit\stories\$s\scan.txt"
  if (-not (Test-Path $sf)) { if (-not $AllowClips) { Write-Host "STOP: shot $s has no scan.txt (run make_video.ps1 on it, or -AllowClips)"; exit 2 } ; continue }
  $sl = (Get-Content $sf | Select-String "^SCAN pops=(\d+) clips=(\d+) room=(\d+) poses=(\d+)")
  if (-not $sl) { if (-not $AllowClips) { Write-Host "STOP: the scan of shot $s did not finish (see $log)"; exit 2 } ; continue }
  $g = $sl.Matches[0].Groups
  $bad = [int]$g[1].Value + [int]$g[2].Value + [int]$g[3].Value + [int]$g[4].Value
  Write-Host "shot $s : $($sl.Line)"
  if ($bad -gt 0 -and -not $AllowClips) { Write-Host "STOP: shot $s has pops / clips / room / poses (see $sf, or -AllowClips)"; exit 2 }
}

if ($Render) {
  foreach ($s in $shots) {
    Write-Host "== render shot $s"
    $mv = @("-ExecutionPolicy", "Bypass", "-File", (Join-Path $PSScriptRoot "make_video.ps1"), "-Story", (Join-Path $root "kit\stories\$s\story.py"), "-SkipScan")
    if ($Samples -gt 0) { $mv += @("-Samples", "$Samples") }
    powershell @mv
    if ($LASTEXITCODE -ne 0) { Write-Host "STOP: shot $s failed"; exit 1 }
  }
}

$o = Invoke-Blender @("-b", "--factory-startup", "-P", (Join-Path $PSScriptRoot "join_shots.py"), "--", $vd)
$o | Select-String "frames .* -> video|ERROR" | ForEach-Object { Write-Host $_ }
$range = ($o | Select-String "^RANGE 1 (\d+)").Matches.Groups[1].Value
$picks = ($o | Select-String "^PICKS (.*)").Matches.Groups[1].Value
if (-not $range) { Write-Host "STOP: no frames joined"; exit 1 }

$frames = Join-Path $vd "frames"
$mp4 = Join-Path $vd "$Video.mp4"
$txt = Join-Path $vd "text.json"
if (-not (Test-Path $txt)) { '{"captions": []}' | Out-File $txt -Encoding ascii; Write-Host "NOTE: no text, MP4 has no captions" }
$fa = @("-b", "--factory-startup", "-P", (Join-Path $PSScriptRoot "finish_clip.py"), "--", $frames, "1", "$range", $txt, $mp4)
$wav = Join-Path $vd "sound.wav"
if (Test-Path $wav) { $fa += $wav } else { Write-Host "NOTE: no sound.wav in $vd, MP4 is silent" }
Invoke-Blender $fa | Out-Null
Invoke-Blender @("-b", "--factory-startup", "-P", (Join-Path $PSScriptRoot "contact_sheet.py"), "--", $frames, (Join-Path $vd "${Video}_sheet.png"), $picks, "5", "0.5") | Out-Null
Write-Host ("DONE {0} frames in {1:n1} min -> {2}" -f $range, ((Get-Date) - $t).TotalMinutes, $mp4)
