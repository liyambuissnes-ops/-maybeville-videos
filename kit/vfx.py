import sys, os, glob
import numpy as np
from PIL import Image, ImageFilter

SRC, DST = sys.argv[1], sys.argv[2]
FPS = 24
os.makedirs(DST, exist_ok=True)
W, H = 1080, 1920
LIES = [3.9, 7.8, 11.6]
CUTS = [5.0, 9.5, 14.0, 19.0, 24.5, 30.0]
rng = np.random.default_rng(1)

yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.clip(1 - 0.32 * np.clip(d - 0.55, 0, None) ** 1.6, 0.55, 1)[..., None]
EDGE = np.clip((d - 0.6) / 0.8, 0, 1)[..., None]

def zoom(img, s, ox=0, oy=0):
    if abs(s - 1) < 1e-3 and ox == 0 and oy == 0: return img
    w2, h2 = W / s, H / s
    x0 = (W - w2) / 2 + ox; y0 = (H - h2) / 2 + oy
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w2, y0 + h2))

files = sorted(glob.glob(os.path.join(SRC, "o_*.png")))
for i, fp in enumerate(files):
    t = i / FPS
    img = Image.open(fp).convert("RGB")
    end_card = t >= 30.0
    # punch zoom at each lie
    s = 1.0
    for L in LIES:
        k = (t - L) / 0.45
        if 0 <= k <= 1: s = max(s, 1 + 0.045 * (1 - k) ** 2)
    # whoosh transition around cuts (except into end card handled softly)
    blur = 0
    for c in CUTS:
        dt = t - c
        if -0.12 <= dt < 0.12:
            k = 1 - abs(dt) / 0.12
            s = max(s, 1 + 0.06 * k); blur = max(blur, k)
    if not end_card: img = zoom(img, s)
    if blur > 0:
        a = np.asarray(img).astype(np.float32); acc = a.copy(); n = 1
        for sh in (12, 24, 36, -12, -24):
            acc += np.roll(a, int(sh * blur), axis=0); n += 1
        img = Image.fromarray((acc / n).astype(np.uint8))
    a = np.asarray(img).astype(np.float32) / 255.0
    if not end_card:
        # grade: gentle contrast + warmth
        a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1)
        a[..., 0] *= 1.03; a[..., 2] *= 0.97
        a *= VIG
        # red edge flash on lies
        for L in LIES:
            k = (t - L) / 0.5
            if 0 <= k <= 1:
                f = (1 - k) * 0.35
                red = np.array([0.95, 0.12, 0.1])
                a = a * (1 - EDGE * f) + red * EDGE * f
        # montage pulse
        if 14.4 <= t < 17.9:
            f = 0.18 * (0.5 + 0.5 * np.sin(t * 2 * np.pi * 2.5))
            a = a * (1 - EDGE * f) + np.array([0.9, 0.1, 0.1]) * EDGE * f
    # grain
    a += rng.normal(0, 0.018, (H, W, 1)).astype(np.float32)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DST, "v_%04d.png" % (i + 1)))
print("done", len(files))
