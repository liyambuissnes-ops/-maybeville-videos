# 012 fast checks, all in parallel: (1) photos, then (2) for every section a bug scan AND a few test frames at low samples.
#   powershell -File tools\par012.ps1 [-Frames "s1=1;s2=1,70;s3=1,90;s4=1,40;s5=1,30,60,90"] [-NoPhotos]
param([string]$Frames = "s1=1,12;s2=1,70;s3=1,100;s4=1,40;s5=1,40,60,96", [switch]$NoPhotos, [string]$Only = "")
cd C:\Users\sisso\maybeville-videos
$bl = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
if (-not $NoPhotos) { powershell -ExecutionPolicy Bypass -File tools\render_012_photos.ps1 -Samples 24 }
$jobs = @()
foreach ($kv in $Frames.Split(';')) {
  $s, $fr = $kv.Split('='); if ($Only -and ($Only.Split(',') -notcontains $s)) { continue }
  $story = "kit\stories\012_$s\story.py"
  $jobs += Start-Job -ScriptBlock { param($story) cd C:\Users\sisso\maybeville-videos; powershell -ExecutionPolicy Bypass -File tools\bug_check.ps1 -Stories $story | Select-Object -Last 2 } -ArgumentList $story
  $jobs += Start-Job -ScriptBlock { param($story, $fr, $bl) cd C:\Users\sisso\maybeville-videos; $env:FRAMES = $fr; $env:SAMPLES = "8"
    $d = Join-Path (Split-Path $story) "check"; & $bl -b --factory-startup -P kit\story_run.py -- $story $d 2>&1 | Select-String "Traceback|Error|DONE" | Select-Object -First 4 | ForEach-Object { "$story $_" } } -ArgumentList $story, $fr, $bl
}
$jobs | Wait-Job | Receive-Job
