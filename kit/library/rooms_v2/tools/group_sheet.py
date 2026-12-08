"""One contact sheet per room group: each row = [ref 1, ref 2, our default still, our 2nd variant].
blender -b --factory-startup -P tools/group_sheet.py -- <group|all>   -> sheets/<group>.jpg"""
import bpy, sys, os, numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import registry as REG
TW = 180; TH = 320; PAD = 4
REFDIRS = [os.path.join(HERE, 'refs'), os.path.join(os.path.dirname(HERE), 'refs'), os.path.join(os.environ.get('TEMP', ''), 'rec')]


def find_ref(stem):
    for d in REFDIRS:
        for ext in ('.jpg', '.png'):
            p = os.path.join(d, stem + ext)
            if os.path.exists(p):
                return p
    return None


def tile(path):
    t = np.zeros((TH, TW, 4), np.float32); t[..., 3] = 1; t[..., :3] = 0.12
    if not path or not os.path.exists(path):
        return t
    im = bpy.data.images.load(path); w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    s = min(w / TW, h / TH); cw, ch = TW * s, TH * s; x0, y0 = (w - cw) / 2, (h - ch) / 2   # centre-crop to 9:16
    ys = (y0 + np.arange(TH) * ch / TH).astype(int); xs = (x0 + np.arange(TW) * cw / TW).astype(int)
    t = px[ys][:, xs]; bpy.data.images.remove(im); return t


def sheet(group):
    rows = [r for r in REG.ROOMS if r[2] == group]
    S = np.ones((len(rows) * (TH + PAD) + PAD, 4 * (TW + PAD) + PAD + 6, 4), np.float32) * 0.06; S[..., 3] = 1
    for i, (n, key, g, mod, var, refs, title) in enumerate(rows):
        cells = [find_ref(refs[0]) if refs else None, find_ref(refs[1]) if len(refs) > 1 else None]
        for v in var[:2]:
            cells.append(os.path.join(HERE, 'stills', '%02d_%s_%s.png' % (n, key, v)))
        y = (len(rows) - 1 - i) * (TH + PAD) + PAD
        for c, p in enumerate(cells[:4]):
            x = PAD + c * (TW + PAD) + (6 if c >= 2 else 0)
            S[y:y + TH, x:x + TW] = tile(p)
        S[y:y + TH, PAD + 2 * (TW + PAD):PAD + 2 * (TW + PAD) + 3, :3] = (0.9, 0.7, 0.3)   # divider: refs | ours
    os.makedirs(os.path.join(HERE, 'sheets'), exist_ok=True)
    out = os.path.join(HERE, 'sheets', group + '.jpg')
    o = bpy.data.images.new('s', S.shape[1], S.shape[0]); o.pixels = S.ravel(); o.filepath_raw = out; o.file_format = 'JPEG'; o.save()
    print('SHEET', out)


arg = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'all'
for g in (REG.GROUPS if arg == 'all' else (arg,)):
    sheet(g)
