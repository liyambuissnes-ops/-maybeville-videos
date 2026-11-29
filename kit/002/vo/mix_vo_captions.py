# Mix the caption-matched Arthur (Eleven v4) narration over the pre-narration 002 audio (music + SFX only).
# usage: python3 mix_vo_arthur.py music.wav voice.wav out.wav
import sys, wave, numpy as np
SR = 44100
def readwav(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ch)
music = readwav(sys.argv[1]); voice = readwav(sys.argv[2])[:, 0]
# (start, end) inside the take -> video time (hook = first 1 s)
LINES = [  # narration reads the on-screen captions; each line starts with its caption
 ((0.00,3.36),0.95),((3.97,6.22),4.45),((6.67,9.62),6.40),((9.83,11.73),9.40),((12.28,14.15),11.35),((14.55,15.40),13.50),
 ((15.71,17.14),16.25),((17.56,20.85),18.40),((21.25,23.63),21.75),((24.07,25.84),24.20),((26.21,26.98),26.30),
 ((27.30,28.97),28.45),((29.51,31.71),31.35),((32.14,33.69),34.00),((34.22,35.24),36.90)]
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
