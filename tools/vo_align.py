"""Cut a one-take voiceover into its lines and place each line at its section start (reusable, any video).
Splits on the longest silences (N lines = N-1 biggest gaps), trims, and puts line k at starts[k] + lead frames
(if a line runs long, the next one waits until it ends + 0.12 s). Writes a mono 44.1k WAV the length of the video
and a JSON with every line's [start, end] in seconds (for ducking + caption timing).
run: blender -b --factory-startup -P tools/vo_align.py -- VO.mp3 OUT.wav OUT.json FRAMES START1,START2,... [LEAD=2]"""
import sys, json, wave
import numpy as np
import aud

a = sys.argv[sys.argv.index('--') + 1:]
src, out_wav, out_json, nfr = a[0], a[1], a[2], int(a[3])
starts = [int(x) for x in a[4].split(',')]; lead = int(a[5]) if len(a) > 5 else 2
SR = 44100; FPS = 24.0
snd = aud.Sound(src).resample(SR, False).rechannel(1)
x = np.asarray(snd.data(), dtype=np.float64).reshape(-1)
hop = int(SR * 0.01)
rms = np.sqrt(np.convolve(x ** 2, np.ones(hop * 3) / (hop * 3), 'same'))[::hop]
thr = max(rms.max() * 0.04, np.percentile(rms, 20) * 3)
on = rms > thr
idx = np.flatnonzero(on)
first, last = idx[0], idx[-1]
gaps = []                                              # (length, start, end) of silent runs inside the speech
i = first
while i <= last:
    if not on[i]:
        j = i
        while j <= last and not on[j]:
            j += 1
        gaps.append((j - i, i, j)); i = j
    else:
        i += 1
n = len(starts)
cuts = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
bounds = [first] + [c for g in cuts for c in (g[1], g[2])] + [last + 1]
lines = [(bounds[2 * k], bounds[2 * k + 1]) for k in range(n)]
out = np.zeros(int(SR * nfr / FPS)); times = []; t_free = 0.0
for k, (s, e) in enumerate(lines):
    s0 = max(0, s * hop - int(0.04 * SR)); e0 = min(len(x), e * hop + int(0.12 * SR))
    seg = x[s0:e0].copy(); fade = int(0.01 * SR)
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    at = max((starts[k] - 1 + lead) / FPS - 0.04, t_free)
    i0 = int(at * SR); seg = seg[:max(0, len(out) - i0)]
    out[i0:i0 + len(seg)] += seg
    times.append([round(at, 3), round(at + len(seg) / SR, 3)]); t_free = at + len(seg) / SR + 0.12
    print('VO line %d: %.2f-%.2f s (%.2f s long; section starts %.2f s)' % (k + 1, at, at + len(seg) / SR, len(seg) / SR, (starts[k] - 1) / FPS))
pk = np.abs(out).max()
out = out / pk * 0.89 if pk > 0 else out
with wave.open(out_wav, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump(dict(lines=times), open(out_json, 'w'))
print('VO gaps used (s):', [round(g[0] * 0.01, 2) for g in cuts])
