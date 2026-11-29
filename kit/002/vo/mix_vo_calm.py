# Mix the calm Arthur v4 narration over the pre-narration 002 audio (music + SFX only).
# usage: python3 mix_vo_arthur.py music.wav voice.wav out.wav
import sys, wave, numpy as np
SR = 44100
def readwav(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ch)
music = readwav(sys.argv[1]); voice = readwav(sys.argv[2])[:, 0]
# (start, end) inside the take -> video time (hook = first 1 s)
LINES = [((0.00,3.45),1.15),((3.92,6.05),4.75),((6.54,8.32),8.70),((8.86,11.00),11.20),((11.53,13.34),13.70),
 ((13.89,16.95),16.10),((17.59,20.48),21.40),((20.92,23.35),26.20),((23.95,26.20),31.30),((26.60,27.96),34.30),((28.51,29.82),36.80)]
N = len(music); vt = np.zeros(N, np.float32); act = np.zeros(N, np.float32); fade = int(0.03 * SR)
for (a, b), at in LINES:
    seg = voice[int(a * SR):int(b * SR)].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(at * SR); j = min(N, i + len(seg)); vt[i:j] += seg[:j - i]; act[i:j] = 1
k = int(0.15 * SR)
env = np.clip(np.convolve(act, np.ones(k) / k, mode='same') * 1.6, 0, 1)
mix = music * (10 ** (-6 * env / 20))[:, None]          # music/SFX ducked 6 dB under speech
spk = act > 0
vt *= (2.2 * np.sqrt((mix[spk] ** 2).mean())) / np.sqrt((vt[spk] ** 2).mean())
mix = mix + vt[:, None]; mix *= 0.93 / np.abs(mix).max()
with wave.open(sys.argv[3], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('rms/s', [round(float(np.sqrt((mix[s*SR:(s+1)*SR] ** 2).mean())), 3) for s in range(int(N / SR))])
