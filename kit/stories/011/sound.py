"""sound for 011 (35 s, 840 frames @24). NEW for the channel: a tiptoe waltz in 3/4, 88 bpm, E minor -> E major at the
note. Plucked (pizzicato) strings sneak on every beat + a soft vibraphone; a solo cello enters in section 5 and carries
6 (cello alone) and 7. One beat of silence right before the note is seen (frame 755), then E major.
SFX on the frames of the action (see the table at the bottom). Room bed: crickets + house hum, light rain in 4-5.
run: blender -b --factory-startup -P kit/stories/011/sound.py -- OUT.wav"""
import sys, wave
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1]
SR = 44100; FPS = 24.0; DUR = 840 / FPS; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(1111)
BEAT = 60.0 / 88; BAR = 3 * BEAT


def tt(d): return np.arange(int(SR * d)) / SR
def fr(f): return (f - 1) / FPS                     # global frame -> seconds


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


# ---------------------------------------------------------------- instruments (all new: additive, no samples)
def pizz(f, d=0.5):
    t = tt(d); s = np.zeros_like(t)
    for k in range(1, 8):
        s += np.sin(2 * np.pi * f * k * t + rng.uniform(0, 1)) / k ** 1.4 * np.exp(-t / (0.22 / k ** 0.6))
    s += bp(rng.standard_normal(len(t)), 150, 1500) * np.exp(-t / 0.008) * 0.25          # the finger on the string
    return s * np.minimum(1, t / 0.002)


def vib(f, d=2.2):
    t = tt(d); trem = 1 + 0.28 * np.sin(2 * np.pi * 5.2 * t)
    s = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.15) + 0.06 * np.sin(2 * np.pi * f * 10 * t) * np.exp(-t / 0.05)
    return s * np.exp(-t / 1.1) * trem * np.minimum(1, t / 0.004)


def cello(f, d):
    t = tt(d); vibr = 1 + 0.004 * np.sin(2 * np.pi * 5.0 * t) * np.minimum(1, t / 0.6)
    ph = 2 * np.pi * f * np.cumsum(vibr) / SR; s = np.zeros_like(t)
    for k in range(1, 11):
        s += np.sin(k * ph) / k * (0.9 ** k)
    s += bp(rng.standard_normal(len(t)), 800, 3000) * 0.03                                   # bow hair
    env = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.45)
    return lp(s * env, 3)


# ---------------------------------------------------------------- music
T_NOTE = fr(755); T_HUSH = T_NOTE - BEAT; T_CELLO = fr(481); T_SOLO = fr(601); T_SOLO_END = fr(721)
CH_MIN = [('E2', ('E3', 'G3', 'B3'), ('G4', 'B4')), ('C2', ('C3', 'E3', 'G3'), ('E4', 'G4')),
          ('A1', ('A2', 'C3', 'E3'), ('C5', 'E4')), ('B1', ('B2', 'D#3', 'A3'), ('D#4', 'F#4'))]
CH_MAJ = [('E2', ('E3', 'G#3', 'B3'), ('G#4', 'B4')), ('A1', ('A2', 'C#3', 'E3'), ('C#5', 'E4')), ('E2', ('E3', 'G#3', 'B3'), ('B4', 'E5'))]
CELLO_MIN = ['G3', 'E3', 'C3', 'D#3', 'E3', 'B2', 'A2', 'B2']
CELLO_MAJ = ['G#3', 'A3', 'B3']

grid = [(T_NOTE - BAR * (k + 1), k, False) for k in range(int(T_NOTE / BAR) + 1)]          # minor bars count back from the note
grid = sorted((t0, (len(grid) - 1 - k) % 4, False) for t0, k, _ in grid)
grid += [(T_NOTE + BAR * k, k, True) for k in range(int((DUR - T_NOTE) / BAR) + 1)]          # E major from the note on
for t0, bar, major in grid:
    for beat in range(3):
        tb = t0 + beat * BEAT
        if tb < -0.01 or tb >= DUR or (T_HUSH <= tb < T_NOTE):     # the one beat of silence before the note
            continue
        tb = max(tb, 0.0)
        bass, mid, top = CH_MAJ[min(bar, len(CH_MAJ) - 1)] if major else CH_MIN[bar % 4]
        if T_SOLO <= tb < T_SOLO_END:                              # section 6: cello alone
            continue
        if beat == 0:
            add(pizz(hz(bass), 0.7), tb, 0.55, -0.15)
        else:
            for i, n in enumerate(mid):
                add(pizz(hz(n), 0.4), tb + i * 0.012, 0.22, 0.25 - 0.15 * i)
        if beat == 0 or (beat == 2 and bar % 2 == 0):
            add(vib(hz(top[0 if beat == 0 else 1])), tb, 0.22 if major else 0.16, 0.35)

# cello: one long note per bar from section 5, alone in 6, resolving to E major on the note
tc = T_CELLO; i = 0
while tc < T_HUSH - 0.2:
    d = min(BAR, T_HUSH - tc)
    add(cello(hz(CELLO_MIN[i % len(CELLO_MIN)]), d + 0.25), tc, 0.12 if tc < T_SOLO else 0.16, -0.25)
    tc += BAR; i += 1
for j, n in enumerate(CELLO_MAJ):
    tn = T_NOTE + j * BAR
    if tn < DUR:
        add(cello(hz(n), min(BAR + 0.4, DUR - tn)), tn, 0.15, -0.25)

# ---------------------------------------------------------------- room bed: crickets + house hum, rain in sections 4-5
hum_t = np.arange(N) / SR
bed = lp(rng.standard_normal(N), SR / 140) * 1.5 + 0.12 * np.sin(2 * np.pi * 59.7 * hum_t) + 0.05 * np.sin(2 * np.pi * 119.4 * hum_t)
L += bed * 0.012; R += bed * 0.012
for k in range(int(DUR * 1.4)):                                     # cricket chirps: 3 pulses at 4.3-4.8 kHz
    at = rng.uniform(0, DUR); f = rng.uniform(4300, 4800); pan = rng.uniform(-0.8, 0.8)
    for p in range(3):
        c = np.sin(2 * np.pi * f * tt(0.035)) * np.sin(np.pi * tt(0.035) / 0.035) ** 2
        add(c, at + p * 0.05, 0.010, pan)
r0, r1 = int(fr(361) * SR), int(fr(600) * SR)
rain = bp(rng.standard_normal(r1 - r0), 1200, 7000) * 0.5
env = np.minimum(1, np.arange(r1 - r0) / (SR * 1.5)) * np.minimum(1, (r1 - r0 - np.arange(r1 - r0)) / (SR * 1.5))
L[r0:r1] += rain * env * 0.03; R[r0:r1] += np.roll(rain, 911) * env * 0.03
for k in range(70):                                                 # drops on the window
    add(bp(rng.standard_normal(int(SR * 0.02)), 2000, 6000) * np.exp(-tt(0.02) / 0.004), rng.uniform(fr(361), fr(598)), 0.05, -0.6)


# ---------------------------------------------------------------- SFX (each made here, new)
def click(at, g=0.25, pan=-0.2):                                    # flashlight switch: two tiny clicks
    for o, f in ((0, 3800), (0.028, 2600)):
        add(bp(rng.standard_normal(int(SR * 0.012)), f * 0.6, f * 1.6) * np.exp(-tt(0.012) / 0.0025), at + o, g, pan)


def rustle(at, d=0.5, g=0.07, pan=0.0, lo=600, hi=5000):          # cloth / blanket / knees on the rug
    n = int(SR * d); s = bp(rng.standard_normal(n), lo, hi)
    grain = lp(np.abs(rng.standard_normal(n)), SR / 40); s *= grain / grain.max()
    add(s * np.sin(np.pi * np.arange(n) / n) ** 1.5, at, g, pan)


def creak(at, d=0.7, f0=180, f1=320, g=0.06, pan=0.3):               # hinge / floorboard: grainy pitch glide
    th = tt(d); f = f0 + (f1 - f0) * th / d + 15 * np.sin(2 * np.pi * 7 * th)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.85).astype(float)
    s = bp(pulses + 0.2 * rng.standard_normal(len(th)), 200, 3000)
    add(s * np.sin(np.pi * th / d) ** 0.7, at, g, pan)


def hangers(at, pan=0.5):
    for k in range(4):
        f = rng.uniform(2300, 3600); th = tt(0.35)
        add(np.sin(2 * np.pi * f * th) * np.exp(-th / 0.06) + 0.5 * np.sin(2 * np.pi * f * 1.48 * th) * np.exp(-th / 0.04), at + k * rng.uniform(0.07, 0.13), 0.03, pan)


def kiss(at):
    add(bp(rng.standard_normal(int(SR * 0.05)), 900, 3500) * np.exp(-tt(0.05) / 0.012), at, 0.06, -0.3)


def tap(at, pan=-0.5):
    add(bp(rng.standard_normal(int(SR * 0.008)), 2500, 6000) * np.exp(-tt(0.008) / 0.002), at, 0.05, pan)


def step(at, g=0.12, pan=0.1, echo=False):
    s = lp(rng.standard_normal(int(SR * 0.12)), SR / 260) * np.exp(-tt(0.12) / 0.03) * 3
    add(s, at, g, pan)
    if echo:
        for e in range(1, 4):
            add(s, at + e * 0.09, g * 0.35 ** e, -pan)


def door_close(at):
    add(lp(rng.standard_normal(int(SR * 0.25)), SR / 180) * np.exp(-tt(0.25) / 0.05) * 3, at, 0.12, 0.1)
    click(at + 0.06, 0.12, 0.1)


def paper(at, d=0.6, g=0.05):
    n = int(SR * d); s = bp(rng.standard_normal(n), 1800, 9000)
    crk = (rng.random(n) > 0.9985).astype(float); s += lp(crk, 2) * 6
    add(s * np.sin(np.pi * np.arange(n) / n), at, g, -0.1)


def tape(at):
    n = int(SR * 0.5); th = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 1500, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * th)) * np.sin(np.pi * th / 0.5)
    add(s, at, 0.035, -0.1)


def breath(at, d=1.3):                                               # one shaky breath in
    th = tt(d); s = bp(rng.standard_normal(len(th)), 350, 1600) * (0.65 + 0.35 * np.sin(2 * np.pi * 6.5 * th))
    add(s * np.sin(np.pi * th / d) ** 1.2, at, 0.07, 0.0)


# frame table (global frames: section n starts at (n - 1) * 120 + 1)
click(fr(1), 0.3)                                   # 1: the torch is on as the video starts (loop: it clicked on)
rustle(fr(3), 0.4, 0.05, -0.2, 300, 2500)           # 1: knees shifting on the rug
rustle(fr(38), 0.7, 0.07, -0.2)                     # 1: she comes up off the floor
rustle(fr(76), 0.3, 0.05, -0.1)                     # 1: thumbs up
creak(fr(121), 0.9, 210, 360, 0.05, 0.45)           # 2: the closet door swings open
hangers(fr(150))                                    # 2: the beam / hangers on the rail
rustle(fr(192), 0.5, 0.05, 0.3)                     # 2: she turns to him
rustle(fr(276), 0.6, 0.05, -0.3, 400, 3000)         # 3: the blanket as she leans in
kiss(fr(292))                                       # 3: the small kiss
for f in (366, 377, 388):                           # 4: his thumb on the phone
    tap(fr(f))
for f in (459, 468, 477):                           # 4: her steps out
    step(fr(f), 0.1, 0.0)
door_close(fr(479))                                 # 4: the door pulls shut as the section ends
creak(fr(482), 0.6, 140, 210, 0.04, 0.2)            # 5: the door opens a crack, later that night
creak(fr(534), 0.8, 110, 170, 0.06, -0.1)           # 5: a floorboard as she gets up (she freezes)
rustle(fr(645), 0.8, 0.05, -0.2)                    # 6: she goes down by the bed
click(fr(674), 0.28)                                # 6: the torch, out of habit
for f in (606, 615):                                # 6: the empty room answers: echo on a creak of the floor
    step(fr(f), 0.05, 0.2, echo=True)
paper(fr(741), 0.5, 0.04)                           # 7: the light finds paper
tape(fr(756))                                       # 7: the tape on the note
paper(fr(758), 0.9, 0.05)                           # 7: the note
breath(fr(812))                                     # 7: one shaky breath before she laughs
click(fr(838), 0.22)                                # 7: the torch clicks off (loops to frame 1's click on)

mix = np.stack([L, R], 1)
fi = int(SR * 0.005); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fd = int(SR * 0.25); mix[-fd:] *= np.linspace(1, 0, fd)[:, None]
mix *= 10 ** (-17 / 20) / max(np.sqrt(np.mean(mix ** 2)), 1e-9)
if np.max(np.abs(mix)) > 0.89: mix *= 0.89 / np.max(np.abs(mix))
with wave.open(OUT, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix * 32767).astype(np.int16).tobytes())
rms = [20 * np.log10(np.sqrt(np.mean(mix[int(s * SR):int((s + 1) * SR)] ** 2)) + 1e-9) for s in range(int(DUR))]
print('SFX ok', OUT, 'per-second dB:', ' '.join('%.0f' % v for v in rms))
