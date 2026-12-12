# 012: render missing frames ONE story at a time on the GPU (parallel jobs fight over 4 GB VRAM)
param([int]$Samples = 64)
$root = 'C:\Users\sisso\maybeville-videos'
$bl = 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
$run = "$root\kit\story_run.py"
$plan = @(@('012_s4', 1, 64), @('012_s2', 1, 132), @('012_s1', 1, 84), @('012_s3', 1, 152), @('012_s5', 1, 51), @('012_s5b', 52, 96))
# s5b has no clean scan yet: scan it first, stop if not clean
powershell -ExecutionPolicy Bypass -File "$root\tools\bug_check.ps1" -Stories "$root\kit\stories\012_s5b\story.py" | Select-String "=="
$sl = Get-Content "$root\kit\stories\012_s5b\scan.txt" | Select-String "^SCAN pops=0 clips=0 room=0 poses=0"
if (-not $sl) { Write-Host "STOP: 012_s5b scan not clean"; exit 2 }
$env:SAMPLES = "$Samples"
foreach ($p in $plan) {
  $s = $p[0]; $dir = "$root\kit\stories\$s"; $fr = "$dir\frames"
  New-Item -ItemType Directory -Force $fr | Out-Null
  $miss = @($p[1]..$p[2] | Where-Object { -not (Test-Path ("$fr\f_{0:D4}.png" -f $_)) })
  if ($miss.Count -eq 0) { Write-Host "$s complete"; continue }
  Write-Host "$s rendering $($miss.Count) frames  $(Get-Date -Format HH:mm:ss)"
  $env:FRAMES = ($miss -join ',')
  & $bl -b --factory-startup -P $run -- "$dir\story.py" $fr 2>&1 | Out-File "$dir\log_seq.txt" -Encoding utf8
  Write-Host "$s done exit=$LASTEXITCODE  $(Get-Date -Format HH:mm:ss)"
}
Remove-Item Env:FRAMES, Env:SAMPLES -ErrorAction SilentlyContinue
Write-Host "ALL DONE $(Get-Date -Format HH:mm:ss)"

