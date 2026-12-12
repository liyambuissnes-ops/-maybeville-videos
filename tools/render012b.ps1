# 012: re-run only the shots that stopped (s1, s3, s5 + s5b), 3 GPU jobs at once
param([int]$Samples = 64)
cd C:\Users\sisso\maybeville-videos
$mv = { param($story, $s, $e, $samp) cd C:\Users\sisso\maybeville-videos
  $a = @('-ExecutionPolicy', 'Bypass', '-File', 'tools\make_video.ps1', '-Story', "kit\stories\$story\story.py", '-Samples', "$samp")
  if ($s -gt 0) { $a += @('-Start', "$s", '-End', "$e") }
  powershell @a 2>&1 | Select-String "SCAN|STOP|DONE|failed|CLIP|ROOM|POP|POSE" | ForEach-Object { "$story $_" } }
$j = @()
$j += Start-Job -ScriptBlock { param($mv, $n) $f = [scriptblock]::Create($mv); & $f '012_s1' 0 0 $n } -ArgumentList $mv.ToString(), $Samples
$j += Start-Job -ScriptBlock { param($mv, $n) $f = [scriptblock]::Create($mv); & $f '012_s3' 0 0 $n } -ArgumentList $mv.ToString(), $Samples
$j += Start-Job -ScriptBlock { param($mv, $n) $f = [scriptblock]::Create($mv); & $f '012_s5' 1 51 $n; & $f '012_s5b' 52 96 $n } -ArgumentList $mv.ToString(), $Samples
$j | Wait-Job | Receive-Job
