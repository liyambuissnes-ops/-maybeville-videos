"""Video 009 music + SFX (35.0 s, 24 fps). NEW for this video: music box lullaby + soft string pad + felt bass pluck,
66 bpm, F major (F - Dm - Bb - C); the twist (25 s) swells the strings and lands on Bb - C - F. Seed 9009.
SFX: wooden stair creaks + soft steps on every foot landing (kit/009/frames/sN/steps.json), a glass-bell ping when each
tag appears, a warm shimmer on FIRST TIME (25.2 s), a quiet clock tick in the night sections.
No scipy / soundfile on this machine: numpy + wave only (same as kit/sfx_mom_last_bite.py).
run:  blender -b --factory-startup -P kit/009/music_009.py -- OUT.wav [DUR]"""
import sys, os, wave, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = a[0] if a else 'music_009.wav'
DUR = float(a[1]) if len(a) > 1 else 35.0
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000; N = int(SR * DUR); FPS = 24.0
L = np.zeros(N + SR * 3); R = np.zeros(N + SR * 3)
rng = np.random.default_rng(9009)
BEAT = 60 / 66.0


def tt(d): return np.arange(int(SR * d)) / SR


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= len(L) or i < 0: return
    j = min(len(L), i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)); R[i:j] += s * np.sqrt(0.5 * (1 + pan))


def lp(x, w):
    w = max(1, int(w)); return np.convolve(x, np.ones(w) / w, mode='same')


def note(n):
    names = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'B': 2}
    s = names[n[0]] + (1 if '#' in n else -1 if 'b' in n[1:-1] else 0) + 12 * (int(n[-1]) - 4)
    return 440.0 * 2 ** (s / 12)


def musicbox(f, d=2.4, vel=1.0):
    """metal tine: inharmonic partials, instant attack, bright part dies fast"""
    t = tt(d)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.6)
         + 0.35 * np.sin(2 * np.pi * f * 2.0 * t + 0.3) * np.exp(-t * 3.5)
         + 0.18 * np.sin(2 * np.pi * f * 4.17 * t + 1.1) * np.exp(-t * 7.0)
         + 0.07 * np.sin(2 * np.pi * f * 6.9 * t) * np.exp(-t * 14.0))
    s *= np.minimum(1, t / 0.0015)
    return s * vel * 0.5


def pad(f, d, att=1.4, rel=1.6):
    """soft string pad: 3 detuned saws, low-passed, slow swell, gentle vibrato"""
    t = tt(d + rel)
    vib = 1 + 0.003 * np.sin(2 * np.pi * 4.6 * t)
    s = np.zeros(len(t))
    for dt in (-0.004, 0.0, 0.0045):
        ph = np.cumsum(f * (1 + dt) * vib) / SR
        s += 2 * (ph % 1.0) - 1
    s = lp(lp(s, SR / (f * 3.2)), SR / (f * 4.0))
    env = np.minimum(1, t / att) * np.where(t < d, 1.0, np.exp(-(t - d) / (rel / 3)))
    return s * env * 0.22


def bass(f, d=1.6):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return s * np.exp(-t * 2.2) * np.minimum(1, t / 0.006) * 0.45


def noise_burst(d, w, decay):
    t = tt(d); n = rng.standard_normal(len(t))
    return lp(n, w) * np.exp(-t * decay)


# ------------------------------------------------------------------ chords + melody
PROG = [('F', ['F3', 'A3', 'C4'], 'F2'), ('Dm', ['D3', 'F3', 'A3'], 'D2'), ('Bb', ['Bb2', 'D3', 'F3'], 'Bb1'), ('C', ['C3', 'E3', 'G3'], 'C2')]
TWIST = [('Bb', ['Bb2', 'D3', 'F3', 'A3'], 'Bb1'), ('C', ['C3', 'E3', 'G3', 'Bb3'], 'C2'), ('F', ['F3', 'A3', 'C4', 'F4'], 'F2')]
# lullaby motif (beats, note); repeats with small changes
MOTIF = [(0, 'C6'), (1, 'A5'), (1.5, 'F5'), (2, 'G5'), (3, 'A5'),
         (4, 'D6'), (5, 'C6'), (5.5, 'A5'), (6, 'F5'), (7, 'G5'),
         (8, 'Bb5'), (9, 'A5'), (9.5, 'G5'), (10, 'F5'), (11, 'D5'),
         (12, 'E5'), (13, 'G5'), (14, 'C6'), (15, 'Bb5')]
BAR = 4 * BEAT
t0 = 0.05
# music box from frame 1 (the hook): alone for the first bar, then the bed joins
k = 0; bar = 0
while t0 + bar * BAR < 25.0:
    for b, n in MOTIF:
        tm = t0 + (bar * 4 + b) * BEAT
        if tm >= 25.0:
            break
        add(musicbox(note(n), vel=0.85 + 0.15 * rng.random()), tm, 0.9, pan=0.15 * np.sin(tm))
    bar += 4
for i in range(int(25.0 / BAR) + 1):
    tm = t0 + i * BAR
    if tm >= 25.0: break
    name, ch, bn = PROG[i % 4]
    g = 0.35 if tm < 5.0 else 0.75
    for n in ch:
        add(pad(note(n), BAR * 0.98), tm, g, pan=rng.uniform(-0.3, 0.3))
    if tm >= 4.5:
        add(bass(note(bn)), tm, 0.9); add(bass(note(bn)), tm + 2 * BEAT, 0.6)
# the twist: strings swell, music box slows to half time, lands on F at the end card
TW = 25.0
for i, (name, ch, bn) in enumerate(TWIST):
    tm = TW + i * BAR * (0.9 if i < 2 else 1.0)
    d = BAR * (0.9 if i < 2 else 2.2)
    for n in ch:
        add(pad(note(n), d, att=1.0 if i else 0.6, rel=2.5), tm, 1.05, pan=rng.uniform(-0.35, 0.35))
        add(pad(note(n) * 2, d, att=1.6, rel=2.5), tm, 0.35, pan=rng.uniform(-0.5, 0.5))
    add(bass(note(bn), 2.6), tm, 1.0)
for b, n in [(0, 'F5'), (2, 'A5'), (4, 'C6'), (6, 'Bb5'), (8, 'A5'), (10, 'G5'), (12, 'A5'), (14, 'F5'), (17, 'C6'), (18, 'A5'), (19, 'F5')]:
    tm = TW + b * BEAT * 0.5 * 1.5
    if tm < DUR - 0.6:
        add(musicbox(note(n), 3.0), tm, 0.85)

# ------------------------------------------------------------------ SFX
def creak(tm, g=1.0):
    t = tt(0.32); f = 180 + 70 * rng.random()
    s = np.sin(2 * np.pi * (f * t + 30 * t * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t))
    s *= np.exp(-t * 9) * np.minimum(1, t / 0.02)
    add(lp(s + 0.3 * rng.standard_normal(len(t)) * np.exp(-t * 40), 6) * 0.25, tm, g, pan=-0.2)


def step(tm, g=1.0):
    add(noise_burst(0.12, 28, 40) * 0.5, tm, g, pan=-0.1)


def ping(tm, g=1.0):
    for f, gg in ((note('A6'), 1.0), (note('E7'), 0.5)):
        t = tt(2.2); add(np.sin(2 * np.pi * f * t) * np.exp(-t * 2.8) * np.minimum(1, t / 0.002) * 0.16 * gg, tm, g, pan=0.25)


def shimmer(tm):
    for i, n in enumerate(['F6', 'A6', 'C7', 'F7', 'A7']):
        add(musicbox(note(n), 2.5, 0.6), tm + i * 0.07, 0.5, pan=-0.4 + i * 0.2)


for s in range(1, 8):
    p = os.path.join(HERE, 'frames', 's%d' % s, 'steps.json')
    base = (s - 1) * 5.0
    if os.path.exists(p):
        for fr in json.load(open(p)):
            tm = base + (fr - 1) / FPS
            if tm < DUR:
                step(tm, 0.8); creak(tm + 0.03, 0.55 + 0.4 * rng.random())
FIRST = 25.2
for s in range(1, 7):
    tm = (s - 1) * 5.0 + 0.05
    if s == 6:
        continue
    ping(tm, 1.0)
ping(FIRST, 0.6); shimmer(FIRST)
for s in (1, 4, 7):                                      # quiet clock in the night sections
    for i in range(5):
        tm = (s - 1) * 5.0 + 0.4 + i
        if tm < DUR:
            add(noise_burst(0.03, 3, 120) * 0.08, tm, 1.0, pan=0.5)

# ------------------------------------------------------------------ mix: tiny room reverb, fades, loudness
def verb(x):
    y = x.copy()
    for d, g in ((0.031, 0.25), (0.047, 0.2), (0.073, 0.16), (0.11, 0.12), (0.17, 0.08)):
        i = int(d * SR); y[i:] += x[:-i] * g
    return lp(y, 3)


L = verb(L)[:N]; R = verb(R)[:N]
fade = np.ones(N); fo = int(1.2 * SR); fade[-fo:] = np.linspace(1, 0, fo) ** 1.5
mix = np.stack([L * fade, R * fade], 1)
rms = np.sqrt(np.mean(mix ** 2)); mix *= 10 ** (-17 / 20) / max(rms, 1e-9)        # about -17 dBFS RMS (~ -15 LUFS)
pk = np.abs(mix).max()
if pk > 0.95:
    mix *= 0.95 / pk
sec_rms = [20 * np.log10(np.sqrt(np.mean(mix[int(i * SR):int((i + 1) * SR)] ** 2)) + 1e-9) for i in range(int(DUR))]
print('PEAK %.2f  per-second dBFS min %.1f max %.1f' % (np.abs(mix).max(), min(sec_rms), max(sec_rms)))
pcm = (mix * 32767).astype('<i2')
with wave.open(OUT, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())
print('WROTE', OUT)
