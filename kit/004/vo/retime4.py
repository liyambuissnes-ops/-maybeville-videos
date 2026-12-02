import subprocess
segs=[(0.0,2.95,2.1),(3.35,6.58,5.2),(6.88,10.25,10.2),(10.58,14.82,15.2),(15.2,15.62,20.0),
      (15.95,17.65,20.7),(18.0,21.3,25.2),(21.78,24.42,28.4),(24.85,25.85,31.3),(26.42,28.14,34.4)]
fc=[]
for i,(a,b,n) in enumerate(segs):
    d=b-a
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.06:.3f}:d=0.06,adelay={int(n*1000)}|{int(n*1000)}[s{i}]")
fc.append(''.join(f'[s{i}]' for i in range(len(segs)))+f"amix=inputs={len(segs)}:normalize=0,apad,atrim=0:37[o]")
subprocess.run(['ffmpeg','-y','-v','error','-i','narr_raw.wav','-filter_complex',';'.join(fc),'-map','[o]','-ar','44100','-ac','1','narr_timed.wav'],check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i','narr_timed.wav','-af','loudnorm=I=-16:TP=-1.5','-c:a','libmp3lame','-b:a','192k','narr_timed.mp3'],check=True)
