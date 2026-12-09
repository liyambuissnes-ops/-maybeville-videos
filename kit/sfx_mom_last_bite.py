"""sound for scene_mom_last_bite (5.0 s, 24 fps). New music for this clip: harp arpeggio + soft bowed cello, 76 bpm,
E-flat major (Eb - Cm - Ab), seed 5121. Room: fridge hum + a wall-clock tick. SFX on the actions: plate sliding on the
wood table (frames 1-34) with a small settle, fork tap on the plate (frame 80), fork set down on the table (frame 114).
run:  blender -b --factory-startup -P kit/sfx_mom_last_bite.py -- OUT.wav"""
import sys, wave
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'sfx_mom_last_bite.wav'
SR = 48000; DUR = 5.0; N = int(SR * DUR); FPS = 24.0
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(5121)


def tt(d): return np.arange(int(SR * d)) / SR


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))


def lp(x, w):
    return np.convolve(x, np.ones(w) / w, mode='same')


def bp(x, lo, hi):                         # crude band-pass: difference of two moving averages
    return lp(x, max(1, int(SR / hi))) - lp(x, max(2, int(SR / lo)))


def hz(semi_from_a4): return 440.0 * 2 ** (semi_from_a4 / 12)


def note(name):
    names = dict(C=-9, D=-7, E=-5, F=-4, G=-2, A=0, B=2)
    s = names[name[0]] + (-1 if 'b' in name[1:-1] else 0) + 12 * (int(name[-1]) - 4)
    return hz(s)


def harp(f, d=2.2):                        # plucked string: bright attack, warm decay
    t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.35)
         + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.18))
    e = np.exp(-t / 0.9) * np.minimum(1, t / 0.004)
    return s * e


def cello(f, d, vib=4.8):                  # soft bowed tone: filtered saw, slow swell, gentle vibrato
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * vib * t))) / SR
    saw = sum(np.sin(k * ph) / k * (0.85 ** k) for k in range(1, 9))
    sw = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.7).clip(0, 1)
    return lp(saw, 6) * sw


# ---------------- music (quiet bed)
BEAT = 60 / 76.0
chords = [(0.0, ('Eb3', 'G3', 'Bb3', 'Eb4'), 'Eb2'), (4 * BEAT * 0.5 + 0.0, ('C3', 'Eb3', 'G3', 'C4'), 'C2'),
          (4 * BEAT, ('Ab2', 'C3', 'Eb3', 'Ab3'), 'Ab2')]
pat = (0, 1, 2, 3, 2, 1)
for k, (t0, ns, bass) in enumerate(chords):
    t1 = chords[k + 1][0] if k + 1 < len(chords) else DUR
    i = 0; t = t0 + (0.05 if k == 0 else 0)
    while t < t1 - 0.05:
        n = ns[pat[i % len(pat)]]
        add(harp(note(n)), t, 0.16 * (1.0 if i % 3 else 1.2), pan=-0.25 + 0.1 * (i % 3))
        t += BEAT / 2; i += 1
    add(cello(note(bass) * 2, t1 - t0 + 0.6), t0, 0.11, pan=0.2)
add(harp(note('G4'), 2.4), 4.2, 0.1, pan=-0.1)                       # a high note as he smiles

# ---------------- room: fridge hum + clock tick
t = tt(DUR)
hum = 0.6 * np.sin(2 * np.pi * 58 * t) + 0.3 * np.sin(2 * np.pi * 116 * t) + lp(rng.standard_normal(N), 40) * 2.0
add(hum * 0.012, 0.0)
add(lp(rng.standard_normal(N), 25) * 0.025, 0.0, pan=0.3)              # air
for s in np.arange(0.35, DUR, 1.0):
    n = int(SR * 0.02); x = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.0015))
    add(bp(x, 1500, 6000), s, 0.05, pan=-0.5)

# ---------------- plate slide on wood (speed follows the plate's ease, frames -8..34)
f0, f1 = -8.0, 34.0
spd = np.zeros(N); tf = np.arange(N) / SR * FPS + 1                    # frame number per sample
u = np.clip((tf - f0) / (f1 - f0), 0, 1); spd = np.sin(np.pi * u) * (tf <= f1)
scrape = bp(rng.standard_normal(N), 250, 2200) * (1 + 0.3 * np.sin(2 * np.pi * 31 * t))
add(scrape * spd ** 1.5 * 0.22, 0.0, pan=-0.15)
n = int(SR * 0.25); tc = np.arange(n) / SR                             # small ceramic settle when she lets go
settle = sum(np.sin(2 * np.pi * fr * tc) * np.exp(-tc / dc) * a for fr, dc, a in ((1850, 0.05, 1), (3120, 0.03, 0.6), (4900, 0.02, 0.3)))
add(settle, (34 - 1) / FPS, 0.05, pan=-0.15)

# ---------------- fork on the plate (frame 80) + fork lifting off (82) + set down on the table (114)
n = int(SR * 0.5); tc = np.arange(n) / SR
clink = sum(np.sin(2 * np.pi * fr * tc) * np.exp(-tc / dc) * a for fr, dc, a in ((2350, 0.12, 1.0), (3710, 0.08, 0.6), (5230, 0.05, 0.4), (6900, 0.03, 0.2)))
clink += bp(rng.standard_normal(n), 3000, 9000) * np.exp(-tc / 0.004) * 0.6
add(clink, (80 - 1) / FPS, 0.12, pan=0.15)
add(clink[:int(SR * 0.15)] * np.exp(-tc[:int(SR * 0.15)] / 0.02), (82 - 1) / FPS, 0.04, pan=0.15)
knock = np.sin(2 * np.pi * 220 * tc) * np.exp(-tc / 0.04) + bp(rng.standard_normal(n), 600, 4000) * np.exp(-tc / 0.006) * 0.8
add(knock * 0.5 + clink * 0.3, (114 - 1) / FPS, 0.09, pan=0.1)
# soft chewing (frames 98-112): muted little mouth clicks
for fch in (101, 104, 107, 110):
    m = int(SR * 0.05); x = bp(rng.standard_normal(m), 300, 1500) * np.exp(-np.arange(m) / (SR * 0.012))
    add(x, (fch - 1) / FPS, 0.06, pan=0.15)

mix = np.stack([L, R], 1)
fi = int(SR * 0.01); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fade = int(SR * 0.2); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
rms = np.sqrt(np.mean(mix ** 2)); mix *= 10 ** (-17 / 20) / max(rms, 1e-9)       # about -17 dBFS RMS (~ -15 LUFS)
pk = np.max(np.abs(mix))
if pk > 0.89:
    mix *= 0.89 / pk
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())
sec = [20 * np.log10(np.sqrt(np.mean(mix[int(i * SR):int((i + 1) * SR)] ** 2)) + 1e-9) for i in range(5)]
print('SFX ok', OUT, 'peak %.2f' % np.max(np.abs(mix)), 'rms/sec dB', ' '.join('%.1f' % v for v in sec))
