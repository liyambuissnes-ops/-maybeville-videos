# Video 008 music + SFX. 48k stereo, 35.0 s, loopable. seed 8208 (new).
import numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import lfilter, resample_poly, butter, sosfilt, iirpeak
SR=48000; DUR=35.0; N=int(SR*DUR); TAIL=int(0.5*SR)
rng=np.random.default_rng(8208)
L=np.zeros(N+TAIL); R=np.zeros(N+TAIL)
GL=np.zeros(N+TAIL); GR=np.zeros(N+TAIL)  # guitar bus (body resonance)
BEAT=60/70; BAR=4*BEAT
def tt(d): return np.arange(int(SR*d))/SR
def hz(n):
    names={'C':-9,'D':-7,'E':-5,'F':-4,'G':-2,'A':0,'B':2}
    return 440*2**((names[n[0]]+(1 if '#' in n else 0)+12*(int(n[-1])-4))/12)
def put(bufL,bufR,sig,at,g=1.0,pan=0.0):
    i=int(at*SR)
    if i<0 or i>=len(bufL): return
    j=min(len(bufL),i+len(sig)); s=sig[:j-i]*g
    a=(pan+1)*np.pi/4
    bufL[i:j]+=s*np.cos(a)*1.414; bufR[i:j]+=s*np.sin(a)*1.414
def add(sig,at,g=1.0,pan=0.0): put(L,R,sig,at,g,pan)
def sos(x,kind,fc):
    return sosfilt(butter(2,fc,btype=kind,fs=SR,output='sos'),x)
def pluck(f,d=3.0,vel=1.0):
    t=tt(d); s=np.zeros(len(t))
    for h in range(1,11):
        s+=(1.0/h**1.1)*np.sin(2*np.pi*f*h*t*(1+0.00015*h*h)+rng.uniform(0,.3))*np.exp(-t*(1.1+0.55*h)*(1.0 if f>150 else 0.7))
    s*=np.minimum(1,t/0.003)
    n=rng.standard_normal(int(0.015*SR)); n=sos(n,'low',2500)*np.exp(-tt(0.015)*300)*0.15
    s[:len(n)]+=n
    return s*vel*(np.minimum(1,(d-t)/0.2))
def vibe(f,d=2.6,vel=1.0):
    t=tt(d)
    s=np.sin(2*np.pi*f*t)*np.exp(-t/1.1)+0.18*np.sin(2*np.pi*f*4*t)*np.exp(-t/0.25)+0.05*np.sin(2*np.pi*f*10*t)*np.exp(-t/0.08)
    s*=1-0.28*(0.5-0.5*np.cos(2*np.pi*4.6*t))   # light tremolo
    s*=np.minimum(1,t/0.006)*np.minimum(1,(d-t)/0.3)
    return s*vel
def strings(notes,d):
    t=tt(d); out=np.zeros(len(t))
    for n in notes:
        f=hz(n)
        for det in (-0.35,0.0,0.4):
            ph=rng.uniform(0,6)
            for h,a in ((1,1),(2,.5),(3,.25),(4,.12)):
                out+=a*np.sin(2*np.pi*(f+det)*h*t+ph*h)
    out*=1+0.06*np.sin(2*np.pi*0.23*t)
    out=sos(out,'low',1400)
    return out/len(notes)/5*np.minimum(1,t/1.4)*np.minimum(1,(d-t)/1.6)

CH={'A':['A2','E3','A3','C#4','E4'],'E/G#':['G#2','B2','E3','G#3','B3'],
    'F#m':['F#2','C#3','F#3','A3','C#4'],'D':['D3','A3','D4','F#4','A4'],'E':['E2','B2','E3','G#3','B3']}
SEQ=['A','E/G#','F#m','D']
PAT=[0,3,2,4,1,4,2,3]      # eighth-note fingerpick order
THIN=[0,2,4,2]
MEL={'A':[(0.5,'E5'),(2,'C#5'),(3.5,'B4')],'E/G#':[(1,'B4'),(2.5,'G#4'),(3.5,'B4')],
     'F#m':[(0.5,'C#5'),(2,'A4'),(3,'F#4')],'D':[(1,'A4'),(2,'F#5'),(3.5,'E5')],'E':[(1,'B4'),(2.5,'G#4')]}
# chord timeline
events=[]; k=0; t=0.0
while t<27.5:
    events.append((t,SEQ[k%4],min(BAR,30-t))); t+=BAR; k+=1
events[-1]=(events[-1][0],'E',30-events[-1][0])   # dominant bar leading to 30 s
events.append((30.0,'A',5.5))
for t0,ch,d in events:
    notes=CH[ch]
    if t0>=30.0:
        for i,n in enumerate(notes):
            add(pluck(hz(n),5.5,0.9),t0+i*0.07,0.30,-0.3+0.15*i)   # soft strum, resolves on A
        add(vibe(hz('E5'),5.0,0.9),30.05,0.16,0.3); add(vibe(hz('A4'),5.0,0.8),30.5,0.12,-0.2)
        continue
    thin=25.0<=t0
    pat=THIN if thin else PAT; step=BEAT if thin else BEAT/2
    for i in range(int(4*BEAT/step)):
        ts=t0+i*step
        if ts>=min(t0+d,30.0): break
        idx=pat[i%len(pat)]; n=notes[idx]
        vel=(1.0 if i%2==0 else 0.75)*(0.9 if idx>=3 else 1.0)
        put(GL,GR,pluck(hz(n),3.0,vel),ts+rng.uniform(0,0.006),0.26,-0.25+0.1*idx)
    for bt,n in MEL[ch]:
        tm=t0+bt*BEAT
        if tm>=30: continue
        if thin and bt>1.6: continue
        v=0.9 if not (20<=tm<25) else 1.0
        add(vibe(hz(n),2.6,v),tm,0.17,0.3)
        if 20<=tm<25: add(vibe(hz(n)/2,2.6,0.8),tm,0.09,-0.2)
    if 20.0<=t0<25.0+BAR and t0<30:
        # string pad swells in at 20 s, thins from 25 s
        dd=d+1.6
        g=0.55 if t0<25 else 0.25
        pd=strings(notes[1:],dd)
        if t0<20.5: pd*=np.minimum(1,(tt(dd))/1.5+0.0)  # first pad bar eases in
        if t0>=25: pd*=np.linspace(1,0,len(pd))
        add(pd,t0,g,0.0)
# 20 s: pad starts on the bar that straddles 20 s
add(strings(CH['F#m'][1:],2.6)*0.0,20,0)
# guitar body resonance
gl=GL+lfilter(*iirpeak(110,4,fs=SR),GL)*0.9+lfilter(*iirpeak(220,5,fs=SR),GL)*0.4
gr=GR+lfilter(*iirpeak(110,4,fs=SR),GR)*0.9+lfilter(*iirpeak(220,5,fs=SR),GR)*0.4
L+=gl; R+=gr

# engine hum (periodic -> loops): brown noise 60-120 Hz via FFT shaping
def hum(seed):
    r=np.random.default_rng(seed); X=np.fft.rfft(r.standard_normal(N)); f=np.fft.rfftfreq(N,1/SR)
    H=np.where((f>55)&(f<130),1/np.maximum(f,1),0)*np.exp(-((f-85)/40)**2)*(f**0.0)
    x=np.fft.irfft(X*H,N); x/=np.std(x)
    t=np.arange(N)/SR; x*=1+0.18*np.sin(2*np.pi*(1/35)*t*3)+0.08*np.sin(2*np.pi*(1/35)*t*11)
    return x
hl=hum(1); hr=hum(2)
L[:N]+=hl*0.055; R[:N]+=hr*0.055

# ---------------- SFX ----------------
def tick(f):
    n=int(0.03*SR); t=tt(0.03)
    return (np.sin(2*np.pi*f*t)*0.7+sos(rng.standard_normal(n),'band',[700,1600]) *0.25)*np.exp(-t/0.006)
def counter_ticks(a,b,m):
    for i,ts in enumerate(np.linspace(a,b,m,endpoint=False)):
        add(tick(520+ 60*(i%3)+ 5*i),ts+0.05,0.07,rng.uniform(-.3,.3))
counter_ticks(1.0,5.0,12); counter_ticks(5.0,10.0,20); counter_ticks(10.0,15.0,20); counter_ticks(15.0,20.0,20)
add(tick(1040),27.6,0.10,0.0); add(vibe(hz('A5'),1.5,0.6),27.6,0.05,0.2)   # YOU: 0 -> 1
def whoosh(d):
    n=int(d*SR); x=rng.standard_normal(n)
    y=sos(x,'band',[250,1100]); 
    return y*np.sin(np.pi*np.linspace(0,1,n))**2
tw=1.7
while tw<34.0:
    d=rng.uniform(0.7,1.0); w=whoosh(d)
    # pan sweep L->R
    n=len(w); pn=np.linspace(-0.7,0.7,n)*rng.choice([-1,1])
    i=int(tw*SR); j=min(len(L),i+n); w=w[:j-i]; pn=pn[:j-i]
    L[i:j]+=w*0.035*np.sqrt((1-pn)/2)*1.414; R[i:j]+=w*0.035*np.sqrt((1+pn)/2)*1.414
    tw+=rng.uniform(1.5,2.5)
def thump(d=1.6):
    t=tt(d)
    s=np.sin(2*np.pi*np.cumsum(75*np.exp(-t*1.4)+30)/SR)*np.exp(-t/0.45)
    s+=sos(rng.standard_normal(len(t)),'low',220)*np.exp(-t/0.25)*1.2
    s*=np.minimum(1,t/0.01)*np.minimum(1,(d-t)/0.4); return s
for ts,pn,g in ((10.9,-0.4,0.20),(12.2,0.45,0.16),(13.4,-0.1,0.22),(14.4,0.3,0.14)):
    add(thump(),ts,g,pn)
    c=np.zeros(int(0.9*SR)); idx=rng.integers(int(0.15*SR),len(c),14); c[idx]=rng.uniform(-1,1,14)
    add(sos(c,'band',[900,3000])*np.exp(-tt(0.9)/0.35),ts+0.25,0.05,pn)
def door():
    t=tt(0.5); s=np.zeros(len(t))
    cl=sos(rng.standard_normal(int(0.02*SR)),'band',[400,1800])*np.exp(-tt(0.02)/0.004)*0.8; s[:len(cl)]+=cl
    th=(np.sin(2*np.pi*95*t)*np.exp(-t/0.07)+sos(rng.standard_normal(len(t)),'low',500)*np.exp(-t/0.05)*0.6)
    s[int(0.09*SR):]+=th[:len(s)-int(0.09*SR)]*0.9
    return s
add(door(),20.30,0.3,-0.3)
cr=tt(0.6); creak=np.sin(2*np.pi*np.cumsum(340+120*cr)/SR)*(0.5+0.5*np.sin(2*np.pi*38*cr))*np.sin(np.pi*cr/0.6)
add(sos(creak,'band',[300,900])*0.5,20.45,0.03,-0.3)
def breath(d=0.9):
    n=int(d*SR); x=sos(rng.standard_normal(n),'band',[500,2200])
    return x*np.sin(np.pi*np.linspace(0,1,n))**2
add(breath(),21.6,0.045,0.1)
for i,ts in enumerate(np.arange(22.5,24.9,0.52)):
    n=int(0.16*SR); x=sos(rng.standard_normal(n),'band',[1500,5500])
    x*=np.exp(-tt(0.16)/0.05)*(1+0.8*(rng.random(n)>0.985)); x[:int(.004*SR)]*=np.linspace(0,1,int(.004*SR))
    add(x,ts+rng.uniform(-.02,.02),0.06,0.15+0.05*(i%2))
    add(sos(rng.standard_normal(int(.1*SR)),'low',250)*np.exp(-tt(.1)/.03),ts,0.06,0.15)
# hook: swell + one bell (starts audible on frame 1)
t=tt(1.4); sw=(np.sin(2*np.pi*hz('A2')*t)+0.4*np.sin(2*np.pi*hz('A3')*t))*(0.45+0.55*np.sin(np.pi/2*np.minimum(1,t/0.9)))*np.exp(-np.maximum(0,t-0.9)/0.4)
add(sw,0.0,0.16,0.0)
t=tt(3.0); bell=(np.sin(2*np.pi*hz('E6')*t)*np.exp(-t/0.9)+0.35*np.sin(2*np.pi*hz('E6')*2.76*t)*np.exp(-t/0.35)+0.15*np.sin(2*np.pi*hz('E6')*5.4*t)*np.exp(-t/0.15))
add(bell,0.0,0.10,0.15)

# ---------------- loop fold, 1-4 kHz calm, mix ----------------
L[:TAIL]+=L[N:]; R[:TAIL]+=R[N:]
y=np.stack([L[:N],R[:N]],1)
# gentle dip 1-4 kHz for voice room
for fc,q,gdb in ((2200,0.6,-3.0),):
    pass
dip=lambda x: x-0.30*sosfilt(butter(2,[1200,3800],btype='band',fs=SR,output='sos'),x,axis=0)
y=dip(y)
y=y-0.0
meter=pyln.Meter(SR)
def tp(x): return 20*np.log10(np.max(np.abs(resample_poly(x,4,1,axis=0))))
g=10**((-15-meter.integrated_loudness(y))/20); y*=g
for _ in range(4):
    if tp(y)>-1.2:
        y=np.tanh(y/0.85)*0.85 if False else y*10**((-1.3-tp(y))/20)
print('LUFS',meter.integrated_loudness(y),'TP dBTP',tp(y),'peak',np.abs(y).max(),'len',len(y)/SR)
rms=[20*np.log10(max(1e-9,np.sqrt(np.mean(y[s*SR:(s+1)*SR]**2)))) for s in range(35)]
print('per-second RMS dBFS:',[round(r,1) for r in rms])
print('min RMS',min(rms),'silent secs',[i for i,r in enumerate(rms) if r<-60])
print('loop seam: last/first sample',y[-1],y[0],' first-0.5s rms',20*np.log10(np.sqrt(np.mean(y[:SR//2]**2))),'last-0.5s rms',20*np.log10(np.sqrt(np.mean(y[-SR//2:]**2))))
sf.write('/home/claude/work008/audio/music_008.wav',y.astype(np.float32),SR,subtype='PCM_24')
