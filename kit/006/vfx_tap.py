# 006 VFX pass on overlaid frames: punch zooms + gold edge glow on the key taps, white flash out of the hook,
# whoosh blur on cuts, gentle grade, vignette, grain. Usage: python3 vfx_tap.py SRC DST START END
import sys, os
import numpy as np
from PIL import Image
SRC, DST, A, B = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(DST, exist_ok=True)
W, H, FPS = 1080, 1920, 24
BEATS = [(0.08, 0.05), (12.0, 0.035), (23.4, 0.04), (33.25, 0.06)]   # (time, punch strength): hook, bump, Sam's tap, Walt's tap
GOLDGLOW = [(0.08, 0.35), (23.4, 0.3), (33.25, 0.45)]
CUTS = [5.0, 7.5, 10.0, 15.0, 22.5, 30.0]
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.clip(1 - 0.3 * np.clip(d - 0.55, 0, None) ** 1.6, 0.6, 1)[..., None].astype(np.float32)
EDGE = np.clip((d - 0.55) / 0.8, 0, 1)[..., None].astype(np.float32)
GOLD = np.array([1.0, 0.72, 0.2], np.float32)
def zoom(img, s):
    if abs(s - 1) < 1e-3: return img
    w2, h2 = W / s, H / s; x0, y0 = (W - w2) / 2, (H - h2) / 2
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w2, y0 + h2))
for f in range(A, B + 1):
    t = (f - 1) / FPS
    img = Image.open(os.path.join(SRC, "o_%04d.png" % f)).convert("RGB")
    if f <= 2: img.save(os.path.join(DST, "v_%04d.png" % f)); continue        # thumbnail frames untouched
    rng = np.random.default_rng(f)
    end_card = t >= 35.0
    s, blur = 1.0, 0.0
    for bt, st in BEATS:
        k = (t - bt) / 0.45
        if 0 <= k <= 1: s = max(s, 1 + st * (1 - k) ** 2)
    for c in CUTS:
        dt = t - c
        if -0.12 <= dt < 0.12:
            k = 1 - abs(dt) / 0.12; s = max(s, 1 + 0.05 * k); blur = max(blur, k)
    if not end_card: img = zoom(img, s)
    a = np.asarray(img).astype(np.float32)
    if blur > 0:
        acc = a.copy(); n = 1
        for sh in (10, 20, 30, -10, -20):
            acc += np.roll(a, int(sh * blur), axis=1); n += 1
        a = acc / n
    a /= 255.0
    if not end_card:
        a = np.clip((a - 0.5) * 1.05 + 0.5, 0, 1); a *= VIG
        for gt, gs in GOLDGLOW:
            k = (t - gt) / 0.7
            if 0 <= k <= 1:
                g = gs * (1 - k) ** 1.5; a = a * (1 - EDGE * g) + GOLD * EDGE * g
        dt = t - 1.6                                                       # white flash out of the hook
        if 0 <= dt < 0.125: a = a + (1 - a) * (0.85 * (1 - dt / 0.125))
    a += rng.normal(0, 0.014, (H, W, 1)).astype(np.float32)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(DST, "v_%04d.png" % f))
print("vfx done", A, B)
