# Place each narrated line (narr_caps.wav, script = the on-screen captions) at its caption start.
import subprocess
W = '/home/claude/work/vo2/'
segs = [(0.0, 0.83), (1.26, 2.45), (3.13, 3.98), (4.37, 5.10), (5.67, 6.51), (6.81, 8.08), (8.56, 9.67), (10.08, 10.86),
        (11.37, 12.19), (12.64, 13.71), (14.20, 15.48), (15.76, 16.86), (17.37, 18.58), (18.98, 19.92)]
at = [2.1, 3.65, 5.2, 7.4, 10.2, 12.3, 15.2, 17.6, 20.2, 21.6, 25.2, 27.4, 30.2, 32.5]
fc = []
for i, ((a, b), n) in enumerate(zip(segs, at)):
    a = max(0, a - 0.06); b = b + 0.08; d = b - a
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.08:.3f}:d=0.08,adelay={int(n*1000)}|{int(n*1000)}[s{i}]")
# closing line from punch.wav ('what if everyone could hear your thoughts?'), Arthur punchy ending, placed at 33.4 s
fc.append("[1:a]atrim=0:4.0,atempo=1.1,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st=3.5:d=0.1,adelay=33400|33400[w]")
fc.append(''.join(f'[s{i}]' for i in range(len(segs))) + '[w]' + f"amix=inputs={len(segs) + 1}:normalize=0,apad,atrim=0:37[o]")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', W + 'narr_caps.wav', '-i', W + 'punch.wav', '-filter_complex', ';'.join(fc), '-map', '[o]', '-ar', '44100', '-ac', '1', W + 'narr_timed.wav'], check=True)
