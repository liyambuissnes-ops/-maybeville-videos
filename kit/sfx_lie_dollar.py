import numpy as np, wave, random
SR = 44100
DUR = 33.5
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(3)

def tt(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))
def lowpass(x, k):
    # simple one-pole
    y = np.zeros_like(x); a = k; acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y
def lp_fast(x, width):
    k = np.ones(width) / width
    return np.convolve(x, k, mode="same")

def tone(f, d, shape="sine", decay=None):
    t = tt(d)
    if callable(f): ph = 2 * np.pi * np.cumsum(f(t)) / SR
    else: ph = 2 * np.pi * f * t
    s = np.sin(ph) if shape == "sine" else np.sign(np.sin(ph)) * 0.5
    if decay: s *= np.exp(-t / decay)
    return s

def whoosh(d=0.45):
    n = int(SR * d); x = rng.standard_normal(n)
    out = np.zeros(n); seg = 512
    for s0 in range(0, n, seg):
        k = s0 / n; w = int(3 + 40 * (1 - np.sin(np.pi * k)))
        out[s0:s0 + seg] = lp_fast(x[s0:s0 + seg + 64], w)[:len(out[s0:s0 + seg])]
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 0.9

def coin_loss():
    a = tone(lambda t: 2300 - 1400 * t / 0.35, 0.35, decay=0.12) * 0.5
    b = tone(lambda t: 1500 - 900 * t / 0.3, 0.3, decay=0.1) * 0.35
    thud = tone(lambda t: 120 - 60 * t / 0.25, 0.25, decay=0.08) * 0.9
    s = np.zeros(int(SR * 0.6)); s[:len(a)] += a; s[int(0.07 * SR):int(0.07 * SR) + len(b)] += b; s[:len(thud)] += thud
    return s

def clink(f=3200):
    return (tone(f, 0.15, decay=0.03) * 0.5 + tone(f * 1.51, 0.15, decay=0.02) * 0.3)

def ring():
    out = np.zeros(int(SR * 0.9))
    for k in range(4):
        s = (tone(880, 0.09) + tone(1320, 0.09)) * 0.25 * env(int(SR * 0.09), 0.003, 0.02)
        i = int(k * 0.11 * SR); out[i:i + len(s)] += s
    return out

def ding(f1=1318, f2=1760):
    a = tone(f1, 0.5, decay=0.15) * 0.35 + tone(f1 * 2, 0.5, decay=0.08) * 0.1
    b = tone(f2, 0.6, decay=0.18) * 0.35 + tone(f2 * 2, 0.6, decay=0.08) * 0.1
    out = np.zeros(int(SR * 0.8)); out[:len(a)] += a; out[int(0.12 * SR):int(0.12 * SR) + len(b)] += b
    return out

def scratch():
    d = 0.5; t = tt(d)
    f = 900 * np.exp(-t * 7) + 80
    s = tone(lambda tt_: 900 * np.exp(-tt_ * 7) + 80, d, "square") * 0.35
    n = rng.standard_normal(len(t)) * 0.25 * np.exp(-t * 6)
    return (s + n) * env(len(t), 0.002, 0.08)

def boom(d=2.5):
    t = tt(d)
    s = tone(lambda tt_: 70 - 35 * tt_ / d, d) * np.exp(-t / 0.7) * 1.0
    n = lp_fast(rng.standard_normal(len(t)), 60) * np.exp(-t / 0.25) * 2.0
    return s + n

def bloop():
    return tone(lambda t: 500 - 300 * t / 0.18, 0.18, decay=0.07) * 0.5

def pad(d):
    t = tt(d); out = np.zeros(len(t))
    for f in (110, 130.8, 164.8, 220):   # A minor
        out += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.1 * t + f))
    return out * 0.06 * env(len(t), 1.5, 2.0)

def street(d):
    n = int(SR * d); x = lp_fast(rng.standard_normal(n), 25) * 0.6
    return x * env(n, 0.5, 0.5)

def tap():
    return lp_fast(rng.standard_normal(int(SR * 0.03)), 4) * env(int(SR * 0.03), 0.001, 0.02) * 0.25


def piano(f, d=1.6, vel=1.0):
    t = tt(d)
    s = sum(a * np.sin(2 * np.pi * f * h * t) for h, a in ((1, .6), (2, .25), (3, .12), (4, .05)))
    return s * np.exp(-t / 0.7) * env(len(t), 0.004, 0.3) * vel
def kick():
    t = tt(0.35)
    return np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t / 0.12)
NOTE = {"C3":130.8,"D3":146.8,"E3":164.8,"F3":174.6,"G3":196.0,"A3":220.0,"B3":246.9,
        "C4":261.6,"D4":293.7,"E4":329.6,"F4":349.2,"G4":392.0,"A4":440.0,"B4":493.9,"C5":523.3,"E5":659.3,
        "A2":110.0,"F2":87.3,"C2":65.4,"G2":98.0}
CH = {"C":["C2","C4","E4","G4","C5"],"G":["G2","G3","B3","D4","G4"],"Am":["A2","A3","C4","E4","A4"],"F":["F2","F3","A3","C4","F4"]}
BEAT = 60 / 90
def music_day(t0, t1):
    prog = ["C", "G", "Am", "F"]; t = t0; k = 0
    while t < t1:
        c = CH[prog[k % 4]]
        add(piano(NOTE[c[0]], 2.0, 0.9), t, 0.5)
        for j, n in enumerate([1, 2, 3, 4, 3, 2]):
            if t + j * BEAT / 3 < t1: add(piano(NOTE[c[n]], 1.0, 0.6), t + j * BEAT / 3, 0.22)
        for b in range(2):
            if t + b * BEAT < t1: add(kick(), t + b * BEAT, 0.35)
        t += 2 * BEAT; k += 1
def music_night(t0, t1):
    prog = ["Am", "F", "C", "G"]; t = t0; k = 0
    while t < t1:
        c = CH[prog[k % 4]]
        add(piano(NOTE[c[0]], 3.0, 0.8), t, 0.7)
        for j, n in enumerate([2, 3, 4]):
            if t + j * BEAT < t1: add(piano(NOTE[c[n]], 2.0, 0.5), t + j * BEAT, 0.35)
        t += 4 * BEAT; k += 1
def chime(f=2093):
    return (tone(f, 1.2, decay=0.35) * 0.3 + tone(f * 1.5, 1.2, decay=0.25) * 0.15 + tone(f * 2, 1.2, decay=0.15) * 0.08)
def tick():
    return tone(4200, 0.04, decay=0.008) * 0.6

# ---------------- timeline ----------------
music_day(0.0, 16.45)
music_night(19.0, 30.0)
add(street(19.0), 0.0, 0.06)
add(whoosh(0.6), 0.0, 0.35)
add(ring(), 2.3, 0.45, 0.2)
add(ring(), 2.8, 0.35, 0.2)
for L_t in (3.9, 7.8, 11.6):
    add(tick(), L_t, 0.7); add(chime(1760), L_t, 0.55); add(tone(lambda t: 300 - 150 * t / 0.3, 0.3, decay=0.1) * 0.5, L_t, 0.5)
for cut in (5.0, 9.5, 14.0, 19.0, 24.5):
    add(whoosh(0.4), cut - 0.2, 0.35)
random.seed(5)
for k in range(40):
    add(tick(), 14.4 + k * 0.1, 0.35, random.uniform(-0.6, 0.6))
for k in range(18):
    add(tap(), 14.2 + k * 0.12, 0.5)
add(boom(1.6), 16.5, 0.55)
add(tone(55, 2.5) * env(int(SR * 2.5), 0.3, 1.0) * 0.25, 16.6, 1.0)
add(pad(14.5), 19.0, 1.2)
add(ding(), 21.7, 0.5); add(ding(1174, 1568), 22.45, 0.45)
for k in range(8): add(tap(), 23.2 + k * 0.15, 0.35)
add(chime(1046) + chime(1318) * 0.7, 28.7, 0.5)
add(boom(3.0), 30.0, 0.8)
add(whoosh(0.7), 29.7, 0.35)

mix = np.stack([L, R], 1)
peak = np.max(np.abs(mix)); mix = mix / max(peak, 1e-6) * 0.89
pcm = (mix * 32767).astype(np.int16)
with wave.open("/home/claude/blend/sfx.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", peak)
