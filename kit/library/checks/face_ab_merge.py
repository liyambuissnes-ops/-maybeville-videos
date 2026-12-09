"""Dec 9: merge out/faces_ab/<who>_old.png + <who>_new.png into one before/after sheet: each old row sits directly
above its new row (same expressions, same order). blender -b --factory-startup -P checks/face_ab_merge.py -- dad mom kid"""
import sys, os
import bpy
import numpy as np
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(LIB, 'out', 'faces_ab')
TILE_H = 240


def load(p):
    im = bpy.data.images.load(p); w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]; bpy.data.images.remove(im)
    return a                                                        # top row first


for who in sys.argv[sys.argv.index('--') + 1:]:
    old, new = load(os.path.join(D, who + '_old.png')), load(os.path.join(D, who + '_new.png'))
    rows = old.shape[0] // TILE_H
    w = max(old.shape[1], new.shape[1]); gap = 10
    out = []
    for r in range(rows):
        o = old[r * TILE_H:(r + 1) * TILE_H]; n = new[r * TILE_H:(r + 1) * TILE_H]
        for blk, tint in ((o, (0.55, 0.25, 0.22)), (n, (0.22, 0.45, 0.28))):
            b = np.ones((TILE_H, w, 4), np.float32) * 0.85; b[:, :blk.shape[1]] = blk
            b[:, :6, :3] = tint                                     # red bar = old, green bar = new
            out.append(b)
        sep = np.ones((gap, w, 4), np.float32) * 0.15; sep[..., 3] = 1; out.append(sep)
    sheet = np.concatenate(out, 0)[::-1]
    img = bpy.data.images.new('ab', sheet.shape[1], sheet.shape[0], alpha=True)
    img.pixels.foreach_set(sheet.ravel()); img.filepath_raw = os.path.join(D, 'faces_before_after_%s.png' % who)
    img.file_format = 'PNG'; img.save()
    print('MERGED', who, sheet.shape[1], sheet.shape[0])
