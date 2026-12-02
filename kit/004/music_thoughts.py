# Video 004 music: lo-fi Rhodes + jazz brushes + upright-ish bass, rain ambience, 72 bpm, Eb major.
# Unique vs 001-003 (piano + kick beds). Signature SFX for this video: soft "thought bubble" blips,
# a filtered tape-stop on the hook cut, a door creak, low felt boom on big beats.
# Output: music_thoughts.wav (37 s stereo, video timeline). Then loudnorm to -15 LUFS.
import numpy as np, wave, os
SR = 44100; DUR = 37.0; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(404)
HERE = os.path.dirname(os.path.abspath(__file__))

def tt(d): return np.arange(int(SR * d)) / SR
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def lp(x, w): return np.convolve(x, np.ones(w) / w, mode="same")
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e

def rhodes(f, d=2.2, vel=1.0):
    t = tt(d)
    mod = np.sin(2 * np.pi * f * 1.0 * t) * (1.8 * vel) * np.exp(-t / 0.25)
    s = np.sin(2 * np.pi * f * t + mod) * np.exp(-t / 1.4)
    s += 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.5)
    s *= 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)          # tremolo
    return s * env(len(t), 0.004, 0.3) * vel
def bass(f, d):
    t = tt(d); s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return lp(s, 6) * np.exp(-t / 0.9) * env(len(t), 0.01, 0.15)
def brush(d=0.22, g=1.0):
    n = int(SR * d); x = rng.standard_normal(n)
    return (x - lp(x, 12)) * np.exp(-np.arange(n) / SR / (d / 3)) * 0.35 * g
def swish(d=0.5):
    n = int(SR * d); x = rng.standard_normal(n)
    return (x - lp(x, 20)) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 0.12
def rim():
    t = tt(0.06); return np.sin(2 * np.pi * 1700 * t) * np.exp(-t / 0.01) * 0.5
def pad(f, d):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * m * t + rng.uniform(0, 6)) for m in (1, 1.003, 0.997, 2.001))
    return lp(s, 30) * env(len(t), 1.2, 1.5) * 0.25
def blip(f=880):            # thought bubble pop
    t = tt(0.25); fr = f * (1 + 0.6 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.07) * 0.5
def boom(d=2.2):
    t = tt(d); return np.sin(2 * np.pi * np.cumsum(55 - 22 * t / d) / SR) * np.exp(-t / 0.7) + lp(rng.standard_normal(len(t)), 80) * np.exp(-t / 0.15) * 2
def tapestop(d=0.5):
    t = tt(d); fr = 466 * (1 - t / d) ** 2 + 20
    return lp(np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)), 25) * (1 - t / d) * 0.25
def creak(d=0.9):
    t = tt(d); fr = 180 + 60 * np.sin(t * 7) + 40 * t
    s = np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)) * (rng.random(len(t)) < 0.25)
    return lp(s, 18) * np.sin(np.pi * t / d) * 0.4
def rain(d, g=1.0):
    n = int(SR * d); x = rng.standard_normal(n)
    hiss = lp(x, 4) - lp(x, 40)
    drops = (rng.random(n) < 0.0016) * rng.standard_normal(n) * 3
    return (hiss * 0.18 + lp(drops, 3)) * env(n, 0.6, 0.6) * g
def crackle(d):
    n = int(SR * d); return (rng.random(n) < 0.0007) * rng.standard_normal(n) * 0.25

NOTE = {"Eb2": 77.8, "F2": 87.3, "G2": 98.0, "Ab2": 103.8, "Bb2": 116.5, "C3": 130.8,
        "D3": 146.8, "Eb3": 155.6, "F3": 174.6, "G3": 196.0, "Ab3": 207.7, "Bb3": 233.1,
        "C4": 261.6, "D4": 293.7, "Eb4": 311.1, "F4": 349.2, "G4": 392.0, "Ab4": 415.3, "Bb4": 466.2, "C5": 523.3, "D5": 587.3, "Eb5": 622.3}
CH = {"Ebmaj7": ("Eb2", ["G3", "Bb3", "D4", "Eb4"]), "Cm9": ("C3", ["Eb3", "G3", "Bb3", "D4"]),
      "Abmaj7": ("Ab2", ["G3", "C4", "Eb4", "Ab4"]), "Bb7sus": ("Bb2", ["F3", "Ab3", "C4", "Eb4"]),
      "Fm7": ("F2", ["Ab3", "C4", "Eb4", "F4"])}
BEAT = 60 / 72
PROG = ["Ebmaj7", "Cm9", "Abmaj7", "Bb7sus"]
MEL = ["Bb4", "G4", "C5", "Bb4", "Eb5", "D5", "C5", "Bb4"]

def section(t0, t1, gain=1.0, drums=True, mel=False, prog=PROG, sparse=False):
    t = t0; k = 0
    while t < t1 - 0.05:
        root, notes = CH[prog[k % len(prog)]]
        bar = 2 * BEAT
        roll = rng.uniform(0, 0.03)
        if not sparse or k % 2 == 0:
            for j, n in enumerate(notes):
                add(rhodes(NOTE[n], 2.8, 0.55), t + j * roll, 0.22 * gain, pan=-0.25 + 0.17 * j)
        add(bass(NOTE[root], bar * 0.95), t, 0.5 * gain * (0.5 if sparse else 1))
        if not sparse: add(bass(NOTE[root] * 1.5, BEAT * 0.8), t + 1.5 * BEAT, 0.25 * gain)
        if drums:
            for b in range(4):
                tb = t + b * BEAT / 2 + (0.03 if b % 2 else 0)            # lazy swing
                if tb < t1: add(brush(0.2, 0.9 if b % 2 == 0 else 0.6), tb, 0.6 * gain, pan=0.2)
            add(swish(BEAT * 0.9), t + BEAT, 0.8 * gain, pan=-0.2)
            if k % 2 == 1: add(rim(), t + BEAT * 1.5, 0.3 * gain)
        if mel:
            for j in range(2):
                n = MEL[(k * 2 + j) % len(MEL)]
                add(rhodes(NOTE[n], 1.6, 0.8), t + j * BEAT + 0.02, 0.17 * gain, pan=0.15)
        t += bar; k += 1

# ---- arc ----
add(boom(), 0.0, 0.55); add(rhodes(NOTE["Eb3"], 2, 1), 0.0, 0.25); add(rhodes(NOTE["Bb3"], 2, 1), 0.0, 0.2)
add(tapestop(0.45), 1.15, 0.5)
section(1.6, 15.0, gain=0.95, drums=True)                 # morning, bus, class
add(boom(1.6), 12.35, 0.35)                                # everyone turns
section(15.0, 20.0, gain=1.0, drums=True, mel=True)        # market (lightest moment)
add(boom(1.4), 17.6, 0.25)                                 # PIZZA
section(20.0, 25.0, gain=0.6, drums=False, sparse=True, prog=["Cm9", "Abmaj7"])       # alone, rain
add(pad(NOTE["C3"], 5.2), 24.8, 0.4); add(pad(NOTE["G3"], 5.2), 24.8, 0.25)   # mom: suspended pad, no beat
section(25.0, 30.0, gain=0.35, drums=False, sparse=True, prog=["Fm7", "Bb7sus"])
section(30.0, 37.0, gain=0.85, drums=False, mel=True, prog=["Abmaj7", "Ebmaj7", "Bb7sus", "Ebmaj7"])  # she stays
add(pad(NOTE["Eb3"], 7.0), 30.0, 0.8); add(pad(NOTE["Bb3"], 7.0), 30.0, 0.5)
# ---- SFX ----
for at in (0.2, 2.6, 5.9, 10.6, 15.6, 20.8, 26.6):
    add(blip(780 if at != 26.6 else 520), at, 0.28)
add(blip(1040), 17.6, 0.45); add(blip(700), 17.66, 0.3)
add(rain(5.0), 20.0, 0.7); add(rain(12.0), 25.0, 0.5); add(rain(5.2), 4.9, 0.45)    # bedroom night + bus windows
add(lp(rng.standard_normal(int(SR * 5)), 200) * 3 * env(int(SR * 5), 0.3, 0.3), 5.0, 0.25)  # bus rumble
add(creak(), 25.1, 0.5)
add(crackle(DUR), 0.0, 1.0)
# fade out
fo = int(1.2 * SR); L[-fo:] *= np.linspace(1, 0, fo); R[-fo:] *= np.linspace(1, 0, fo)
mix = np.stack([L, R], 1); mix *= 0.9 / np.abs(mix).max()
with wave.open(os.path.join(HERE, "music_raw.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("rms/s", [round(float(np.sqrt((mix[s * SR:(s + 1) * SR] ** 2).mean())), 3) for s in range(int(DUR))])
