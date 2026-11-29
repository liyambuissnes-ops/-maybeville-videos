# Calm storytelling bed for video 002 (replaces the bouncy 90 bpm piano + arcade bleeps).
# Modelled on the user's reference (LECUDEN "pause time"): slow ~66 bpm, warm and bass-heavy,
# one continuous bed under the voice, few subtle SFX.  Output: music_calm.wav next to this file
# (39.5 s stereo, video timeline incl. the 1 s hook).
import numpy as np, wave, os
SR = 44100; HOOK = 1.0; DUR = 39.5; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(11)
BEAT = 60 / 66; BAR = 4 * BEAT

def tt(d): return np.arange(int(SR * d)) / SR
def env(n, a, r):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na) ** 2; e[-nr:] *= np.linspace(1, 0, nr) ** 2; return e
def add(sig, at, gain=1.0, pan=0.0, absolute=False):
    if not absolute: at += HOOK
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))
def hz(n):  # 'A3' -> Hz
    names = {'C': -9, 'D': -7, 'E': -5, 'F': -4, 'G': -2, 'A': 0, 'B': 2}
    return 440 * 2 ** ((names[n[0]] + (1 if '#' in n else 0) + 12 * (int(n[-1]) - 4)) / 12)

def felt_piano(f, d=4.0, vel=1.0):
    t = tt(d); s = sum(a * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * np.exp(-t * (0.9 + 0.8 * h))
                       for h, a in ((1, 1.0), (2, 0.35), (3, 0.12), (4, 0.05)))
    s = lowpass(s, 1800) * env(len(t), 0.012, 1.2)
    return s * vel
def pad(notes, d):
    t = tt(d); out = np.zeros(len(t))
    for n in notes:
        f = hz(n)
        for det in (-0.12, 0.0, 0.12):
            out += np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6)) * 0.33
            out += 0.12 * np.sin(2 * np.pi * 2 * (f + det) * t + rng.uniform(0, 6))
    out *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.18 * t)
    return lowpass(out, 1200) * env(len(t), 1.2, 1.4) / len(notes)
def sub(n, d):
    t = tt(d); f = hz(n)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)) * env(len(t), 0.25, 0.9)
def soft_kick():
    t = tt(0.5)
    return np.sin(2 * np.pi * np.cumsum(48 + 60 * np.exp(-t * 25)) / SR) * np.exp(-t / 0.18)
def brush():
    n = int(SR * 0.18); x = rng.standard_normal(n)
    x = x - lowpass(x, 5000)
    return x * env(n, 0.01, 0.15) * 0.5
def chime(f):
    t = tt(2.0)
    return (np.sin(2 * np.pi * f * t) * 0.5 + np.sin(2 * np.pi * 2.76 * f * t) * 0.12) * np.exp(-t / 0.6) * env(len(t), 0.004, 0.5)
def boom(d=3.0):
    t = tt(d)
    return np.sin(2 * np.pi * np.cumsum(55 - 20 * t / d) / SR) * np.exp(-t / 0.9) + lowpass(rng.standard_normal(len(t)), 150) * np.exp(-t / 0.3) * 1.5
def swell(d):
    n = int(SR * d); x = lowpass(rng.standard_normal(n), 900)
    return x * np.linspace(0, 1, n) ** 3 * env(n, 0.01, 0.1) * 0.6
def crackle(d):
    n = int(SR * d); x = np.zeros(n); idx = rng.integers(0, n, int(d * 40)); x[idx] = rng.uniform(-1, 1, len(idx))
    return lowpass(x, 6000) * 0.5 + lowpass(rng.standard_normal(n), 3000) * 0.015

# chords: Am - F - C - G, one bar each
PROG = [("A2", ["A3", "C4", "E4"], ["E4", "C5", "A4"]),
        ("F2", ["F3", "A3", "C4"], ["C5", "A4", "F4"]),
        ("C3", ["G3", "C4", "E4"], ["E4", "G4", "C5"]),
        ("G2", ["G3", "B3", "D4"], ["D5", "B4", "G4"])]

def bed(t0, t1, piano=True, pulse=True, padg=1.0, pianog=1.0):
    t = t0; k = 0
    while t < t1 - 0.5:
        root, chord, mel = PROG[k % 4]; d = min(BAR, t1 - t)
        add(sub(root, d + 0.6), t, 0.30)
        add(pad(chord, d + 1.2), t, 0.55 * padg)
        if piano:
            add(felt_piano(hz(chord[0]) , 4.5, 0.8), t, 0.30 * pianog, -0.2)
            for j, n in enumerate(mel):
                tj = t + (j * 1.33 + 0.5) * BEAT
                if tj < t1 - 0.3: add(felt_piano(hz(n), 3.5, 0.7), tj, 0.22 * pianog, 0.25 - 0.2 * j)
        if pulse:
            for b in range(4):
                tb = t + b * BEAT
                if tb < t1 - 0.2:
                    if b in (0, 2): add(soft_kick(), tb, 0.38)
                    add(brush(), tb + BEAT / 2, 0.05, 0.3)
        t += BAR; k += 1

# ---------- timeline (story time; video time = t + 1 s) ----------
add(crackle(DUR), 0.0, 0.5, absolute=True)
bed(0.0, 11.1)                                 # morning street + cafe: calm pulse
bed(11.1, 14.9, pulse=False, pianog=0.6)      # best friend, "2 days": pulse drops out
bed(14.9, 19.9, pianog=0.9)                    # arcade: pulse back, still soft
bed(19.9, 29.9, pulse=False, padg=1.25)        # sunset + hug: no pulse, warmer pad
bed(29.9, 33.0, piano=False, pulse=False, padg=0.8)  # walking home: thin
add(swell(1.1), 31.75, 0.25)                   # into the mirror
add(boom(3.0), 32.85, 0.55); add(chime(hz("D5")) + 0.6 * chime(hz("F#5")), 32.85, 0.35)
add(pad(["A3", "C4", "E4"], 6.0), 33.2, 0.4); add(sub("A2", 5.0), 33.2, 0.35)
add(felt_piano(hz("A3"), 5.0, 0.9), 35.2, 0.30); add(felt_piano(hz("E4"), 4.0, 0.7), 36.1, 0.2)
add(felt_piano(hz("C5"), 3.5, 0.6), 37.0, 0.14)
# numbers appearing: soft chimes only
for tn in (0.4, 1.0, 5.25): add(chime(hz("E6") if tn < 5 else hz("C6")), tn, 0.10)
add(chime(hz("A4")), 11.55, 0.22); add(boom(1.6), 11.55, 0.12)
add(chime(hz("D5")), 20.0, 0.14)
# hook: low hit + chime, swell into the story
add(boom(2.0), 0.0, 0.5, absolute=True); add(chime(hz("D5")) + 0.6 * chime(hz("F#5")), 0.02, 0.3, absolute=True)
add(pad(["A3", "C4", "E4"], 1.4), 0.0, 0.5, absolute=True)

mix = np.stack([L, R], 1); mix *= 0.89 / np.abs(mix).max()
fi = int(0.05 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(1.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "music_calm.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok rms/s", [round(float(np.sqrt((mix[s * SR:(s + 1) * SR] ** 2).mean())), 3) for s in range(int(DUR))])
