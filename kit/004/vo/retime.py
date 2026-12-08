import subprocess
# (orig_start, orig_end, new_start)
segs=[(0.0,2.80,0.15),(3.05,6.70,5.0),(7.00,10.45,10.0),(10.75,15.20,15.0),(15.30,19.10,20.0),(19.40,23.60,25.0),(23.70,26.95,30.0),(27.15,29.28,34.0)]
inp=[];fc=[]
for i,(a,b,n) in enumerate(segs):
    d=b-a
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.05:.3f}:d=0.05,adelay={int(n*1000)}|{int(n*1000)}[s{i}]")
fc.append(''.join(f'[s{i}]' for i in range(len(segs)))+f"amix=inputs={len(segs)}:normalize=0,apad,atrim=0:37[o]")
subprocess.run(['ffmpeg','-y','-v','error','-i','take1.mp3','-filter_complex',';'.join(fc),'-map','[o]','-ar','44100','-ac','1','vo_timed.wav'],check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i','vo_timed.wav','-c:a','libmp3lame','-b:a','192k','vo_timed.mp3'],check=True)
