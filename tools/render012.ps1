# 012 final render: 4 jobs at once (3 share the GPU, 1 on the CPU). Each make_video run scans first and stops on any bug.
param([int]$Samples = 64)
cd C:\Users\sisso\maybeville-videos
$mv = { param($story, $s, $e, $samp, $cpu) cd C:\Users\sisso\maybeville-videos; if ($cpu) { $env:FORCE_CPU = '1' }
  $a = @('-ExecutionPolicy', 'Bypass', '-File', 'tools\make_video.ps1', '-Story', "kit\stories\$story\story.py", '-Samples', "$samp")
  if ($s -gt 0) { $a += @('-Start', "$s", '-End', "$e") }
  powershell @a 2>&1 | Select-String "SCAN|STOP|DONE|failed" | ForEach-Object { "$story $_" } }
$j = @()
$j += Start-Job -ScriptBlock { param($mv, $n) $f = [scriptblock]::Create($mv); & $f '012_s1' 0 0 $n $false; & $f '012_s2' 0 0 $n $false } -ArgumentList $mv.ToString(), $Samples
$j += Start-Job -ScriptBlock { param($mv, $n) $f = [scriptblock]::Create($mv); & $f '012_s3' 0 0 $n $false } -ArgumentList $mv.ToString(), $Samples
$j += Start-Job -ScriptBlock { param($mv, $n) $f = [scriptblock]::Create($mv); & $f '012_s5' 1 51 $n $false; & $f '012_s5b' 52 96 $n $false } -ArgumentList $mv.ToString(), $Samples
$j += Start-Job -ScriptBlock { param($mv, $n) $f = [scriptblock]::Create($mv); & $f '012_s4' 0 0 $n $true } -ArgumentList $mv.ToString(), $Samples
$j | Wait-Job | Receive-Job
