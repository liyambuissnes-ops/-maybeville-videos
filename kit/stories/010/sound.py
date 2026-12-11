"""sound for 010 (35 s, 840 frames @24): NEW music bed for the channel = fingerpicked acoustic guitar + soft brushes,
76 bpm, A minor (Am F Dm E) -> C major from section 4 (C G Am F). City: traffic hum, car whooshes, drone buzz and a
screen jingle until the FREEZE (frame 66) -> a power-down whine and ~1 s of near silence. Then the guitar alone,
birds from section 3, bike bells + chatter + brushes from section 4, cafe voices + cups in 5, a quiet night in 6,
section 7: the screen chime, the music drops to one held chord, a soft heartbeat, the last note rings out.
run: blender -b --factory-startup -P kit/stories/010/sound.py -- OUT.wav"""
import sys, wave
import numpy as np
OUT = sys.argv[sys.argv.index('--') + 1]
SR = 44100; FPS = 24.0; DUR = 840 / FPS; N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(1010)


def tt(d): return np.arange(int(SR * d)) / SR
def fr(f): return (f - 1) / FPS


def lp(x, w):
    w = max(1, int(w)); c = np.cumsum(np.concatenate([np.zeros(w), x]))
    y = (c[w:] - c[:-w]) / w
    return np.roll(y, -w // 2)


def bp(x, lo, hi): return lp(x, SR / hi) - lp(x, SR / lo)


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))


def env_seg(n, pts):
    """piecewise-linear envelope over the whole track: pts = [(time_s, gain)]"""
    t = np.arange(n) / SR; ts, gs = zip(*pts)
    return np.interp(t, ts, gs)


def hz(n):
    s = dict(C=-9, D=-7, E=-5, F=-4, G=-2, A=0, B=2)[n[0]] + (1 if '#' in n else 0) - (1 if 'b' in n[1:-1] else 0) + 12 * (int(n[-1]) - 4)
    return 440.0 * 2 ** (s / 12)


def pluck(f, d=2.6, bright=1.0, base=1.6):
    t = tt(d); s = np.zeros_like(t)
    for k in range(1, 10):
        if f * k > 9000: break
        s += (1.0 / k ** 1.3) * np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k)) * np.exp(-t * (base + 0.9 * k * bright))
    att = np.minimum(1.0, t / 0.004)
    return s * att * 0.5


# ---------------------------------------------------------------- music: guitar + brushes
BEAT = 60 / 76.0; E8 = BEAT / 2; BAR = 4 * BEAT
CH = dict(Am=('A2', 'E3', 'A3', 'C4', 'E4'), F=('F2', 'C3', 'F3', 'A3', 'C4'), Dm=('D3', 'A3', 'D4', 'F4', 'A4'),
          E=('E2', 'B2', 'E3', 'G#3', 'B3'), C=('C3', 'G3', 'C4', 'E4', 'G4'), G=('G2', 'D3', 'G3', 'B3', 'D4'))
PICK = (0, 2, 3, 2, 1, 2, 4, 2)                       # travis-ish: bass, mid, top, mid, alt bass, mid, high, mid
T_FREEZE = fr(48); T_GTR = fr(48) + 1.7; T_MAJ = fr(361); T_REV = fr(758); END = DUR
t = T_GTR; prog_min = ('Am', 'F', 'Dm', 'E'); prog_maj = ('C', 'G', 'Am', 'F'); bar_i = 0
while t < T_REV - 0.05:
    chord = (prog_maj if t >= T_MAJ - 0.2 else prog_min)[bar_i % 4]
    for k, idx in enumerate(PICK):
        tn = t + k * E8 + rng.normal(0, 0.008)
        if tn >= T_REV - 0.05: break
        v = 0.9 if k in (0, 4) else 0.6
        add(pluck(hz(CH[chord][idx])), tn, v * (0.55 if tn < T_MAJ else 0.62), pan=(-0.25 if idx < 2 else 0.25))
    t += BAR; bar_i += 1
# brushes from section 4: a soft swish on 2 and 4 + a quiet stir under it
t = T_MAJ
while t < T_REV - 0.1:
    for b in (1, 3):
        n = int(SR * 0.22); sw = bp(rng.standard_normal(n), 2500, 9000) * np.exp(-tt(0.22) / 0.06)
        add(sw, t + b * BEAT, 0.10, pan=0.2)
    t += BEAT * 4
stir = bp(rng.standard_normal(N), 3000, 8000) * (0.5 + 0.5 * np.sin(2 * np.pi * np.arange(N) / SR / (BEAT * 2)) ** 2)
stir *= env_seg(N, [(0, 0), (T_MAJ, 0), (T_MAJ + 1, 0.03), (T_REV, 0.03), (T_REV + 0.3, 0)])
L += stir; R += stir * 0.8
# the end: one held Am(add9) chord after the reveal, ringing out to the last frame
for k, nn in enumerate(('A2', 'E3', 'B3', 'C4', 'E4')):
    add(pluck(hz(nn), d=END - T_REV, bright=0.25, base=0.45), T_REV + 0.6 + k * 0.09, 0.4)

dpad = END - T_REV; tp = tt(dpad)                                               # a soft held pad under the last chord
add(sum(np.sin(2 * np.pi * hz(nn) * tp) for nn in ('A3', 'C4', 'E4', 'B4')) * np.minimum(1, tp / 0.8) * np.exp(-tp / 3.0), T_REV + 0.4, 0.05)

# ---------------------------------------------------------------- city before the freeze
n = int(SR * (T_FREEZE + 0.05)); tc = np.arange(n) / SR
hum = lp(rng.standard_normal(n), SR / 180) * 2.0 + 0.25 * np.sin(2 * np.pi * 62 * tc) + 0.15 * np.sin(2 * np.pi * 93 * tc)
hum *= np.minimum(1, tc / 0.02); hum[-int(SR * 0.03):] *= np.linspace(1, 0, int(SR * 0.03))
add(hum, 0, 0.8); add(np.roll(hum, 3000), 0, 0.5, pan=0.4)
for k, at in enumerate((0.1, 0.35, 0.6, 0.8, 1.05, 1.3, 1.45, 1.7)):                           # notification pings everywhere
    if at < T_FREEZE - 0.1:
        nn = ('E6', 'A6', 'C7', 'G6')[k % 4]; add(np.sin(2 * np.pi * hz(nn) * tt(0.25)) * np.exp(-tt(0.25) / 0.05), at, 0.07, pan=(-0.6, 0.5, -0.2, 0.7)[k % 4])
for at, f0_, pan in ((0.25, 420, -0.5), (1.0, 370, 0.6), (1.55, 455, -0.2)):                    # horns
    d = 0.35 if at < 1.5 else max(0.05, T_FREEZE - at); th = tt(d)
    add(lp(np.sign(np.sin(2 * np.pi * f0_ * th)) * 0.6 + np.sin(2 * np.pi * f0_ * 1.26 * th) * 0.4, 3) * np.minimum(1, th / 0.01), at, 0.06, pan)
for k, (at, pan) in enumerate(((0.2, -0.6), (0.9, 0.5), (1.5, -0.3), (2.1, 0.6))):
    d = 1.1; w = bp(rng.standard_normal(int(SR * d)), 200, 2500) * np.sin(np.pi * tt(d) / d) ** 2
    add(w[:int(SR * max(0.05, T_FREEZE - at))], at, 0.55, pan)
buzz = np.sign(np.sin(2 * np.pi * 182 * tc + 0.3 * np.sin(2 * np.pi * 7 * tc))) * 0.5 + np.sin(2 * np.pi * 364 * tc) * 0.3
add(lp(buzz, 6) * np.minimum(1, tc / 0.2), 0, 0.03, pan=0.3)
for k, nn in enumerate(('E5', 'G5', 'B5', 'E6', 'B5', 'G5', 'E5', 'G5', 'B5', 'E6')):     # screen ad jingle
    tn = 0.15 + k * 0.24
    if tn < T_FREEZE - 0.05:
        s = np.sin(2 * np.pi * hz(nn) * tt(0.2)) * np.exp(-tt(0.2) / 0.06)
        add(s, tn, 0.05, pan=-0.2)
# the freeze: everything cuts; a power-down whine slides from 900 Hz to nothing
d = 0.9; tw = tt(d); f_ = 900 * np.exp(-tw * 3.2)
whine = np.sin(2 * np.pi * np.cumsum(f_) / SR) * np.exp(-tw * 2.2)
add(whine, T_FREEZE, 0.12)
add(bp(rng.standard_normal(int(SR * 0.08)), 200, 3000) * np.exp(-tt(0.08) / 0.02), T_FREEZE, 0.25)    # the clunk
tone = lp(rng.standard_normal(N), SR / 400) * env_seg(N, [(0, 0), (T_FREEZE + 1.2, 0), (T_FREEZE + 2.2, 0.25), (DUR, 0.25)])   # dead silence first
L += tone * 0.15; R += tone * 0.15                                                                      # room tone, never dead silent

# ---------------------------------------------------------------- life coming back
def chirp(f0, f1, d):
    tw = tt(d); f = np.linspace(f0, f1, len(tw))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tw / d)


for k in range(33):                                                     # birds: from section 3, more each section
    at = rng.uniform(fr(241), fr(600)) if k < 30 else rng.uniform(fr(721), T_REV)
    g = 0.03 + 0.03 * min(1, (at - fr(241)) / 10)
    f0 = rng.uniform(2800, 4200)
    for j in range(rng.integers(2, 5)):
        add(chirp(f0, f0 * rng.uniform(1.1, 1.4), 0.06), at + j * 0.09, g, pan=rng.uniform(-0.8, 0.8))


def murmur(n, rate=4.0, seed=0):
    r = np.random.default_rng(seed); x = bp(r.standard_normal(n), 250, 1800)
    am = lp(np.abs(r.standard_normal(n // 400 + 1)), 3).repeat(400)[:n]
    return x * (0.4 + am)


m = murmur(N, seed=3) * env_seg(N, [(0, 0), (fr(241), 0), (fr(241) + 1, 0.12), (fr(361), 0.2), (fr(481), 0.32), (fr(600), 0.32),
                                     (fr(601), 0.1), (fr(720), 0.1), (fr(721), 0.28), (T_REV, 0.28), (T_REV + 0.5, 0.0), (DUR, 0)])
L += m * 0.5; R += np.roll(m, 900) * 0.5
for at, pan in ((fr(380), 0.3), (fr(430), -0.4), (fr(455), 0.2)):                          # bike bells
    bell = sum(np.sin(2 * np.pi * f * tt(0.5)) * np.exp(-tt(0.5) / 0.15) * a for f, a in ((2350, 1), (5900, 0.3)))
    add(bell, at, 0.06, pan); add(bell, at + 0.14, 0.05, pan)
for k in range(10):                                                                        # cups + cutlery at the tables
    at = rng.uniform(fr(485), fr(598))
    add(sum(np.sin(2 * np.pi * f * tt(0.15)) * np.exp(-tt(0.15) / 0.03) for f in (3100, 4700)), at, 0.03, pan=rng.uniform(-0.5, 0.5))
for k in range(6):                                                                         # laughs (soft bursts)
    at = rng.uniform(fr(500), fr(590)); d = 0.5
    add(bp(rng.standard_normal(int(SR * d)), 300, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * tt(d))) * np.sin(np.pi * tt(d) / d), at, 0.06, pan=-0.2)
crick = np.sin(2 * np.pi * 4300 * np.arange(N) / SR) * (np.sin(2 * np.pi * 28 * np.arange(N) / SR) > 0.6) * \
        (np.sin(2 * np.pi * 0.9 * np.arange(N) / SR) > 0) * env_seg(N, [(0, 0), (fr(601), 0), (fr(610), 0.02), (fr(716), 0.02), (fr(720), 0), (DUR, 0)])
L += crick; R += np.roll(crick, 2000)

# ---------------------------------------------------------------- section 7: the reveal
for k, nn in enumerate(('C6', 'G6', 'C7')):                                               # the screen chime
    add(np.sin(2 * np.pi * hz(nn) * tt(1.2)) * np.exp(-tt(1.2) / 0.35), T_REV + k * 0.12, 0.05)
add(lp(rng.standard_normal(int(SR * 0.25)), 3) * np.exp(-tt(0.25) / 0.06), T_REV - 0.02, 0.06)          # power-on crackle
for b in range(6):                                                                         # soft heartbeat under the hold
    at = T_REV + 1.4 + b * 0.82
    for o, g in ((0, 1.0), (0.17, 0.7)):
        add(np.sin(2 * np.pi * 55 * tt(0.18)) * np.exp(-tt(0.18) / 0.05), at + o, 0.12 * g)

# ---------------------------------------------------------------- real street sound (user: honks + real city)
def horn(at, f0, d, gain, pan):
    th = tt(d); s = np.sign(np.sin(2 * np.pi * f0 * th)) * 0.55 + np.sign(np.sin(2 * np.pi * f0 * 1.26 * th)) * 0.45
    add(lp(s, 3) * np.minimum(1, th / 0.01) * np.minimum(1, (d - th) / 0.02), at, gain, pan)
def pass_by(at, d, gain, pan):
    th = tt(d); w = bp(rng.standard_normal(len(th)), 90, 1400) * np.sin(np.pi * th / d) ** 3
    w += 0.4 * np.sin(2 * np.pi * (70 + 30 * th / d) * th) * np.sin(np.pi * th / d) ** 3
    add(w, at, gain, pan)
# day 1: stuck people leaning on horns, a siren far away
for k in range(14):
    at = rng.uniform(fr(122), fr(238)); d = rng.choice((0.25, 0.4, 0.8, 1.3))
    horn(at, rng.choice((330, 370, 415, 440, 495)), d, rng.uniform(0.03, 0.06), rng.uniform(-0.8, 0.8))
ts = tt(fr(240) - fr(121)); siren = np.sin(2 * np.pi * np.cumsum(650 + 180 * np.sin(2 * np.pi * 0.45 * ts)) / SR)
add(lp(siren, 2) * np.sin(np.pi * ts / ts[-1]) ** 2, fr(121), 0.025, 0.5)
# days 3-31: 2005 traffic again: cars passing, an engine bed, a few honks (fewer at night, none in the evening hush)
for (a, b, n_pass, n_honk) in ((241, 360, 9, 3), (361, 480, 10, 4), (481, 600, 6, 2), (601, 720, 5, 1), (721, 758, 4, 1)):
    bed = lp(rng.standard_normal(int(SR * (fr(b) - fr(a)))), SR / 160) * 1.6
    nb = len(bed); bed *= np.minimum(1, np.arange(nb) / (SR * 0.3)) * np.minimum(1, (nb - np.arange(nb)) / (SR * 0.3))
    add(bed, fr(a), 0.18)
    for k in range(n_pass):
        pass_by(rng.uniform(fr(a), max(fr(a) + 0.05, fr(b) - 1.6)), rng.uniform(1.2, 2.0), rng.uniform(0.25, 0.4), rng.uniform(-0.7, 0.7))
    for k in range(n_honk):
        horn(rng.uniform(fr(a), max(fr(a) + 0.05, fr(b) - 0.5)), rng.choice((370, 415, 440)), rng.choice((0.18, 0.3)), 0.03, rng.uniform(-0.6, 0.6))
# day 31: the traffic brakes hard when the big screen comes on (tyre squeal + one long horn), then everything holds
for k, pan in enumerate((-0.4, 0.3, 0.6)):
    d = 0.7; th = tt(d); sq = np.sin(2 * np.pi * np.cumsum(2100 - 500 * th / d + 60 * np.sin(2 * np.pi * 23 * th)) / SR)
    add(sq * np.sin(np.pi * th / d) ** 2, fr(760) + k * 0.12, 0.02, pan)
horn(fr(766), 415, 0.9, 0.035, -0.3)
for at in (fr(728), fr(729.5), fr(744), fr(745.5)):                                               # screens flickering back on
    add(lp(rng.standard_normal(int(SR * 0.12)), 3) * np.exp(-tt(0.12) / 0.03), at, 0.05)
for b in range(3):                                                                         # emergency alert tone (853 + 960 Hz) when the card drops in
    d = 0.32; th = tt(d); add((np.sin(2 * np.pi * 853 * th) + np.sin(2 * np.pi * 960 * th)) * 0.5 * np.minimum(1, th / 0.01) * np.minimum(1, (d - th) / 0.02), fr(50) + b * 0.42, 0.09)
t_ping = fr(828)                                                                           # the very last sound: ONE notification ping
for nn, o in (("E6", 0.0), ("A6", 0.11)):
    add(np.sin(2 * np.pi * hz(nn) * tt(0.6)) * np.exp(-tt(0.6) / 0.12), t_ping + o, 0.12)

mix = np.stack([L, R], 1)
fi = int(SR * 0.01); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
fd = int(SR * 0.4); mix[-fd:] *= np.linspace(1, 0, fd)[:, None]
mix *= 10 ** (-17 / 20) / max(np.sqrt(np.mean(mix ** 2)), 1e-9)
if np.max(np.abs(mix)) > 0.89: mix *= 0.89 / np.max(np.abs(mix))
with wave.open(OUT, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix * 32767).astype(np.int16).tobytes())
rms = [20 * np.log10(np.sqrt(np.mean(mix[int(s * SR):int((s + 1) * SR)] ** 2)) + 1e-9) for s in range(int(DUR))]
print('SFX ok', OUT, 'per-second dB:', ' '.join('%.0f' % v for v in rms))
