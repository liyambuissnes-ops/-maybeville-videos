import numpy as np, wave, random
SR = 44100
HOOK = 1.0
DUR = 38.5 + HOOK
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(3)

def tt(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.005, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, min(n, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e
def add(sig, at, gain=1.0, pan=0.0, absolute=False):
    if not absolute: at += HOOK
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

# ---------------- timeline (video 002: days left) ----------------
random.seed(7)
def wind(d):
    n = int(SR * d); x = lp_fast(rng.standard_normal(n), 120) * 3.0
    sw = 0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * np.arange(n) / SR)
    return x * sw * env(n, 1.0, 1.5)
def bleep(f):
    return tone(f, 0.08, "sine", decay=0.03) * 0.5 * env(int(SR * 0.08), 0.002, 0.03)
def sad(t0, t1):
    prog = ["Am", "F", "C", "G"]; t = t0; k = 0
    while t < t1:
        c = CH[prog[k % 4]]
        add(piano(NOTE[c[0]], 4.0, 0.7), t, 0.55)
        for j, n in enumerate([3, 4, 3]):
            if t + 1.4 + j * 1.2 < t1: add(piano(NOTE[c[n]], 3.0, 0.45), t + 1.2 + j * 1.2, 0.32)
        t += 4.8; k += 1

music_day(0.0, 19.8)
add(street(10.0), 0.0, 0.05)
sad(20.0, 36.0)
add(wind(10.0), 20.0, 0.05)
add(pad(18.5), 20.0, 0.9)
# whooshes on every cut
for cut in (5.0, 10.0, 15.0, 20.0, 25.0, 30.0):
    add(whoosh(0.4), cut - 0.2, 0.3)
# floating numbers appearing: soft tick + chime
for tn in (0.4, 0.8, 1.2, 1.6, 5.25):
    add(tick(), tn, 0.5); add(chime(1760 if tn < 5 else 1568), tn, 0.3)
# his number (red 2): lower chime + soft boom
add(tick(), 11.55, 0.6); add(chime(880), 11.55, 0.5); add(boom(1.6), 11.55, 0.22)
# arcade: clock ticks and very quiet bleeps
for k in range(14): add(tick(), 15.2 + k * 0.32, 0.18, random.uniform(-0.5, 0.5))
for k in range(18): add(bleep(random.choice([660, 880, 988, 1175, 1318])), 15.3 + k * 0.26 + random.uniform(0, 0.1), 0.12, random.uniform(-0.7, 0.7))
# his number drops to 1
add(tick(), 20.0, 0.6); add(chime(587), 20.0, 0.45)
# the hug: warm swell
add(pad(5.0), 25.0, 1.0)
# his number fades
add(chime(440) * 0.8, 28.6, 0.35)
# the mirror: low hit + red chime
add(whoosh(0.7), 29.7, 0.3)
add(boom(3.0), 32.85, 0.6); add(chime(587) + chime(740) * 0.7, 32.85, 0.45)
# end card: single falling piano notes
add(piano(NOTE["A3"], 5.0, 0.8), 35.2, 0.5); add(piano(NOTE["E4"], 4.0, 0.6), 36.0, 0.35); add(piano(NOTE["A2"], 5.0, 0.8), 35.2, 0.4)

# flash-forward hook: low hit + red chime, whoosh into the story
add(boom(2.0), 0.0, 0.55, absolute=True); add(chime(587) + chime(740) * 0.7, 0.02, 0.4, absolute=True)
add(whoosh(0.5), HOOK - 0.3, 0.4, absolute=True)
mix = np.stack([L, R], 1)
peak = np.max(np.abs(mix)); mix = mix / max(peak, 1e-6) * 0.89
# fade out last 1.2 s
fo = int(1.2 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
pcm = (mix * 32767).astype(np.int16)
import os
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx_days.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", peak)
