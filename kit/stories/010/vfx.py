"""010 VFX + colour story on the joined frames (run in Blender after join_shots, then re-run finish_clip).
Colour: day 0 cold screen-blue, each section warmer, section 7 the blue creeps back as the screens return.
FX: white flash + RGB-split glitch when AI dies (global 48-53), flicker + flash when the big screen returns (728-761).
Frames in VIDEO/frames are hard links: each graded frame is written to a new file, so the shot folders keep the raw.
run: blender -b --factory-startup -P kit/stories/010/vfx.py -- kit/stories/010/frames"""
import bpy, os, sys, numpy as np
d = sys.argv[sys.argv.index('--') + 1]
COOL = np.array((0.88, 0.97, 1.12)); WARM = np.array((1.06, 1.0, 0.9))
TINT = {1: COOL, 2: np.array((0.94, 0.99, 1.06)), 3: np.array((1.0, 1.0, 0.98)), 4: np.array((1.04, 1.0, 0.94)),
        5: np.array((1.07, 1.0, 0.88)), 6: np.array((1.05, 0.98, 0.9)), 7: WARM}
FX = {
      728: ('flash', 0.12), 736: ('flash', 0.12), 752: ('flash', 0.2), 754: ('dark', 0.25),
      758: ('flash', 0.5), 759: ('flash', 0.3), 760: ('flash', 0.15), 761: ('flash', 0.06)}
# the emergency alert card everyone gets when AI dies (pops in at 50, holds, fades by 116)
ALERT = r'C:\Users\sisso\maybeville-videos\kit\library\cache\screens\alert_billboard_817aefa110ab.png'
_a = bpy.data.images.load(ALERT); aw, ah = _a.size
_ap = np.empty(aw * ah * 4, dtype=np.float32); _a.pixels.foreach_get(_ap)
card = _ap.reshape(ah, aw, 4)[..., :3].reshape(ah // 2, 2, aw // 2, 2, 3).mean(axis=(1, 3))     # 450 x 210
ch_, cw_ = card.shape[:2]; yy, xx = np.mgrid[0:ch_, 0:cw_]; rr = 16
cx_ = np.clip(np.maximum(rr - xx, xx - (cw_ - 1 - rr)), 0, None); cy_ = np.clip(np.maximum(rr - yy, yy - (ch_ - 1 - rr)), 0, None)
mask = np.clip(rr + 0.5 - np.sqrt(cx_ ** 2 + cy_ ** 2), 0, 1)[..., None]


def alert(px, f, h, w):
    if f < 50 or f > 116:
        return
    t = (f - 50) / 6.0
    k = 1 if t >= 1 else 1 - (1 - t) ** 3 * np.cos(t * 2.2)          # drop in with a small overshoot
    op = 1.0 if f <= 108 else max(0.0, 1 - (f - 108) / 8.0)
    y_end = h - 300 - ch_; y0 = int(h + 10 + (y_end - h - 10) * k); x0 = (w - cw_) // 2     # pixel rows run bottom-up: drops from the top
    px[..., :3] *= 1 - 0.18 * op                                        # the street dims a bit behind it
    ys, ye = max(0, y0 - 6), min(h, y0 - 6 + ch_)                       # soft shadow (below)
    if ye > ys:
        px[ys:ye, x0 + 4:x0 + 4 + cw_, :3] *= 1 - 0.35 * op * mask[ys - y0 + 6:ye - y0 + 6]
    ys, ye = max(0, y0), min(h, y0 + ch_)
    if ye > ys:
        a = mask[ys - y0:ye - y0] * op
        reg = px[ys:ye, x0:x0 + cw_, :3]; reg[:] = reg * (1 - a) + card[ys - y0:ye - y0] * a


names = sorted(x for x in os.listdir(d) if x.startswith('f_') and x.endswith('.png')); n = len(names)
for nm in names:
    f = int(nm[2:6])
    p = os.path.join(d, 'f_%04d.png' % f)
    im = bpy.data.images.load(p); w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    sec = min(7, (f - 1) // 120 + 1)
    tint = TINT[sec]
    if sec == 7:                                    # blue creeps back as the screens come on
        a = np.clip((f - 726) / 60.0, 0, 1); tint = WARM * (1 - a) + COOL * a
    if sec == 1 and f > 53:                         # after the freeze: the blue drains out
        a = np.clip((f - 53) / 50.0, 0, 1); tint = COOL * (1 - a) + TINT[2] * a
    rgb = px[..., :3]; rgb *= tint
    kind, a = FX.get(f, (None, 0))
    if kind == 'flash':
        rgb[:] = rgb * (1 - a) + a
    elif kind == 'dark':
        rgb[:] = rgb * (1 - a)
    elif kind == 'glitch':
        s = int(10 * a + 4)
        rgb[..., 0] = np.roll(rgb[..., 0], s, axis=1); rgb[..., 2] = np.roll(rgb[..., 2], -s, axis=1)
        for k in range(6):
            y0 = (f * 97 + k * 151) % (h - 30); hh = 8 + (k * 13) % 22
            px[y0:y0 + hh, :, :3] = np.roll(px[y0:y0 + hh, :, :3], (k % 2 * 2 - 1) * (20 + k * 9), axis=1)
        rgb[:] = rgb * (1 - a * 0.4) + a * 0.4
    alert(px, f, h, w)
    np.clip(px, 0, 1, out=px)
    im.pixels.foreach_set(px.ravel())
    out = p + '.tmp.png'; im.filepath_raw = out; im.file_format = 'PNG'; im.save()
    bpy.data.images.remove(im)
    os.remove(p); os.rename(out, p)
print('VFX done', n)
