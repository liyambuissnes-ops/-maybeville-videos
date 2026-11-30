# Music bed + subtle SFX for video 003 (30 s). Writes sfx_cars.wav next to this file.
import numpy as np, wave, os
SR = 44100; DUR = 30.0; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(5)
def tt(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def lp_fast(x, w): return np.convolve(x, np.ones(w) / w, mode="same")
def tone(f, d, decay=None):
    t = tt(d); ph = 2 * np.pi * (np.cumsum(f(t)) / SR if callable(f) else f * t)
    s = np.sin(ph)
    if decay: s *= np.exp(-t / decay)
    return s
def whoosh(d=0.45):
    n = int(SR * d); x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    for s0 in range(0, n, seg):
        k = s0 / n; w = int(3 + 40 * (1 - np.sin(np.pi * k)))
        out[s0:s0 + seg] = lp_fast(x[s0:s0 + seg + 64], w)[:len(out[s0:s0 + seg])]
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 0.9
def boom(d=2.0):
    t = tt(d)
    return tone(lambda u: 70 - 35 * u / d, d) * np.exp(-t / 0.6) + lp_fast(rng.standard_normal(len(t)), 60) * np.exp(-t / 0.2) * 2
def tick(f=4200): return tone(f, 0.04, decay=0.008) * 0.6
def chime(f=2093): return tone(f, 1.2, decay=0.35) * 0.3 + tone(f * 1.5, 1.2, decay=0.25) * 0.15 + tone(f * 2, 1.2, decay=0.15) * 0.08
def piano(f, d=1.6, vel=1.0):
    t = tt(d); s = sum(a * np.sin(2 * np.pi * f * h * t) for h, a in ((1, .6), (2, .25), (3, .12), (4, .05)))
    return s * np.exp(-t / 0.8) * env(len(t), 0.004, 0.3) * vel
def kick():
    t = tt(0.35); return np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t / 0.12)
def pad(d, freqs, g=0.05):
    t = tt(d); out = np.zeros(len(t))
    for f in freqs: out += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * t + f))
    return out * g * env(len(t), 1.0, 1.5)
def traffic(d):
    n = int(SR * d); x = lp_fast(rng.standard_normal(n), 40) * 1.2
    hum = np.sin(2 * np.pi * 62 * tt(d)) * 0.15 + np.sin(2 * np.pi * 91 * tt(d)) * 0.08
    return (x + hum) * env(n, 0.3, 0.05)
def crowd(d):
    n = int(SR * d); x = lp_fast(rng.standard_normal(n), 14) * 0.5
    return x * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * tt(d))) * env(n, 0.4, 0.6)
def chirp():
    d = 0.12; return tone(lambda u: 3200 + 1800 * np.sin(u * 60), d) * env(int(SR * d), 0.01, 0.05) * 0.25
def bell():
    return tone(1568, 0.6, decay=0.2) * 0.35 + tone(2093, 0.6, decay=0.15) * 0.2

NOTE = {"C2": 65.4, "F2": 87.3, "G2": 98.0, "A2": 110.0, "C3": 130.8, "D3": 146.8, "E3": 164.8, "F3": 174.6, "G3": 196.0,
        "A3": 220.0, "B3": 246.9, "C4": 261.6, "D4": 293.7, "E4": 329.6, "F4": 349.2, "G4": 392.0, "A4": 440.0, "C5": 523.3}
CH = {"C": ["C2", "C4", "E4", "G4", "C5"], "G": ["G2", "G3", "B3", "D4", "G4"], "Am": ["A2", "A3", "C4", "E4", "A4"], "F": ["F2", "F3", "A3", "C4", "F4"]}
BEAT = 60 / 96
def music(t0, t1, prog, busy, gain=1.0, drums=True):
    t = t0; k = 0
    while t < t1:
        c = CH[prog[k % 4]]
        add(piano(NOTE[c[0]], 2.4, 0.9), t, 0.45 * gain)
        for j, n in enumerate(busy):
            tj = t + j * 2 * BEAT / len(busy)
            if tj < t1: add(piano(NOTE[c[n]], 1.0, 0.6), tj, 0.2 * gain, pan=0.3 if j % 2 else -0.3)
        if drums:
            for b in range(2):
                if t + b * BEAT < t1: add(kick(), t + b * BEAT, 0.3 * gain)
        t += 2 * BEAT; k += 1

# hook (100 years): calm, airy
add(pad(1.4, [261.6, 329.6, 392.0], 0.06), 0.0)
add(chime(1568), 0.0, 0.35); add(whoosh(0.5), 0.75, 0.4)
# rush hour: traffic + tense pulse
add(traffic(1.25), 1.0, 0.22)
for k in range(5): add(kick(), 1.0 + k * 0.25, 0.35)
# the vanish: boom, swoosh, the traffic noise cuts to silence
add(whoosh(0.4), 2.0, 0.45); add(boom(2.2), 2.2, 0.6); add(chime(587) + chime(880) * 0.6, 2.2, 0.35)
for k in range(14): add(tick(), 2.2 + k * 0.04, 0.35 + 0.02 * k)        # counter crash ticks
add(tick(2600), 2.78, 0.8)
add(crowd(2.0), 2.6, 0.05)
add(pad(2.3, [220.0, 261.6, 329.6], 0.07), 2.4)
add(piano(NOTE["A3"], 2.0, 0.7), 3.0, 0.35); add(piano(NOTE["E4"], 1.8, 0.5), 3.6, 0.25)
# music builds era by era
music(4.5, 12.5, ["C", "G", "Am", "F"], [1, 2, 3, 2], 0.9)
add(crowd(4.0), 4.5, 0.08)
for k in range(5): add(bell(), 8.9 + k * 0.7, 0.12, pan=-0.4 + 0.2 * k)   # bike bells (month)
music(12.5, 16.5, ["Am", "F", "C", "G"], [2, 3], 0.75, drums=False)       # 1 year: sparse
music(16.5, 27.0, ["F", "C", "G", "Am"], [1, 2, 3, 4, 3, 2], 1.0)          # 10 years -> 100 years: full, hopeful
add(pad(10.5, [174.6, 261.6, 349.2], 0.035), 16.5)
for k in range(16): add(chirp(), 21.8 + k * 0.33 + rng.uniform(0, 0.15), 0.6, pan=rng.uniform(-0.7, 0.7))   # birdsong
# whoosh on every time jump
for c in (4.5, 8.5, 12.5, 16.5, 21.5):
    add(whoosh(0.45), c - 0.22, 0.4); add(tick(3000), c, 0.4)
# end card
add(whoosh(0.6), 26.8, 0.3)
add(piano(NOTE["C4"], 3.5, 0.8), 27.1, 0.45); add(piano(NOTE["E4"], 3.0, 0.6), 27.6, 0.35)
add(piano(NOTE["G4"], 3.0, 0.6), 28.1, 0.3); add(piano(NOTE["C2"], 4.0, 0.8), 27.1, 0.35)
add(pad(3.0, [261.6, 329.6, 392.0], 0.05), 27.0)

mix = np.stack([L, R], 1); peak = np.max(np.abs(mix)); mix = mix / max(peak, 1e-6) * 0.89
fo = int(1.0 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
rms = [float(np.sqrt(np.mean(mix[i * SR:(i + 1) * SR] ** 2))) for i in range(int(DUR))]
print("rms/s:", " ".join("%.3f" % r for r in rms))
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx_cars.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok")
