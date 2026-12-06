"""sound for scene_controller_5s (5.0 s, 24 fps): room tone, soft music pad, controller button clicks,
'you win' jingle when the sister wins (frame 62), whoosh for her fist, soft chime when the brother points.
run:  blender -b --factory-startup -P kit/sfx_controller_5s.py -- OUT.wav"""
import sys, wave
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'sfx_controller_5s.wav'
SR = 44100; DUR = 5.0; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)
FPS = 24.0


def tt(d): return np.arange(int(SR * d)) / SR


def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))


def lp(x, w):
    return np.convolve(x, np.ones(w) / w, mode='same')


def tone(f, d, decay=None):
    t = tt(d); s = np.sin(2 * np.pi * f * t)
    if decay: s *= np.exp(-t / decay)
    return s


def click():                               # soft plastic button tap
    n = int(SR * 0.03); x = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * 0.004))
    return lp(x, 3) * 0.6 + tone(2400 + rng.uniform(-300, 300), 0.03, 0.005) * 0.2


def pad(d, notes, gain=0.12):
    t = tt(d); s = np.zeros(len(t))
    for f in notes:
        s += np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 1.5)
    return s * env(len(t), 0.4, 0.8) * gain


def blip(f, d=0.11):                       # soft 'game' note (rounded square)
    t = tt(d); s = np.tanh(3 * np.sin(2 * np.pi * f * t)) * 0.5
    return s * env(len(t), 0.004, 0.05)


def whoosh(d=0.4):
    n = int(SR * d); x = rng.standard_normal(n)
    return lp(x, 18) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 0.9


# room tone
add(lp(rng.standard_normal(N), 60) * 0.05, 0.0)
# music: warm pad, C major -> F major -> C/G (quiet, under everything)
add(pad(2.7, [261.6, 329.6, 392.0]), 0.0)
add(pad(1.4, [349.2, 440.0, 523.3]), 2.5)
add(pad(1.6, [392.0, 493.9, 587.3, 784.0], 0.1), 3.6)
# button mashing while they race (both kids, panned apart), faster near the end of the race
t = 0.15
while t < 62 / FPS - 0.05:
    add(click(), t, 0.35, pan=-0.4); add(click(), t + rng.uniform(0.03, 0.09), 0.3, pan=0.4)
    t += rng.uniform(0.11, 0.2) if t < 1.6 else rng.uniform(0.07, 0.12)
# she wins: little game jingle from the TV + her fist whoosh
w = 62 / FPS
for k, f in enumerate((784.0, 988.0, 1175.0, 1568.0)):
    add(blip(f, 0.12 if k < 3 else 0.35), w + k * 0.09, 0.32)
add(whoosh(0.35), w + 0.02, 0.25, pan=0.3)
# he points: soft chime
add(tone(1318.5, 0.8, 0.25) * 0.25 + tone(1975.5, 0.8, 0.15) * 0.08, 77 / FPS, 1.0, pan=-0.2)

mix = np.stack([L, R], 1)
fade = int(SR * 0.25); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
peak = np.max(np.abs(mix)); mix = mix / max(peak, 1e-6) * 0.85
pcm = (mix * 32767).astype(np.int16)
with wave.open(OUT, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes(pcm.tobytes())
print('SFX ok', OUT)
