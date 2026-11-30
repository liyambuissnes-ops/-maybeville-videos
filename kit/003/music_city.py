# Video 003 score: neon analog-synth score (no piano, no kicks). F# minor -> A major, 92 bpm, 50 s.
# Instruments: detuned-saw pad, pulsing filtered saw bass, warm triangle/square lead with vibrato + glide,
# soft sine plucks, glass-bell shimmer. New SFX set: tape whoosh, glass shimmer, sub drop, digital clicks,
# taxi horns, two-tone bike bells, FM tram bell, birds. Writes music_city_raw.wav (normalise with ffmpeg loudnorm).
import numpy as np, wave, os
from scipy.signal import lfilter, butter
SR = 44100; DUR = 50.0; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(2033)
BPM = 92.0; BEAT = 60 / BPM
def tt(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.01, r=0.2):
    e = np.ones(n); na = max(1, min(n // 2, int(a * SR))); nr = max(1, min(n // 2, int(r * SR)))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr)
    return e
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * np.sqrt(0.5 - pan / 2); R[i:j] += s * np.sqrt(0.5 + pan / 2)
def lp(x, fc, order=2):
    b, a = butter(order, min(0.99, fc / (SR / 2)), "low"); return lfilter(b, a, x)
def hp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "high"); return lfilter(b, a, x)
def saw(f, t): return 2 * ((f * t) % 1.0) - 1
def tri(f, t): return 2 * np.abs(2 * ((f * t) % 1.0) - 1) - 1
def hz(n): return 440.0 * 2 ** ((n - 69) / 12)        # midi -> Hz
# chords (midi roots + tones)
CH = {"F#m": [42, 54, 57, 61, 66], "D": [38, 50, 54, 57, 62], "A": [45, 52, 57, 61, 64], "E": [40, 52, 56, 59, 64],
      "Bm": [47, 54, 59, 62, 66], "C#m": [49, 56, 61, 64, 68]}
def pad(chord, d, bright=900, g=0.06):
    t = tt(d); out = np.zeros(len(t))
    for n in CH[chord][1:]:
        for det in (-0.12, 0.0, 0.13):
            out += saw(hz(n + det), t + rng.uniform(0, 1))
    out = lp(out, bright) * g / 3
    return out * env(len(t), 0.8, 1.2)
def bass_pulse(chord, d, step=0.5, cutoff=420, g=0.22):
    t = tt(d); n = hz(CH[chord][0]); out = saw(n, t) + 0.5 * saw(n * 2, t)
    out = lp(out, cutoff)
    gate = ((t / (BEAT * step)) % 1.0); out *= np.exp(-gate * 3.2)
    return out * g * env(len(t), 0.01, 0.1)
def lead(notes, start, g=0.16, pan=0.1):
    """notes: list of (beat_offset, midi, beats). warm triangle+square blend, vibrato, short glide."""
    prev = None
    for (b0, n, nb) in notes:
        d = nb * BEAT + 0.15; t = tt(d)
        f0 = hz(prev) if prev else hz(n); f1 = hz(n)
        f = f1 + (f0 - f1) * np.exp(-t / 0.05)
        f = f * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.3, 0, 1))
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = 0.7 * (2 / np.pi) * np.arcsin(np.sin(ph)) + 0.3 * np.sign(np.sin(ph)) * 0.6
        s = lp(s, 2400) * env(len(t), 0.03, 0.18)
        add(s, start + b0 * BEAT, g, pan); prev = n
def pluck(n, g=0.1, pan=0.0, at=0.0):
    d = 0.9; t = tt(d); s = np.sin(2 * np.pi * hz(n) * t) * np.exp(-t / 0.22) + 0.3 * np.sin(4 * np.pi * hz(n) * t) * np.exp(-t / 0.08)
    add(s, at, g, pan)
# ---- new signature SFX
def tape_whoosh(d=0.6):
    n = int(SR * d); x = rng.standard_normal(n); out = np.zeros(n)
    k = np.linspace(0, 1, n); seg = 1024
    for i in range(0, n, seg):
        fc = 300 + 5000 * np.sin(np.pi * k[i]) ** 2
        out[i:i + seg] = lp(x[i:i + seg], fc, 1)
    return out * np.sin(np.pi * k) ** 2 * 0.9
def glass(f=1318.5, d=1.6):
    t = tt(d); out = np.zeros(len(t))
    for r, a, dec in ((1.0, 0.5, 0.6), (2.76, 0.25, 0.35), (5.4, 0.12, 0.2), (8.93, 0.06, 0.12)):
        out += a * np.sin(2 * np.pi * f * r * t + 2.0 * np.sin(2 * np.pi * f * 1.41 * t) * np.exp(-t / 0.1)) * np.exp(-t / dec)
    return out * 0.5
def sub_drop(d=2.2):
    t = tt(d); f = 62 * np.exp(-t / 1.2) + 28
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.9)
    return np.tanh(2.2 * s) * 0.9
def click(): t = tt(0.012); return np.sign(np.sin(2 * np.pi * 3100 * t)) * np.exp(-t / 0.003) * 0.4
def horn(f=410, d=0.35):
    t = tt(d); s = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sign(np.sin(2 * np.pi * f * 1.26 * t)) * 0.4
    return lp(s, 1800) * env(len(t), 0.01, 0.06)
def city(d):
    n = int(SR * d); x = lp(rng.standard_normal(n), 500) * 2.0
    hum = np.sin(2 * np.pi * 58 * tt(d)) * 0.2
    return (x + hum) * env(n, 0.3, 0.02)
def crowd(d):
    n = int(SR * d); x = hp(lp(rng.standard_normal(n), 1500), 250) * 0.9
    return x * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * tt(d))) * env(n, 0.4, 0.6)
def bike_bell(): t = tt(0.5); return (np.sin(2 * np.pi * 2480 * t) + 0.6 * np.sin(2 * np.pi * 3720 * t)) * np.exp(-t / 0.09) * 0.4
def tram_bell(): return glass(880, 1.0) * 0.9
def chirp():
    d = 0.14; t = tt(d); f = 3400 + 1600 * np.sin(t * 70)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.01, 0.05) * 0.25
def wind(d):
    n = int(SR * d); x = lp(rng.standard_normal(n), 300) * 2.0
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * tt(d))) * env(n, 1.0, 1.0)
def kickball(): t = tt(0.14); return np.sin(2 * np.pi * np.cumsum(140 * np.exp(-t / 0.03) + 60) / SR) * np.exp(-t / 0.04) * 0.8

PROG = ["F#m", "D", "A", "E"]
BAR = 4 * BEAT
def bars(t0, t1, fn):
    t = t0; k = 0
    while t < t1 - 0.05:
        fn(PROG[k % 4], t, min(BAR, t1 - t)); t += BAR; k += 1

# ---- 0-2 hook: the green future (A major, airy)
add(pad("A", 2.3, 1400, 0.07), 0.0); add(glass(1760, 2.0), 0.3, 0.35); add(wind(2.3), 0.0, 0.07)
for k in range(6): add(chirp(), 0.15 + k * 0.29, 0.5, rng.uniform(-0.7, 0.7))
lead([(0, 76, 1), (1, 73, 1)], 0.35, 0.12)
add(tape_whoosh(0.6), 1.7, 0.45)
# ---- 2-11 rush hour: pulsing bass, tense pad, city noise, honks, crossing clicks
bars(2.0, 11.0, lambda c, t, d: (add(pad(c, d + 0.4, 700, 0.06), t), add(bass_pulse(c, d, 0.5, 520, 0.22), t)))
for k in range(int(9.0 / (BEAT / 2))):     # soft shaker ticks (noise, not drums)
    add(hp(rng.standard_normal(int(SR * 0.03)), 6000) * env(int(SR * 0.03), 0.002, 0.02), 2.0 + k * BEAT / 2, 0.05, 0.3)
add(city(9.0), 2.0, 0.22); add(crowd(9.0), 2.0, 0.08)
for th, f_, pan in ((2.6, 410, -0.4), (3.4, 380, 0.5), (4.9, 450, -0.2), (6.9, 400, 0.3), (7.3, 430, -0.5), (8.6, 370, 0.6), (9.4, 420, 0.0), (10.2, 395, -0.3)):
    add(horn(f_, 0.25 + 0.2 * rng.random()), th, 0.2, pan)
for k in range(12): add(click(), 7.0 + k * 0.33, 0.35, -0.2)
lead([(0, 69, 2), (2, 68, 1), (3, 66, 3), (6, 64, 2), (8, 66, 4)], 5.2, 0.10)
# ---- 11.0 the vanish: everything stops; sub drop + glass + reverse-ish swell
add(tape_whoosh(0.4), 10.7, 0.5); add(sub_drop(2.4), 11.0, 0.32); add(glass(1318.5) + glass(1975.5) * 0.6, 11.0, 0.3)
for k in range(14): add(click(), 11.0 + k * 0.04, 0.4)
add(pad("F#m", 3.2, 350, 0.05), 11.2)
add(glass(2637, 2.5) * 0.4, 12.2, 0.25)
add(crowd(2.8), 11.5, 0.035)
# ---- 14-20 +1 hour: pad returns, lead melody (sparse, searching)
for c in (14.0, 20.0, 26.0, 32.0, 40.0):
    add(tape_whoosh(0.5), c - 0.25, 0.4); add(glass(1568, 1.0), c, 0.2)
bars(14.0, 20.0, lambda c, t, d: add(pad(c, d + 0.4, 800, 0.055), t))
add(crowd(6.0), 14.0, 0.10)
lead([(0, 66, 2), (2, 69, 2), (4, 73, 3), (7, 71, 1), (8, 69, 4), (12, 68, 2), (14, 66, 3)], 14.3, 0.13)
# ---- 20-26 +1 week: gentle quarter-note bass, plucks, bells
bars(20.0, 26.0, lambda c, t, d: (add(pad(c, d + 0.4, 1000, 0.05), t), add(bass_pulse(c, d, 1.0, 380, 0.16), t)))
for k in range(int(6.0 / (BEAT / 2))):
    c = PROG[int(k * BEAT / 2 / BAR) % 4]; n = CH[c][1 + (k % 4)] + 12
    pluck(n, 0.07, -0.4 + 0.8 * (k % 2), 20.0 + k * BEAT / 2)
lead([(0, 73, 2), (2, 74, 1), (3, 73, 1), (4, 71, 2), (6, 69, 2), (8, 68, 3), (11, 69, 1), (12, 71, 4)], 20.2, 0.13)
for k in range(7): add(bike_bell(), 20.5 + k * 0.8, 0.13, -0.5 + 0.15 * k)
add(crowd(6.0), 20.0, 0.06)
# ---- 26-32 +1 year: sparser, minor colour, ball kicks, cheers
bars(26.0, 32.0, lambda c, t, d: add(pad({"F#m": "F#m", "D": "Bm", "A": "D", "E": "C#m"}[c], d + 0.4, 700, 0.055), t))
lead([(0, 66, 3), (3, 64, 1), (4, 62, 2), (6, 61, 2), (8, 62, 3), (11, 64, 1), (12, 66, 4)], 26.3, 0.12)
for k in range(9): add(kickball(), 26.5 + k * 0.6 + rng.uniform(0, 0.2), 0.3, rng.uniform(-0.3, 0.3))
add(hp(lp(rng.standard_normal(int(SR * 1.5)), 1200), 300) * np.sin(np.pi * np.linspace(0, 1, int(SR * 1.5))) * 1.2, 29.4, 0.08)
# ---- 32-40 +10 years: full, hopeful (lift toward A major)
PROG = ["D", "A", "E", "F#m"]
bars(32.0, 40.0, lambda c, t, d: (add(pad(c, d + 0.4, 1300, 0.06), t), add(bass_pulse(c, d, 0.5, 600, 0.17), t)))
for k in range(int(8.0 / (BEAT / 2))):
    c = PROG[int(k * BEAT / 2 / BAR) % 4]; pluck(CH[c][1 + (k % 4)] + 12, 0.08, -0.5 + (k % 3) * 0.5, 32.0 + k * BEAT / 2)
lead([(0, 74, 2), (2, 73, 2), (4, 71, 2), (6, 73, 2), (8, 76, 3), (11, 74, 1), (12, 73, 4), (16, 69, 2), (18, 71, 2), (20, 73, 4)], 32.2, 0.15)
add(tram_bell(), 32.6, 0.3); add(tram_bell(), 33.0, 0.25); add(tram_bell(), 37.5, 0.25)
add(crowd(8.0), 32.0, 0.05)
# ---- 40-47 +100 years: resolve to A major, wind, birds, no bass
PROG = ["A", "E", "F#m", "D"]
bars(40.0, 47.0, lambda c, t, d: add(pad(c, d + 0.5, 1500, 0.055), t))
lead([(0, 76, 3), (3, 74, 1), (4, 73, 4), (8, 71, 2), (10, 73, 3)], 40.4, 0.12)
add(wind(7.2), 40.0, 0.08)
for k in range(26): add(chirp(), 40.3 + k * 0.26 + rng.uniform(0, 0.12), 0.55, rng.uniform(-0.8, 0.8))
# ---- 47-50 end card: A major swell + last lead note
add(tape_whoosh(0.6), 46.8, 0.3)
add(pad("A", 3.2, 1600, 0.08), 47.0); add(glass(880, 3.0), 47.1, 0.35)
lead([(0, 69, 3)], 47.4, 0.13)

mix = np.stack([L, R], 1); mix = mix / max(np.max(np.abs(mix)), 1e-6) * 0.89
fo = int(1.0 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
rms = [float(np.sqrt(np.mean(mix[i * SR:(i + 1) * SR] ** 2))) for i in range(int(DUR))]
print("rms/s:", " ".join("%.3f" % r for r in rms))
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "music_city_raw.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok")
