# Render the 012 old/new birthday photos (stills) and copy them to kit/stories/012/photos/photo_<age>.png
param([int]$Samples = 32)
cd C:\Users\sisso\maybeville-videos
$jobs = foreach ($a in 7,10,17) { Start-Job -ScriptBlock { param($a, $s) cd C:\Users\sisso\maybeville-videos; powershell -ExecutionPolicy Bypass -File tools\make_video.ps1 -Story "kit\stories\012_ph$a\story.py" -Still -Samples $s } -ArgumentList $a, $Samples }
$jobs | Wait-Job | Out-Null
foreach ($a in 7,10,17) {
  $src = "kit\stories\012_ph$a\frames\f_0001.png"
  if (Test-Path $src) { Copy-Item $src "kit\stories\012\photos\photo_$a.png" -Force; Write-Host "OK photo_$a" } else { Write-Host "FAIL photo_$a"; Get-Content "kit\stories\012_ph$a\log.txt" | Select-String "Error" | Select-Object -First 3 }
}
Remove-Item kit\stories\012\photos\wide_*.png -ErrorAction SilentlyContinue
