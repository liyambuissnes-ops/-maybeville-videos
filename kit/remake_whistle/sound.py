"""Generate the fair soundscape for the whistle remake (5 s, 48 kHz stereo WAV). Blender's Python has numpy.
Run:  blender -b -P sound.py -- OUT.wav
Layers: crowd murmur, footsteps on dirt, distant fairground organ waltz, dad's two-note whistle (high, then low)."""
import sys, os, wave
import numpy as np

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'audio.wav'
SR, DUR = 48000, 5.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(31)


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):          # simple one-pole, fine for 5 s
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y


def bandnoise(lo, hi, n=N):
    x = rng.standard_normal(n)
    return lowpass(x, hi) - lowpass(x, lo)


def env_ad(n, att, dec):
    e = np.ones(n); a = int(att * SR); d = int(dec * SR)
    e[:a] = np.linspace(0, 1, a) if a else 1
    if d:
        e[-d:] *= np.linspace(1, 0, d)
    return e


# 1) crowd murmur: band noise with slow swells + many soft "voice" blips (formant-ish)
murmur = bandnoise(250, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t) * np.sin(2 * np.pi * 0.13 * t + 1))
voices = np.zeros(N)
for _ in range(70):
    st = rng.integers(0, N - SR // 2); ln = int(rng.uniform(0.12, 0.45) * SR)
    f0 = rng.uniform(110, 260); seg = np.arange(ln) / SR
    v = np.sin(2 * np.pi * f0 * seg) * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(3, 7) * seg))
    v += 0.4 * np.sin(2 * np.pi * f0 * 2.7 * seg)
    voices[st:st + ln] += v * env_ad(ln, 0.03, 0.08) * rng.uniform(0.05, 0.15)
voices = lowpass(voices, 1800)
crowd = 0.22 * murmur / (np.abs(murmur).max() + 1e-9) + 0.5 * voices / (np.abs(voices).max() + 1e-9)

# 2) footsteps on dirt: short soft crunches from several walkers
steps = np.zeros(N)
for w_ in range(7):
    per = rng.uniform(0.48, 0.62); ph = rng.uniform(0, per); vol = rng.uniform(0.15, 0.5)
    k = ph
    while k < DUR - 0.1:
        st = int(k * SR); ln = int(0.07 * SR)
        steps[st:st + ln] += rng.standard_normal(ln) * np.exp(-np.linspace(0, 6, ln)) * vol
        k += per
steps = lowpass(steps, 2500) - lowpass(steps, 300)

# 3) distant fairground organ: waltz in C (3/4, 150 bpm), reedy tone with tremolo, lowpassed (far away)
beat = 60 / 150
mel = [(76, 1), (79, 1), (84, 1), (83, 2), (79, 1), (77, 1), (76, 1), (74, 1), (72, 2), (76, 1), (79, 2)]
bass = [48, 55, 52, 55]
organ = np.zeros(N)
pos = 0.0
for note, ln_b in mel * 2:
    st = int(pos * SR); ln = int(ln_b * beat * SR)
    if st >= N:
        break
    ln = min(ln, N - st); seg = np.arange(ln) / SR; f = 440 * 2 ** ((note - 69) / 12)
    tone = sum(np.sin(2 * np.pi * f * h * seg) / h for h in (1, 2, 3, 4)) * (1 + 0.25 * np.sin(2 * np.pi * 6 * seg))
    organ[st:st + ln] += tone * env_ad(ln, 0.01, 0.05)
    pos += ln_b * beat
for b in range(int(DUR / beat)):   # oom-pah-pah
    st = int(b * beat * SR); ln = int(0.18 * SR)
    if st + ln >= N:
        break
    f = 440 * 2 ** ((bass[(b // 3) % 4] + (0 if b % 3 == 0 else 12) - 69) / 12)
    seg = np.arange(ln) / SR
    organ[st:st + ln] += 0.6 * np.sin(2 * np.pi * f * seg) * env_ad(ln, 0.005, 0.1)
organ = lowpass(organ, 1500)
# far-away room: two short echoes
for d, g in ((0.09, 0.35), (0.21, 0.2)):
    k = int(d * SR); organ[k:] += g * organ[:-k]

# 4) dad's whistle: two notes, HIGH then LOW (shot 2: notes appear at frames 72 and 88)
whistle = np.zeros(N)
for f0_frame, freq, ln_s in ((72, 1568.0, 0.55), (88, 1175.0, 0.75)):
    st = int(f0_frame / 24 * SR); ln = int(ln_s * SR); ln = min(ln, N - st)
    seg = np.arange(ln) / SR
    glide = freq * (1 + 0.015 * np.exp(-seg * 20) * -1) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * seg))
    phase = 2 * np.pi * np.cumsum(glide) / SR
    tone = np.sin(phase) + 0.08 * np.sin(2 * phase)
    breath = lowpass(rng.standard_normal(ln), 6000) * 0.08
    whistle[st:st + ln] += (tone + breath) * env_ad(ln, 0.03, 0.18)

# mix: whistle on top, crowd bed, organ low, steps low; crowd ducks a little under the whistle
duck = 1 - 0.35 * (np.convolve(np.abs(whistle) > 0.05, np.ones(4800) / 4800, mode='same') > 0.1)
bed = 0.55 * crowd * duck + 0.18 * organ / (np.abs(organ).max() + 1e-9) + 0.25 * steps / (np.abs(steps).max() + 1e-9)
L = bed + 0.5 * whistle
R = np.roll(bed, 240) * 0.95 + 0.5 * whistle      # slight width
fade = np.ones(N); fade[:2400] = np.linspace(0, 1, 2400); fade[-4800:] = np.linspace(1, 0.6, 4800)
st = np.stack([L * fade, R * fade], 1)
st *= 0.89 / np.abs(st).max()                       # peak about -1 dBFS
rms = np.sqrt((st ** 2).mean())
print('RMS dBFS %.1f' % (20 * np.log10(rms)))
for s in range(5):
    seg = st[s * SR:(s + 1) * SR]
    print('sec %d RMS %.1f dBFS' % (s, 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)))
pcm = (st * 32767).astype('<i2')
with wave.open(OUT, 'wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
print('MADE', OUT)
