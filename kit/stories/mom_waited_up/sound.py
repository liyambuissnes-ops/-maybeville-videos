"""sound for mom_waited_up (5 s, 24 fps): quiet harp in D major (D - Bm - G), 70 bpm; fridge hum, wall clock tick;
mug lift + set down (sip around frames 10-50), keys + front door at frame 58, a soft high note as she smiles (frame 76).
run: blender -b --factory-startup -P kit/stories/mom_waited_up/sound.py -- OUT.wav"""
import sys, wave
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1]
SR = 48000; DUR = 5.0; N = int(SR * DUR); FPS = 24.0
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(712)


def tt(d): return np.arange(int(SR * d)) / SR
def fr(f): return (f - 1) / FPS
def lp(x, w): return np.convolve(x, np.ones(w) / w, mode='same')
def bp(x, lo, hi): return lp(x, max(1, int(SR / hi))) - lp(x, max(2, int(SR / lo)))


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))


def note(n):
    s = dict(C=-9, D=-7, E=-5, F=-4, G=-2, A=0, B=2)[n[0]] + (1 if '#' in n else 0) + 12 * (int(n[-1]) - 4)
    return 440.0 * 2 ** (s / 12)


def harp(f, d=2.4):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.3)
    return s * np.exp(-t / 1.0) * np.minimum(1, t / 0.004)


def ping(freqs, d=0.4):
    t = tt(d); return sum(np.sin(2 * np.pi * f_ * t) * np.exp(-t / dc) * a for f_, dc, a in freqs)


BEAT = 60 / 70.0
chords = [(0.0, ('D3', 'F#3', 'A3', 'D4')), (2 * BEAT, ('B2', 'D3', 'F#3', 'B3')), (4 * BEAT, ('G2', 'B2', 'D3', 'G3'))]
for k, (t0, ns) in enumerate(chords):
    t1 = chords[k + 1][0] if k + 1 < len(chords) else DUR
    t = t0 + 0.05; i = 0
    while t < t1 - 0.05:
        add(harp(note(ns[(0, 1, 2, 3, 2, 1)[i % 6]])), t, 0.13, pan=-0.2 + 0.1 * (i % 3)); t += BEAT / 2; i += 1
add(harp(note('A4'), 2.6), fr(76), 0.1, pan=-0.1)

t = tt(DUR)
add((0.6 * np.sin(2 * np.pi * 58 * t) + 0.3 * np.sin(2 * np.pi * 116 * t) + lp(rng.standard_normal(N), 40) * 2) * 0.012, 0)
add(lp(rng.standard_normal(N), 25) * 0.02, 0, pan=0.3)
for s in np.arange(0.4, DUR, 1.0):
    n = int(SR * 0.02); x = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.0015)); add(bp(x, 1500, 6000), s, 0.05, pan=-0.5)

cer = ping(((1650, 0.05, 1), (2900, 0.03, 0.5), (4400, 0.02, 0.3)), 0.25)
add(cer, fr(20), 0.04, pan=0.1)                                  # mug lifts off the table
add(cer + ping(((220, 0.04, 1),), 0.25) * 0.5, fr(72), 0.07, pan=0.1)   # set down
n = int(SR * 0.9); tc = np.arange(n) / SR                         # keys + latch + door, off-screen right
jingle = sum(bp(rng.standard_normal(n), 3500, 9000) * np.exp(-((tc - o) / 0.02) ** 2) for o in (0.05, 0.11, 0.16, 0.24, 0.31))
latch = ping(((900, 0.03, 1), (1900, 0.02, 0.5)), 0.9); latch = np.roll(latch, int(SR * 0.45))
add(jingle * 0.5 + latch * 0.35, fr(56), 0.09, pan=0.6)
door = bp(rng.standard_normal(int(SR * 0.5)), 80, 500) * np.exp(-tt(0.5) / 0.12)
add(door, fr(68), 0.12, pan=0.6)

mix = np.stack([L, R], 1)
fi = int(SR * 0.01); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fd = int(SR * 0.2); mix[-fd:] *= np.linspace(1, 0, fd)[:, None]
mix *= 10 ** (-17 / 20) / max(np.sqrt(np.mean(mix ** 2)), 1e-9)
if np.max(np.abs(mix)) > 0.89: mix *= 0.89 / np.max(np.abs(mix))
with wave.open(OUT, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix * 32767).astype(np.int16).tobytes())
print('SFX ok', OUT)
