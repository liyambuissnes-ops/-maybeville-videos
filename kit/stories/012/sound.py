"""sound for 012 (22 s, 528 frames @24). NEW for the channel: kalimba + wooden flute + finger snaps + shaker, 100 bpm,
D major. Playful curiosity (kalimba riff, snaps, shaker) -> at the reveal (s4) the snaps stop, one breath of space,
then a warm wooden-flute melody = quiet affection. Ends back on the kalimba riff so the loop seam is smooth.
SFX on the picture: phone taps on the swipes, the photo cut, Mom's shutter, the sideboard phone's shutter, a soft
birthday-room murmur from s3 on. The voice (vo.wav from tools/vo_align.py) sits on top; music ducks ~6 dB under it.
run: blender -b --factory-startup -P kit/stories/012/sound.py -- OUT.wav"""
import sys, os, json, wave
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1]
HERE = 'C:/Users/sisso/maybeville-videos/kit/stories/012'
SR = 44100; FPS = 24.0; NF = 528; DUR = NF / FPS; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N); ML = np.zeros(N); MR = np.zeros(N); rng = np.random.default_rng(1212)
BEAT = 60.0 / 100


def tt(d): return np.arange(int(SR * d)) / SR
def fr(f): return (f - 1) / FPS


def lp(x, w):
    w = max(1, int(w)); c = np.cumsum(np.concatenate([np.zeros(w), x]))
    return np.roll((c[w:] - c[:-w]) / w, -w // 2)


def bp(x, lo, hi): return lp(x, SR / hi) - lp(x, SR / lo)


def add(sig, at, gain=1.0, pan=0.0, music=False):
    A, B = (ML, MR) if music else (L, R)
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[:N - i]
    A[i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan)); B[i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan))


NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def hz(n): return 440.0 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)


# ---------------------------------------------------------------- instruments (additive, no samples)
def kalimba(f, d=1.2):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.55)
    s += 0.35 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.06)          # the metal tine's bright inharmonic ping
    s += 0.12 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.25)
    s += bp(rng.standard_normal(len(t)), 300, 2500) * np.exp(-t / 0.004) * 0.3  # thumb on the tine
    return s * np.minimum(1, t / 0.0015)


def flute(f, d):
    t = tt(d); vib = 1 + 0.005 * np.sin(2 * np.pi * 5.0 * t) * np.minimum(1, t / 0.4)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    s += bp(rng.standard_normal(len(t)), 1500, 6000) * 0.05                    # breath
    env = np.minimum(1, t / 0.09) * np.minimum(1, np.maximum(0, d - t) / 0.2)
    return lp(s * env, 2)


def snap():
    t = tt(0.12); return bp(rng.standard_normal(len(t)), 1200, 6000) * np.exp(-t / 0.012) * 1.4


def shaker(acc=1.0):
    t = tt(0.09); return bp(rng.standard_normal(len(t)), 4000, 11000) * np.exp(-t / 0.025) * np.minimum(1, t / 0.01) * acc


def bass(f, d):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t / 0.5) * np.minimum(1, t / 0.01)


# ---------------------------------------------------------------- music
CH = [('D', ['D4', 'F#4', 'A4', 'D5']), ('B', ['B3', 'D4', 'F#4', 'B4']), ('G', ['G3', 'B3', 'D4', 'G4']), ('A', ['A3', 'C#4', 'E4', 'A4'])]
REVEAL = fr(369)
nbeats = int(DUR / BEAT) + 2
for b in range(nbeats):
    t0 = b * BEAT; bar = b // 4; root, notes = CH[bar % 4]
    if t0 >= DUR: break
    quiet = REVEAL - BEAT * 1.0 <= t0 < REVEAL + 0.05                         # one beat of space before the reveal
    if quiet: continue
    late = t0 >= REVEAL
    # kalimba riff: 8ths, up-down pattern; softer after the reveal
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for h in range(2):
        n = notes[pat[(b * 2 + h) % 8]]
        add(kalimba(hz(n)), t0 + h * BEAT / 2 + rng.uniform(-0.004, 0.004), 0.16 if not late else 0.11, pan=-0.2 + 0.4 * (h % 2), music=True)
    if b % 4 == 0:
        add(bass(hz(root + '2'), BEAT * 3.5), t0, 0.22, music=True)
    if not late and t0 >= fr(1):
        if b % 2 == 1: add(snap(), t0, 0.22, pan=0.3, music=True)
        for h in range(2): add(shaker(1.0 if h == 0 else 0.6), t0 + h * BEAT / 2, 0.07, pan=-0.4, music=True)
# the flute: quiet affection from the reveal to the end (D major, simple, ends on the 5th so it loops)
mel = [('F#5', 1.5), ('E5', 0.5), ('D5', 1.0), ('A4', 1.0), ('B4', 1.5), ('C#5', 0.5), ('D5', 2.0), ('E5', 1.0), ('F#5', 1.0),
       ('A5', 2.0), ('F#5', 1.0), ('E5', 1.0)]
t = REVEAL + 0.05
for n, beats in mel:
    if t >= DUR - 0.1: break
    d = min(beats * BEAT, DUR - t)
    add(flute(hz(n), d * 0.97), t, 0.13, pan=0.15, music=True); t += beats * BEAT


# ---------------------------------------------------------------- SFX (video frames)
def tap(at, g=0.25):
    t_ = tt(0.05); add(bp(rng.standard_normal(len(t_)), 1500, 7000) * np.exp(-t_ / 0.006), at, g, 0.2)


def glass_slide(at, d=0.35, g=0.05):
    t_ = tt(d); env = np.sin(np.pi * np.minimum(1, t_ / d)) ** 2
    add(bp(rng.standard_normal(len(t_)), 2500, 9000) * env, at, g, 0.2)


def shutter(at, g=0.35, pan=0.0):
    for k, dt in enumerate((0.0, 0.07)):
        t_ = tt(0.04); add(bp(rng.standard_normal(len(t_)), 1800, 8000) * np.exp(-t_ / (0.008 + 0.004 * k)), at + dt, g * (1 - 0.3 * k), pan)


def murmur(a, b, g):
    t_ = tt(b - a); s = np.zeros_like(t_)
    for v in range(5):                                       # 5 soft voices: syllable-rate pulses of formant noise
        f0 = rng.uniform(3.0, 5.0); ph = rng.uniform(0, 6)
        env = np.clip(np.sin(2 * np.pi * f0 * t_ + ph) + rng.uniform(-0.3, 0.3), 0, 1) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.23 * t_ + v))
        s += bp(rng.standard_normal(len(t_)), 250 + 60 * v, 1400 + 200 * v) * env
    fade = np.minimum(1, np.minimum(t_ / 0.6, (b - a - t_) / 0.6))
    add(s * fade, a, g, -0.3); add(lp(s, 3) * fade, a + 0.013, g * 0.7, 0.4)


tap(fr(1), 0.2); glass_slide(fr(1) - 0.05, 0.3)              # the swipe already moving on frame 1 (loop)
tap(fr(146), 0.22)                                          # s2: age 7 -> age 10 cut
murmur(fr(217), fr(528), 0.022)                             # the party in the room, from s3 on
shutter(fr(377), 0.32, -0.1); shutter(fr(395), 0.3, -0.1)  # s4: Mom's phone
shutter(fr(455), 0.28, 0.0)                                 # s5: the sideboard phone takes the new photo
tap(fr(516), 0.2); glass_slide(fr(516), 0.5)                # s5: her swipe starts the loop

# ---------------------------------------------------------------- voice + duck
vo_wav = os.path.join(HERE, 'vo.wav'); vj = os.path.join(HERE, 'vo.json')
duck = np.ones(N)
if os.path.exists(vo_wav):
    with wave.open(vo_wav) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32767
    v = v[:N]; L[:len(v)] += v * 0.62; R[:len(v)] += v * 0.62
    for a_, b_ in json.load(open(vj))['lines']:
        i0, i1 = int((a_ - 0.12) * SR), int((b_ + 0.15) * SR); duck[max(0, i0):i1] = 0.5
    duck = lp(duck, SR * 0.12)
    print('VO mixed, %d lines' % len(json.load(open(vj))['lines']))
L += ML * duck; R += MR * duck

mix = np.stack([L, R], 1)
fi = int(SR * 0.004); mix[:fi] *= np.linspace(0, 1, fi)[:, None]; mix[-fi:] *= np.linspace(1, 0, fi)[:, None]
mix *= 10 ** (-16 / 20) / max(np.sqrt(np.mean(mix ** 2)), 1e-9)
if np.max(np.abs(mix)) > 0.89: mix *= 0.89 / np.max(np.abs(mix))
with wave.open(OUT, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix * 32767).astype(np.int16).tobytes())
rms = [20 * np.log10(np.sqrt(np.mean(mix[int(s * SR):int((s + 1) * SR)] ** 2)) + 1e-9) for s in range(int(DUR))]
print('SFX ok', OUT, 'per-second dB:', ' '.join('%.0f' % v for v in rms))
