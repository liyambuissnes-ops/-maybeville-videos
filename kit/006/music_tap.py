# Video 006 score: solo cello + music box (+ soft string pad), 70 bpm, D minor -> D major at the twist.
# Fresh synthesis (seed 6006). SFX: felt "tap" thump + celesta ping, rain hiss, clock tick, crickets,
# old phone trill, soft air whoosh, low hook boom.
# Usage: python3 music_tap.py test12 OUT.wav    (12 s cue for the voice/captions test)
#        python3 music_tap.py full OUT.wav      (37 s score; arranged after "go")
import sys, numpy as np
SR = 44100
rng = np.random.default_rng(6006)
BEAT = 60 / 70

def t_(d): return np.arange(int(d * SR)) / SR
def midi(n): return 440.0 * 2 ** ((n - 69) / 12)
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
def n(s):  # "D3" -> midi
    name, octv = s[:-1], int(s[-1]); return 12 * (octv + 1) + NOTE[name]

def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def lp_fast(x, fc):  # one-pole via cumulative trick in blocks (vectorised approx)
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * fc / SR); return lfilter([1 - a], [1, -a], x)
def bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x)

def cello(f0, dur, vel=1.0, swell=0.5):
    t = t_(dur + 0.6)
    vib = 1 + 0.0045 * np.sin(2 * np.pi * 5.3 * t + rng.uniform(0, 6)) * np.clip((t - 0.35) / 0.5, 0, 1)
    ph = 2 * np.pi * np.cumsum(f0 * vib) / SR
    sig = np.zeros_like(t)
    for h in range(1, 26):
        fh = f0 * h
        if fh > 9000: break
        body = 0.35 + np.exp(-((fh - 240) / 120) ** 2) + 0.8 * np.exp(-((fh - 560) / 220) ** 2) + 0.4 * np.exp(-((fh - 1300) / 400) ** 2)
        sig += body / h ** 1.05 * np.sin(h * ph + rng.uniform(0, 6))
    bow = bp(rng.standard_normal(len(t)), 900, 4500) * 0.05
    sig = sig + bow
    att = np.clip(t / 0.22, 0, 1) ** 1.5
    sw = 1 + swell * np.sin(np.pi * np.clip(t / max(dur, 0.1), 0, 1)) * 0.5
    rel = np.clip((dur + 0.55 - t) / 0.55, 0, 1)
    return sig * att * sw * rel * vel * 0.18

def musicbox(f0, vel=1.0, dur=2.4):
    t = t_(dur)
    s = (np.sin(2 * np.pi * f0 * t) * np.exp(-t * 1.6) + 0.35 * np.sin(2 * np.pi * f0 * 2.0 * t) * np.exp(-t * 3.0)
         + 0.18 * np.sin(2 * np.pi * f0 * 5.43 * t) * np.exp(-t * 9) + 0.06 * np.sin(2 * np.pi * f0 * 8.9 * t) * np.exp(-t * 18))
    click = rng.standard_normal(len(t)) * np.exp(-t * 900) * 0.15
    return (s + click) * vel * 0.16

def pad(freqs, dur, vel=1.0):
    t = t_(dur + 1.5); s = np.zeros_like(t)
    for f in freqs:
        for d in (-0.12, 0.0, 0.11):
            ph = 2 * np.pi * f * (1 + d / 100) * t + rng.uniform(0, 6)
            s += sum(np.sin(k * ph) / k for k in range(1, 7)) / 3
    s = lp_fast(s, 1400)
    env = np.clip(t / 1.4, 0, 1) * np.clip((dur + 1.4 - t) / 1.4, 0, 1)
    return s * env * vel * 0.03

def boom(dur=2.5, vel=1.0):
    t = t_(dur); f = 38 + 50 * np.exp(-t * 5)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    s += lp_fast(rng.standard_normal(len(t)), 300) * np.exp(-t * 7) * 0.6
    return s * vel * 0.55

def tap_sfx(vel=1.0):
    """felt thump (finger on fabric) + warm celesta ping a fifth apart"""
    t = t_(1.8)
    thump = lp_fast(rng.standard_normal(len(t)), 220) * np.exp(-t * 40) * 1.6
    thump += np.sin(2 * np.pi * 95 * t) * np.exp(-t * 25) * 0.5
    ping = 0
    for f, a in ((midi(n("A5")), 1.0), (midi(n("D6")), 0.55), (midi(n("A5")) * 4.0, 0.12)):
        ping = ping + a * np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
    ping = ping * np.clip((t - 0.02) / 0.005, 0, 1)
    return (thump * 0.5 + ping * 0.16) * vel

def whoosh(dur=0.6, vel=1.0):
    t = t_(dur); x = rng.standard_normal(len(t))
    env = np.sin(np.pi * t / dur) ** 2
    return bp(x, 400, 2600) * env * 0.12 * vel

def phone_trill(dur=1.6):
    t = t_(dur); s = np.sign(np.sin(2 * np.pi * 20 * t)) * 0.5 + 0.5
    tone = np.sin(2 * np.pi * 1180 * t) + 0.6 * np.sin(2 * np.pi * 1420 * t)
    g = ((t % 0.8) < 0.45).astype(float)
    return bp(tone * s * g, 600, 3000) * 0.08

def rain(dur):
    x = rng.standard_normal(int(dur * SR)); return bp(x, 900, 7000) * 0.05

def crickets(dur):
    t = t_(dur); g = ((t * 2.6) % 1 < 0.25).astype(float)
    return np.sin(2 * np.pi * 4400 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 60 * t)) * g * 0.01

def reverb(x, sec=2.4, wet=0.32):
    from scipy.signal import fftconvolve
    tt = t_(sec); ir = rng.standard_normal(len(tt)) * np.exp(-tt * 6.9 / sec)
    ir = lp_fast(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2))
    return (1 - wet) * x + wet * fftconvolve(x, ir)[:len(x)] * 0.6

class Mix:
    def __init__(s, dur): s.L = np.zeros(int(dur * SR) + SR * 4); s.R = np.zeros_like(s.L); s.dur = dur
    def add(s, x, at, pan=0.0, gain=1.0):
        i = int(at * SR); x = x[:len(s.L) - i] * gain
        s.L[i:i + len(x)] += x * np.sqrt(0.5 * (1 - pan)); s.R[i:i + len(x)] += x * np.sqrt(0.5 * (1 + pan))
    def out(s):
        st = np.stack([s.L, s.R], 1)[:int(s.dur * SR)]
        return st

DMIN = [["D3", "A3", "F4"], ["Bb2", "F3", "D4"], ["F3", "C4", "A4"], ["C3", "G3", "E4"]]
DMAJ = [["D3", "A3", "F#4"], ["A2", "E3", "C#4"], ["B2", "F#3", "D4"], ["G2", "D3", "B3"]]

def test12():
    """0-3.4 hook (gold tap) | 3.4-7.6 Walt alone (D minor) | 7.6-12 twist: Sam feels it (D major)"""
    T2 = 7.6
    music = Mix(12.0); fx = Mix(12.0)
    fx.add(boom(2.5, 0.9), 0.0); fx.add(tap_sfx(1.0), 0.05, 0.3)
    music.add(musicbox(midi(n("A5")), 0.9), 0.05, 0.2); music.add(musicbox(midi(n("F#5")), 0.7), 0.05 + BEAT / 2, -0.2)
    music.add(pad([midi(n(x)) for x in DMAJ[0]], 3.0, 0.8), 0.0)
    music.add(cello(midi(n("A3")), 2.9, 0.8, 0.8), 0.05, 0.05)
    music.add(cello(midi(n("D3")), 2.9, 0.6), 0.05, -0.1)
    for k, nn in enumerate(("D6", "A5", "F#5")): music.add(musicbox(midi(n(nn)), 0.5), 1.3 + k * BEAT * 0.75, 0.2 * (-1) ** k)
    # Walt alone: low cello, D minor, sparse music box
    music.add(cello(midi(n("D3")), 3.8, 0.9), 3.4, -0.1)
    music.add(cello(midi(n("A3")), 1.6, 0.7), 3.4 + BEAT * 2.2, 0.1)
    music.add(pad([midi(n(x)) for x in DMIN[0]], 3.4, 0.7), 3.4)
    for k, nn in enumerate(("D5", "F5", "A5", "E5")): music.add(musicbox(midi(n(nn)), 0.55), 3.6 + k * BEAT, 0.3 - 0.2 * k)
    fx.add(whoosh(0.6), 3.1); fx.add(whoosh(0.6), T2 - 0.25)
    # twist: lifts to D major; cello melody F#4-A4-B4-A4
    for k, (nn, d) in enumerate((("F#3", 1.0), ("A3", 1.0), ("B3", 1.3), ("A3", 2.0))):
        music.add(cello(midi(n(nn)) * 2, d * BEAT * 1.1, 0.85, 0.7), T2 + sum([1.0, 1.0, 1.3, 2.0][:k]) * BEAT, 0.0)
    music.add(cello(midi(n("D2")) * 2, 4.4, 0.6), T2, -0.2)
    music.add(pad([midi(n(x)) for x in DMAJ[0]], 2.2, 1.0), T2); music.add(pad([midi(n(x)) for x in DMAJ[3]], 2.2, 1.0), T2 + 2.2)
    for k, nn in enumerate(("A5", "D6", "F#5", "A5", "B5", "A5")): music.add(musicbox(midi(n(nn)), 0.6), T2 + 0.2 + k * BEAT * 0.75, 0.25 * (-1) ** k)
    fx.add(tap_sfx(0.9), T2 + 0.9, -0.3)
    fx.add(crickets(4.4), T2, 0.4, 0.8)
    m = music.out(); m[:, 0] = reverb(m[:, 0]); m[:, 1] = reverb(m[:, 1])
    return m, fx.out()

if __name__ == "__main__":
    import soundfile as sf
    mode, out = sys.argv[1], sys.argv[2]
    m, fx = test12() if mode == "test12" else (None, None)
    sf.write(out.replace(".wav", "_music.wav"), m / (np.abs(m).max() + 1e-9) * 0.7, SR)
    sf.write(out.replace(".wav", "_fx.wav"), fx / (np.abs(fx).max() + 1e-9) * 0.5, SR)
    mix = m / (np.abs(m).max() + 1e-9) * 0.7 + fx / (np.abs(fx).max() + 1e-9) * 0.35
    sf.write(out, mix / (np.abs(mix).max() + 1e-9) * 0.9, SR)
    print("wrote", out)
