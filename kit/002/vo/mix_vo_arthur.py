# Mix the Arthur narration over the pre-narration 002 audio (music + SFX only).
# usage: python3 mix_vo_arthur.py music.wav voice.wav out.wav
import sys, wave, numpy as np
SR = 44100
def readwav(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ch)
music = readwav(sys.argv[1]); voice = readwav(sys.argv[2])[:, 0]
# (start, end) inside the take -> video time (hook = first 1 s)
LINES = [
    ((0.00, 3.00), 1.15),   # You wake up, and everyone has a number over their head.
    ((3.42, 5.38), 4.35),   # It's how many days they have left.
    ((5.63, 7.28), 8.90),   # Most people have decades.
    ((7.73, 9.58), 11.20),  # Then your best friend waves at you.
    ((9.87, 11.05), 13.60), # His says two.
    ((11.46, 14.30), 15.95),# So you call in sick. You don't say why.
    ((14.73, 17.35), 18.80),# He wins every game. You let him.
    ((17.81, 20.63), 21.50),# Day two, you take him up to the roof.
    ((21.11, 23.10), 26.20),# You could tell him. You don't.
    ((23.47, 24.92), 28.60),# Neither of you says much.
    ((25.22, 27.86), 31.20),# On the way home, you pass a shop window.
    ((28.29, 29.80), 34.60),# Huh. Same as his.
    ((30.24, 31.66), 36.80),# Would you want to know yours?
]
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
