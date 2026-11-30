# Music bed + SFX for video 003 v2 (city, 50 s). Writes sfx_city.wav next to this file.
import numpy as np, wave, os
SR = 44100; DUR = 50.0; N = int(SR * DUR)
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


def horn(f=410, d=0.35):
    t = tt(d); s = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * t)) * 0.4
    return lp_fast(s, 6) * env(len(t), 0.01, 0.06)
def hiss(d=0.6):
    n = int(SR * d); return rng.standard_normal(n) * np.exp(-np.arange(n) / SR / 0.25) * 0.4
def beep(): return tone(2900, 0.06) * env(int(SR * 0.06), 0.003, 0.02) * 0.35
def cheer(d=1.5):
    n = int(SR * d); return lp_fast(rng.standard_normal(n), 8) * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5 * 1.4
def thump(): return tone(lambda u: 110 - 60 * u / 0.15, 0.15, decay=0.04) * 0.9
def roll(d):
    n = int(SR * d); return lp_fast(rng.standard_normal(n), 30) * 0.8 * env(n, 0.3, 0.3)
def tram_bell(): return (tone(1046, 0.5, decay=0.12) + tone(1568, 0.5, decay=0.08) * 0.6) * 0.5
def wind(d):
    n = int(SR * d); x = lp_fast(rng.standard_normal(n), 120) * 3.0
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * np.arange(n) / SR)) * env(n, 1.0, 1.0)

# ---- 0-2 hook: the silent overgrown future
add(wind(2.2), 0.0, 0.08); add(pad(2.2, [261.6, 329.6, 392.0], 0.06), 0.0)
for k in range(6): add(chirp(), 0.1 + k * 0.28 + rng.uniform(0, 0.1), 0.6, pan=rng.uniform(-0.7, 0.7))
add(chime(1568), 0.3, 0.4); add(whoosh(0.5), 1.75, 0.45)
# ---- 2-11 the busy city
add(traffic(9.0), 2.0, 0.28); add(crowd(9.0), 2.0, 0.10)
BEAT2 = 60 / 112
t = 2.0; k = 0
while t < 10.95:
    add(kick(), t, 0.35)
    add(tick(6000) * 0.5, t + BEAT2 / 2, 0.25, pan=0.3)
    if k % 2: add(piano(NOTE["A2"], 0.6, 0.7), t, 0.25)
    t += BEAT2; k += 1
for th, f_, pan in ((2.6, 410, -0.4), (3.4, 380, 0.5), (4.9, 450, -0.2), (6.9, 400, 0.3), (7.3, 430, -0.5), (8.6, 370, 0.6), (9.4, 420, 0.0), (10.2, 395, -0.3)):
    add(horn(f_, 0.25 + 0.2 * rng.random()), th, 0.22, pan=pan)
add(hiss(0.6), 6.8, 0.12, pan=0.4)                  # bus air brakes at the red light
for k in range(12): add(beep(), 7.0 + k * 0.33, 0.25, pan=-0.2)   # crossing signal
# ---- 11.0 the vanish: the city noise stops dead
add(whoosh(0.35), 10.75, 0.5); add(boom(2.4), 11.0, 0.65); add(chime(587) + chime(880) * 0.6, 11.0, 0.4)
for k in range(14): add(tick(), 11.0 + k * 0.04, 0.35 + 0.02 * k)
add(tick(2600), 11.58, 0.8)
add(pad(3.0, [110.0, 164.8, 220.0], 0.07), 11.2)
add(crowd(2.8), 11.4, 0.04)
# ---- +1 hour
add(whoosh(0.45), 13.78, 0.4); add(tick(3000), 14.0, 0.4)
add(crowd(6.0), 14.0, 0.12)
music(14.0, 20.0, ["Am", "F", "C", "G"], [2, 3], 0.75, drums=False)
# ---- +1 week
add(whoosh(0.45), 19.78, 0.4); add(tick(3000), 20.0, 0.4)
music(20.0, 26.0, ["C", "G", "Am", "F"], [1, 2, 3, 2], 0.9)
for k in range(7): add(bell(), 20.4 + k * 0.8, 0.12, pan=-0.5 + 0.15 * k)
add(roll(5.5), 20.3, 0.05); add(crowd(6.0), 20.0, 0.07)
# ---- +1 year
add(whoosh(0.45), 25.78, 0.4); add(tick(3000), 26.0, 0.4)
music(26.0, 32.0, ["Am", "F", "C", "G"], [2, 3, 4, 3], 0.8)
for k in range(9): add(thump(), 26.5 + k * 0.6 + rng.uniform(0, 0.2), 0.3, pan=rng.uniform(-0.3, 0.3))
add(cheer(1.6), 29.4, 0.08); add(cheer(1.2), 31.0, 0.06)
# ---- +10 years
add(whoosh(0.45), 31.78, 0.4); add(tick(3000), 32.0, 0.4)
music(32.0, 40.0, ["F", "C", "G", "Am"], [1, 2, 3, 4, 3, 2], 1.0)
add(pad(8.0, [174.6, 261.6, 349.2], 0.035), 32.0)
add(tram_bell(), 32.6, 0.35); add(tram_bell(), 33.0, 0.3); add(tram_bell(), 37.5, 0.3)
add(crowd(8.0), 32.0, 0.05)
# ---- +100 years
add(whoosh(0.45), 39.78, 0.4); add(tick(3000), 40.0, 0.4)
add(wind(7.2), 40.0, 0.09); add(pad(7.2, [261.6, 329.6, 392.0], 0.05), 40.0)
music(40.0, 47.0, ["C", "Am", "F", "G"], [3, 4], 0.6, drums=False)
for k in range(26): add(chirp(), 40.3 + k * 0.26 + rng.uniform(0, 0.12), 0.6, pan=rng.uniform(-0.8, 0.8))
# ---- end card
add(whoosh(0.6), 46.8, 0.3)
add(piano(NOTE["C4"], 3.5, 0.8), 47.1, 0.45); add(piano(NOTE["E4"], 3.0, 0.6), 47.6, 0.35)
add(piano(NOTE["G4"], 3.0, 0.6), 48.1, 0.3); add(piano(NOTE["C2"], 4.0, 0.8), 47.1, 0.35)
add(pad(3.0, [261.6, 329.6, 392.0], 0.05), 47.0)

mix = np.stack([L, R], 1); peak = np.max(np.abs(mix)); mix = mix / max(peak, 1e-6) * 0.89
fo = int(1.0 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
rms = [float(np.sqrt(np.mean(mix[i * SR:(i + 1) * SR] ** 2))) for i in range(int(DUR))]
print("rms/s:", " ".join("%.3f" % r for r in rms))
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx_city.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok")
