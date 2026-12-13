"""sound for 013 (22 s, 528 frames @24). No voiceover. Music: a hushed music-box lullaby in 3/4, 76 bpm, D major,
with a soft warm pad. It drops to one beat of silence just before the twist (video f385, the boy peeking). Then the
same tune comes back an octave lower with a cello under it. Close, intimate sound effects land on the cue frames
from 013_s*/cues.txt (smooch, lamp click, knife cuts, zip, pen, steps, creaks).
run: blender -b --factory-startup -P kit/stories/013/sound.py -- OUT.wav"""
import sys, wave
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1]
SR = 44100; FPS = 24.0; DUR = 528 / FPS; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(1313)
BEAT = 60.0 / 76; BAR = 3 * BEAT


def tt(d): return np.arange(int(SR * d)) / SR
def fr(f): return (f - 1) / FPS                     # video frame -> seconds (f1 = 0.00 s)


def lp(x, w):
    w = max(1, int(w)); c = np.cumsum(np.concatenate([np.zeros(w), x]))
    return np.roll((c[w:] - c[:-w]) / w, -w // 2)


def bp(x, lo, hi): return lp(x, SR / hi) - lp(x, SR / lo)


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan)); R[i:i + len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan))


NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def hz(n): return 440.0 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)


# ---------------------------------------------------------------- instruments
def musicbox(f, d=1.8):                              # tine: bright inharmonic partials, fast decay
    t = tt(d); s = np.zeros_like(t)
    for k, a, dec in ((1, 1.0, 0.9), (2.76, 0.35, 0.25), (5.4, 0.18, 0.08), (8.9, 0.08, 0.04)):
        s += a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / dec)
    return s * np.minimum(1, t / 0.0015)


def pad(fs, d):                                     # soft warm pad, slow swell
    t = tt(d); s = np.zeros_like(t)
    for f in fs:
        for dt in (-0.12, 0.12):
            ff = f * 2 ** (dt / 12)
            s += np.sin(2 * np.pi * ff * t) + 0.25 * np.sin(4 * np.pi * ff * t)
    s = lp(s, 6)
    return s * np.minimum(1, t / 0.9) * np.minimum(1, (d - t) / 0.9)


def cello(f, d):
    t = tt(d); vibr = 1 + 0.004 * np.sin(2 * np.pi * 5.0 * t) * np.minimum(1, t / 0.6)
    ph = 2 * np.pi * f * np.cumsum(vibr) / SR; s = np.zeros_like(t)
    for k in range(1, 11):
        s += np.sin(k * ph) / k * (0.9 ** k)
    s += bp(rng.standard_normal(len(t)), 800, 3000) * 0.03
    return lp(s * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5), 3)


# ---------------------------------------------------------------- music
T_TWIST = fr(385); T_HUSH = T_TWIST - BEAT
# lullaby tune (one note per beat, 3/4), D major: 4 bars, repeats
TUNE = ['F#5', 'A5', 'F#5', 'E5', 'D5', 'E5', 'F#5', 'D5', 'B4', 'A4', 'D5', 'E5',
        'F#5', 'A5', 'B5', 'A5', 'F#5', 'E5', 'D5', 'E5', 'C#5', 'D5', '', '']
CHORDS = [('D3', 'F#3', 'A3'), ('G2', 'B2', 'D3'), ('B2', 'D3', 'F#3'), ('A2', 'C#3', 'E3'),
          ('D3', 'F#3', 'A3'), ('G2', 'B2', 'D3'), ('A2', 'C#3', 'E3'), ('D3', 'F#3', 'A3')]
t0 = fr(10)                                          # tune starts right after the lamp click
i = 0; tb = t0
while tb < DUR - 0.3:
    after = tb >= T_TWIST
    if not (T_HUSH <= tb < T_TWIST):
        n = TUNE[i % len(TUNE)]
        if n:
            f = hz(n) / (2 if after else 1)          # after the twist: an octave lower, warmer
            add(musicbox(f), tb, 0.10 if not after else 0.085, 0.25)
        if i % 3 == 0:
            ch = CHORDS[(i // 3) % len(CHORDS)]
            add(pad([hz(c) for c in ch], BAR + 0.6), tb, 0.030 if not after else 0.030, -0.1)
    tb += BEAT; i += 1
    if after is False and tb >= T_HUSH and tb < T_TWIST:
        tb = T_TWIST; i = 12                         # restart the tune's second half on the twist
# cello under the twist and the ending
for k, n in enumerate(['D3', 'B2', 'G2', 'A2', 'D3']):
    tc = T_TWIST + k * BAR * 0.75
    if tc < DUR - 0.3:
        add(cello(hz(n), min(BAR * 0.75 + 0.4, DUR - tc)), tc, 0.06, -0.25)

# ---------------------------------------------------------------- room bed: quiet night hum, a few crickets
ht = np.arange(N) / SR
bed = lp(rng.standard_normal(N), SR / 140) * 1.5 + 0.10 * np.sin(2 * np.pi * 59.7 * ht)
L += bed * 0.010; R += bed * 0.010
for k in range(22):
    at = rng.uniform(0, DUR); f = rng.uniform(4300, 4800); pan = rng.uniform(-0.8, 0.8)
    for p in range(3):
        add(np.sin(2 * np.pi * f * tt(0.035)) * np.sin(np.pi * tt(0.035) / 0.035) ** 2, at + p * 0.05, 0.008, pan)


# ---------------------------------------------------------------- SFX
def lamp_click(at, g=0.45):                          # bedside lamp switch: sharp click + small body thunk
    add(bp(rng.standard_normal(int(SR * 0.01)), 2500, 7000) * np.exp(-tt(0.01) / 0.0015), at, g, -0.2)
    add(lp(rng.standard_normal(int(SR * 0.05)), SR / 400) * np.exp(-tt(0.05) / 0.012) * 3, at + 0.002, g * 0.35, -0.2)
    add(bp(rng.standard_normal(int(SR * 0.008)), 1800, 5000) * np.exp(-tt(0.008) / 0.0015), at + 0.045, g * 0.4, -0.2)


def smooch(at, g=0.32):                              # the kiss: lips press (low hum) then the wet pop
    d = 0.16; th = tt(d)
    press = bp(rng.standard_normal(len(th)), 300, 1400) * np.sin(np.pi * th / d) ** 2 * 0.5
    add(press, at - 0.10, g * 0.6, -0.1)
    n = int(SR * 0.045); tp = np.arange(n) / SR
    pop = (np.sin(2 * np.pi * (900 + 2600 * tp / 0.045) * tp) * 0.6 + bp(rng.standard_normal(n), 1200, 6000)) * np.exp(-tp / 0.008)
    add(pop, at, g, -0.1)
    add(bp(rng.standard_normal(int(SR * 0.03)), 2500, 8000) * np.exp(-tt(0.03) / 0.006), at + 0.012, g * 0.4, -0.1)


def rustle(at, d=0.5, g=0.07, pan=0.0, lo=600, hi=5000):
    n = int(SR * d); s = bp(rng.standard_normal(n), lo, hi)
    grain = lp(np.abs(rng.standard_normal(n)), SR / 40); s *= grain / grain.max()
    add(s * np.sin(np.pi * np.arange(n) / n) ** 1.5, at, g, pan)


def knife(at, g=0.22):                               # bread crunch, then the blade on the board
    n = int(SR * 0.09); s = bp(rng.standard_normal(n), 1500, 8000)
    crk = (rng.random(n) > 0.996).astype(float); s += lp(crk, 2) * 5
    add(s * np.exp(-np.arange(n) / SR / 0.03), at - 0.05, g * 0.45, 0.15)
    add(lp(rng.standard_normal(int(SR * 0.06)), SR / 900) * np.exp(-tt(0.06) / 0.01) * 3, at, g, 0.15)
    add(np.sin(2 * np.pi * 2100 * tt(0.05)) * np.exp(-tt(0.05) / 0.01), at, g * 0.15, 0.15)


def thump(at, g=0.12, pan=0.1):                      # something soft set down in the box
    add(lp(rng.standard_normal(int(SR * 0.1)), SR / 250) * np.exp(-tt(0.1) / 0.025) * 3, at, g, pan)


def clack(at, g=0.22, pan=0.1):                      # plastic lid shut
    add(bp(rng.standard_normal(int(SR * 0.03)), 1200, 6000) * np.exp(-tt(0.03) / 0.005), at, g, pan)
    add(np.sin(2 * np.pi * 620 * tt(0.08)) * np.exp(-tt(0.08) / 0.02), at, g * 0.3, pan)


def pat(at, g=0.12, pan=0.1):
    add(lp(rng.standard_normal(int(SR * 0.04)), SR / 1200) * np.exp(-tt(0.04) / 0.008) * 2, at, g, pan)


def crayons(at, g=0.07, pan=0.2):                    # a handful of crayons into the bag
    for k in range(7):
        f = rng.uniform(2500, 4200); th = tt(0.05)
        add(np.sin(2 * np.pi * f * th) * np.exp(-th / 0.01) + bp(rng.standard_normal(len(th)), 2000, 7000) * np.exp(-th / 0.004), at + k * rng.uniform(0.015, 0.04), g, pan)


def zipper(at, d, g=0.16, pan=0.2):                  # the zip: fast teeth clicks, a rising rate, then the stop
    n = int(SR * d); th = np.arange(n) / SR
    rate = 90 + 160 * np.sin(np.pi * th / d)          # teeth per second
    ph = np.cumsum(rate) / SR
    teeth = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
    s = bp(lp(teeth, 2) * 4 + 0.15 * rng.standard_normal(n), 1500, 9000)
    add(s * np.minimum(1, th / 0.02), at, g, pan)
    add(bp(rng.standard_normal(int(SR * 0.012)), 1500, 6000) * np.exp(-tt(0.012) / 0.003), at + d, g * 0.9, pan)


def marker(at, d=0.07, g=0.06, pan=0.15):            # felt-tip squeak per letter
    th = tt(d); f = 1800 + 500 * th / d
    add(bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + rng.standard_normal(len(th)), 1500, 6000) * np.sin(np.pi * th / d), at, g, pan)


def pen(at, d, g=0.05, pan=0.1):                     # pencil scratching: strokes with gaps
    n = int(SR * d); s = bp(rng.standard_normal(n), 2500, 9000)
    th = np.arange(n) / SR
    strokes = (np.sin(2 * np.pi * 3.3 * th + 2 * np.sin(2 * np.pi * 0.7 * th)) > -0.3).astype(float)
    add(s * lp(strokes, SR / 60) * np.minimum(1, th / 0.03) * np.minimum(1, (d - th) / 0.05), at, g, pan)


def paper(at, d=0.4, g=0.05):
    n = int(SR * d); s = bp(rng.standard_normal(n), 1800, 9000)
    s += lp((rng.random(n) > 0.9985).astype(float), 2) * 6
    add(s * np.sin(np.pi * np.arange(n) / n), at, g, -0.1)


def sniff(at, g=0.06):
    th = tt(0.35)
    add(bp(rng.standard_normal(len(th)), 500, 2500) * np.sin(np.pi * th / 0.35) ** 2, at, g, 0.0)


def step(at, g=0.09, pan=0.1):                       # small bare foot on wood
    add(lp(rng.standard_normal(int(SR * 0.1)), SR / 300) * np.exp(-tt(0.1) / 0.02) * 3, at, g, pan)


def creak(at, d=0.6, f0=150, f1=230, g=0.07, pan=0.3):
    th = tt(d); f = f0 + (f1 - f0) * th / d + 12 * np.sin(2 * np.pi * 7 * th)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.85).astype(float)
    add(bp(pulses + 0.2 * rng.standard_normal(len(th)), 200, 3000) * np.sin(np.pi * th / d) ** 0.7, at, g, pan)


def springs(at, g=0.05):                             # bed springs on the landing bounce
    for k, a in enumerate((1.0, 0.5, 0.25)):
        th = tt(0.25); f = rng.uniform(280, 360)
        add((np.sin(2 * np.pi * f * th) + 0.5 * np.sin(2 * np.pi * f * 2.3 * th)) * np.exp(-th / 0.06), at + k * 0.18, g * a, -0.2)


# cue table (video frames from 013_s*/cues.txt)
rustle(fr(2), 0.2, 0.04, -0.2)                       # s1: hand to the lamp
lamp_click(fr(8))                                    # s1: LAMP CLICK OFF
rustle(fr(22), 0.8, 0.08, -0.1, 300, 2600)           # s1: blanket tuck
smooch(fr(66))                                       # s1: KISS on the forehead
for f in (81, 86, 91, 96):                           # s2: knife cuts
    knife(fr(f))
thump(fr(118))                                       # s2: sandwich into the box
for k in range(3):                                   # s2: apple slices
    thump(fr(146) + k * 0.07, 0.06)
clack(fr(156))                                       # s2: lid closes
pat(fr(160))                                         # s2: sticker pat
crayons(fr(184))                                     # s3: crayons into the bag
rustle(fr(186), 0.6, 0.07, 0.2, 400, 3500)           # s3: jacket in
zipper(fr(214), fr(226) - fr(214))                   # s3: ZIP
for f in (257, 259, 261):                            # s3: name tag letters
    marker(fr(f))
pen(fr(278), fr(306) - fr(278))                      # s4: writing the note
paper(fr(321), 0.4, 0.04)                            # s4: the note close-up
paper(fr(355), 0.4, 0.04)                            # s4: note into the lunchbox
sniff(fr(362))                                       # s4: holding back tears
rustle(fr(414), 0.3, 0.03, 0.4)                      # s5: him, small shift at the door
step(fr(467), 0.08, 0.3)                             # s6a: footstep R
step(fr(478), 0.08, 0.2)                             # s6a: footstep L
creak(fr(478), 0.6, 140, 210, 0.07, 0.25)            # s6a: FLOOR CREAK
creak(fr(486), 0.45, 120, 170, 0.06, -0.2)           # s6b: BED CREAK
springs(fr(486))
rustle(fr(488), 0.6, 0.06, -0.2, 300, 2600)          # s6b: quilt
rustle(fr(524), 0.2, 0.04, -0.2)                     # s6b: her hand to the lamp (click lands at f8 after the loop)

mix = np.stack([L, R], 1)
fi = int(SR * 0.005); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fd = int(SR * 0.12); mix[-fd:] *= np.linspace(1, 0, fd)[:, None]
mix *= 10 ** (-17 / 20) / max(np.sqrt(np.mean(mix ** 2)), 1e-9)
if np.max(np.abs(mix)) > 0.89: mix *= 0.89 / np.max(np.abs(mix))
with wave.open(OUT, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix * 32767).astype(np.int16).tobytes())
rms = [20 * np.log10(np.sqrt(np.mean(mix[int(s * SR):int((s + 1) * SR)] ** 2)) + 1e-9) for s in range(int(DUR))]
print('SFX ok', OUT, 'per-second dB:', ' '.join('%.0f' % v for v in rms))
