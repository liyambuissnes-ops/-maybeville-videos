# Maybeville: story file -> finished 1080x1920 MP4, one command (Dec 9, 2026). Costs 0% Claude usage to run.
#   powershell -File tools\make_video.ps1 -Story kit\stories\<name>\story.py
# Steps: 1 bug guard scan (stops on pops, clips, room clips or bad poses)  2 render frames  3 captions/label (+ sound.wav if it exists in the story folder)
#        4 MP4 + contact sheet.  Output lands in the story folder: frames\, <name>.mp4, <name>_sheet.png, log.txt
# Options: -Samples 24  -Start 1 -End 60 (partial)  -Still (frame 1 only, for a look check)  -SkipScan  -MaxPops 0  -AllowClips (render even with clips; say why)
param(
  [Parameter(Mandatory = $true)][string]$Story,
  [int]$Samples = 0,
  [int]$Start = 0,
  [int]$End = 0,
  [switch]$Still,
  [switch]$SkipScan,
  [int]$MaxPops = 0,
  [switch]$AllowClips
)
$ErrorActionPreference = "Continue"   # Blender writes warnings to stderr; only its exit code counts
$root = Split-Path -Parent $PSScriptRoot
$Story = (Resolve-Path $Story).Path
$dir = Split-Path -Parent $Story
$name = Split-Path -Leaf $dir
$frames = Join-Path $dir "frames"
$log = Join-Path $dir "log.txt"
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$run = Join-Path $root "kit\story_run.py"
"== $name  $(Get-Date)" | Out-File $log -Encoding utf8

function Invoke-Blender([string[]]$a) {
  & $bl @a 2>&1 | Tee-Object -Variable out | Out-File $log -Append -Encoding utf8
  if ($LASTEXITCODE -ne 0) { Write-Host "Blender failed, see $log"; exit 1 }
  return $out
}
if ($Samples -gt 0) { $env:SAMPLES = "$Samples" } else { Remove-Item Env:SAMPLES -ErrorAction SilentlyContinue }

# 1 bug guard scan (kit/library/checks/scene_check.py): pops + body-in-body + body-in-room + neck/joint limits
if (-not $SkipScan -and -not $Still) {
  $env:SCAN = "1"
  $o = Invoke-Blender @("-b", "--factory-startup", "-P", $run, "--", $Story, $frames)
  Remove-Item Env:SCAN
  $sl = ($o | Select-String "^SCAN pops=(\d+) clips=(\d+) room=(\d+) poses=(\d+)")
  if (-not $sl) { Write-Host "STOP: the scan did not finish, see $log"; exit 2 }
  $g = $sl.Matches[0].Groups
  $pops = [int]$g[1].Value; $bad = [int]$g[2].Value + [int]$g[3].Value + [int]$g[4].Value
  $o | Select-String "^(POP|CLIP|ROOM|POSE) " | Select-Object -First 20 | ForEach-Object { Write-Host $_ }
  ($o | Select-String "^(POP|CLIP|ROOM|POSE|SCAN) ") | ForEach-Object { $_.Line } | Out-File (Join-Path $dir "scan.txt") -Encoding utf8
  Write-Host $sl.Line
  if ($pops -gt $MaxPops) { Write-Host "STOP: fix the pops first (or -MaxPops $pops)"; exit 2 }
  if ($bad -gt 0 -and -not $AllowClips) { Write-Host "STOP: clips / room / poses found: fix the story (or -AllowClips)"; exit 2 }
}

# 2 render
$a = @("-b", "--factory-startup", "-P", $run, "--", $Story, $frames)
if ($Start -gt 0 -and $End -gt 0) { $a += @("$Start", "$End") }
if ($Still) { $env:STILL = "1" }
$t = Get-Date
$o = Invoke-Blender $a
Remove-Item Env:STILL -ErrorAction SilentlyContinue
$o | Select-String "^DONE" | ForEach-Object { Write-Host $_ }
if ($Still) { Write-Host "STILL: $frames\f_0001.png"; exit 0 }

# frame range actually on disk
$nums = Get-ChildItem $frames -Filter "f_*.png" | ForEach-Object { [int]($_.BaseName.Substring(2)) } | Sort-Object
$s = if ($Start -gt 0) { $Start } else { $nums[0] }
$e = if ($End -gt 0) { $End } else { $nums[-1] }

# 3 + 4 captions, label, optional sound -> MP4
$mp4 = Join-Path $dir "$name.mp4"
$fa = @("-b", "--factory-startup", "-P", (Join-Path $root "tools\finish_clip.py"), "--", $frames, "$s", "$e", (Join-Path $dir "text.json"), $mp4)
$wav = Join-Path $dir "sound.wav"
if (Test-Path $wav) { $fa += $wav } else { Write-Host "NOTE: no sound.wav in the story folder, MP4 is silent" }
if (Test-Path (Join-Path $dir "text.json")) { Invoke-Blender $fa | Out-Null } else { Write-Host "NOTE: no text in STORY, skipped captions" }

# contact sheet: 10 frames spread over the clip
$n = $e - $s + 1
$pick = (0..9 | ForEach-Object { $s + [int][math]::Round($_ * ($n - 1) / 9) }) -join ","
Invoke-Blender @("-b", "--factory-startup", "-P", (Join-Path $root "tools\contact_sheet.py"), "--", $frames, (Join-Path $dir "${name}_sheet.png"), $pick, "5", "0.5") | Out-Null
Write-Host ("DONE in {0:n1} min -> {1}" -f ((Get-Date) - $t).TotalMinutes, $mp4)
