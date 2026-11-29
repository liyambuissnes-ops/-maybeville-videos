import wave, numpy as np
SR = 44100
def readwav(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ch)

music = readwav('/home/claude/v2/sfx_days.wav')            # 39.5 s stereo, video timeline
voice = readwav('/home/claude/v2/vo/voice.wav')[:, 0]      # mono take

# (start, end) inside the take  ->  video time where the line starts
LINES = [
    ((0.00, 2.48), 1.15),   # One morning, everyone wakes up with a number above their head.
    ((3.82, 5.29), 3.75),   # It's how many days they have left.
    ((6.60, 8.26), 6.25),   # The barista has eighteen thousand.
    ((9.64, 11.94), 8.55),  # The man walking past has twenty-seven thousand.
    ((13.24, 14.52), 11.35),# Then you see your best friend.
    ((15.78, 16.40), 13.15),# Two.
    ((17.49, 20.82), 16.25),# So you skip work. You skip everything.
    ((23.27, 25.15), 21.30),# You spend his last two days together.
    ((26.80, 29.76), 31.30),# And on the last night... you finally look in the mirror.
    ((31.48, 33.10), 36.60),# Would you want to know your number?
]
N = len(music)
vt = np.zeros(N, np.float32); act = np.zeros(N, np.float32)
fade = int(0.04 * SR)
for (a, b), at in LINES:
    seg = voice[int(a * SR):int(b * SR)].copy()
    seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i = int(at * SR); j = min(N, i + len(seg))
    vt[i:j] += seg[:j - i]; act[i:j] = 1
# duck envelope: -6 dB while the voice speaks, 150 ms ramps
k = int(0.15 * SR)
env = np.convolve(act, np.ones(k) / k, mode='same')
env = np.clip(env * 1.6, 0, 1)
gain = 10 ** (-6 * env / 20)
mix = music * gain[:, None]
# voice level: speech RMS about 2.2x the ducked music RMS while speaking
spk = act > 0
vr = np.sqrt((vt[spk] ** 2).mean()); mr = np.sqrt((mix[spk] ** 2).mean())
vt *= (2.2 * mr) / vr
mix = mix + vt[:, None]
pk = np.abs(mix).max(); mix *= 0.93 / pk
print('voice/music rms ratio set; peak scale', round(0.93 / pk, 3))
pcm = (mix * 32767).astype(np.int16)
with wave.open('/home/claude/v2/mix_vo.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
# check every line lands and nothing is silent
r = [round(float(np.sqrt((mix[s * SR:(s + 1) * SR] ** 2).mean())), 3) for s in range(int(N / SR))]
print(r)
