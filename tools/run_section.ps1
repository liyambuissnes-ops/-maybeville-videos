# Maybeville: render one section in Blender, enforce the speed gate, encode a preview MP4 and a contact sheet.
# Usage (or just double-click run_section.bat and answer the questions):
#   run_section.ps1 -Scene C:\...\scene_car.py -Start 481 -End 600 -Name s5
# The scene script must run as:  blender -b -P SCENE -- main START END
# and print one line per finished frame like:  FRAME 223 24.6s   (the gate reads these)
param(
  [string]$Scene,
  [int]$Start = 0,
  [int]$End = 0,
  [string]$Name = "section",
  [string]$Mode = "main",
  [double]$GateSec = 20
)

if (-not $Scene) { $Scene = Read-Host "Path to the scene script (e.g. kit\009\scene.py)" }
if ($Start -le 0) { $Start = [int](Read-Host "Start frame") }
if ($End -le 0) { $End = [int](Read-Host "End frame") }
if ($Name -eq "section") { $n = Read-Host "Name for the files (e.g. s5)"; if ($n) { $Name = $n } }

$Scene = (Resolve-Path $Scene).Path
$dir = Split-Path -Parent $Scene

# Find the newest Blender install
$bl = Get-ChildItem "C:\Program Files\Blender Foundation" -Directory -ErrorAction SilentlyContinue |
  Sort-Object Name -Descending |
  ForEach-Object { Join-Path $_.FullName "blender.exe" } |
  Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $bl) { Write-Host "ERROR: Blender not found in C:\Program Files\Blender Foundation"; exit 1 }
Write-Host "Blender: $bl"

$ff = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source
if (-not $ff) { Write-Host "NOTE: ffmpeg not found on PATH. Frames will render, but no MP4 or contact sheet. Install ffmpeg to get them." }

Set-Location $dir
$logOut = Join-Path $dir ("log_" + $Name + ".txt")
$logErr = Join-Path $dir ("log_" + $Name + "_err.txt")
Remove-Item $logOut, $logErr -ErrorAction SilentlyContinue

$args = @("-b", "-P", $Scene, "--", $Mode, "$Start", "$End")
$p = Start-Process -FilePath $bl -ArgumentList $args -WorkingDirectory $dir `
  -RedirectStandardOutput $logOut -RedirectStandardError $logErr -PassThru -NoNewWindow
Write-Host ("Rendering frames {0}-{1}. Speed gate: {2} s per frame over the first 10 frames." -f $Start, $End, $GateSec)

$times = @()
$seen = 0
$gateChecked = $false
while (-not $p.HasExited) {
  Start-Sleep -Seconds 5
  if (Test-Path $logOut) {
    $lines = @(Select-String -Path $logOut -Pattern '^FRAME (\d+) ([\d.]+)s' -ErrorAction SilentlyContinue)
    if ($lines.Count -gt $seen) {
      for ($i = $seen; $i -lt $lines.Count; $i++) {
        $times += [double]$lines[$i].Matches[0].Groups[2].Value
      }
      $seen = $lines.Count
      if (($seen % 10) -eq 0) {
        $avg = ($times | Measure-Object -Average).Average
        Write-Host ("  {0} frames done, {1:N1} s per frame so far" -f $seen, $avg)
      }
    }
    if (-not $gateChecked -and $times.Count -ge 10) {
      $gateChecked = $true
      $avg10 = ($times[0..9] | Measure-Object -Average).Average
      if ($avg10 -gt $GateSec) {
        Stop-Process -Id $p.Id -Force
        Write-Host ("SPEED GATE: first 10 frames averaged {0:N1} s per frame (limit {1}). Stopped. Tell Claude this number and the scene." -f $avg10, $GateSec)
        exit 2
      }
    }
  }
}

if ($p.ExitCode -ne 0) {
  Write-Host ("Blender exited with code {0}. Last lines of the error log:" -f $p.ExitCode)
  if (Test-Path $logErr) { Get-Content $logErr -Tail 15 }
  exit 3
}

$avgAll = if ($times.Count -gt 0) { ($times | Measure-Object -Average).Average } else { 0 }
Write-Host ("Render done: {0} frames, {1:N1} s per frame on average." -f $times.Count, $avgAll)

$out = Join-Path $dir "out"
New-Item -ItemType Directory -Force -Path $out | Out-Null
$mp4 = Join-Path $out ($Name + ".mp4")
$sheet = Join-Path $out ($Name + "_contact.png")
$count = $End - $Start + 1

if ($ff) {
  & $ff -y -loglevel error -framerate 24 -start_number $Start -i (Join-Path $dir "frames\f_%04d.png") `
    -frames:v $count -c:v libx264 -pix_fmt yuv420p -crf 20 $mp4
  & $ff -y -loglevel error -i $mp4 -vf "select='not(mod(n,15))',scale=250:-1,tile=8x1" -frames:v 1 $sheet
  Write-Host "Made: $mp4"
  Write-Host "Made: $sheet"
}

$line = "{0} ({1}-{2}): {3:N1} s/frame average, {4} frames. Check the contact sheet before trusting it." -f $Name, $Start, $End, $avgAll, $times.Count
Add-Content -Path (Join-Path $out "STATUS.txt") -Value $line
Write-Host "STATUS line added to out\STATUS.txt"
Write-Host "Now open the contact sheet and the MP4, and send them to Claude."
