# Final audio for 004: music (ducked -6 dB under voice) + Arthur v4 narration + reaction sounds.
import wave, numpy as np, subprocess, os
SR = 44100; N = 37 * SR
W = '/home/claude/work/vo2'
def rd(p):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(out, np.float32)
def rd_st(p):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2)
music = rd_st('/home/claude/-maybeville-videos/kit/004/music_thoughts.wav')[:N]
if len(music) < N: music = np.vstack([music, np.zeros((N - len(music), 2), np.float32)])
narr = np.zeros(N, np.float32); x = rd(W + '/narr_timed.wav'); narr[:min(N, len(x))] = x[:N]
fx = np.zeros(N, np.float32); act = np.zeros(N, np.float32)
act[np.abs(narr) > 0.01] = 1
def onset(x, thr=0.12):
    w = int(SR * 0.01); e = np.sqrt(np.convolve(x * x, np.ones(w) / w, 'same')); m = e.max()
    return int(np.argmax(e > thr * m))
# (file, place_at_s, max_len_s, gain, pan)
CUES = [('gasp_class1.wav', 0.10, 2.2, 1.0), ('sigh_oldman.wav', 8.35, 2.0, 0.9), ('ooh_class.wav', 13.6, 2.5, 0.55),
        ('knock_a.wav', 22.3, 1.3, 0.9), ('mom1.wav', 23.0, 2.3, 0.9), ('creak_b.wav', 25.0, 2.2, 0.7), ('t_didnt.wav', 0.35, 1.5, 0.8), ('t_five.wav', 2.7, 1.4, 0.8), ('t_shoes.wav', 6.1, 1.9, 0.8), ('t_homework.wav', 11.3, 1.7, 0.8), ('t_pizza.wav', 18.9, 0.9, 0.9), ('t_scared.wav', 26.6, 1.0, 0.8)]
for f, at, ln, g in CUES:
    x = rd(f'{W}/fx/{f}'); x = x / (np.abs(x).max() + 1e-9)
    o = max(0, onset(x) - int(0.06 * SR)); seg = x[o:o + int(ln * SR)].copy()
    fi, fo = int(0.02 * SR), int(0.25 * SR); seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
    i = int(at * SR); j = min(N, i + len(seg)); fx[i:j] += seg[:j - i] * g * 0.55
    act[i:j] = 1
k = int(0.2 * SR); env = np.clip(np.convolve(act, np.ones(k) / k, 'same') * 1.6, 0, 1)
duck = 10 ** (-6 * env / 20)
mix = music * duck[:, None]
spk = narr != 0
vr = np.sqrt((narr[np.abs(narr) > 0.01] ** 2).mean()); mr = np.sqrt((mix[np.abs(narr) > 0.01] ** 2).mean())
narr *= (2.2 * mr) / vr
mix = mix + narr[:, None] + fx[:, None]
mix *= 0.93 / np.abs(mix).max()
pcm = (mix * 32767).astype(np.int16)
with wave.open(W + '/final_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', W + '/final_raw.wav', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '44100', W + '/final_mix.wav'], check=True)
print('rms per s', [round(float(np.sqrt((mix[s * SR:(s + 1) * SR] ** 2).mean())), 3) for s in range(37)])
