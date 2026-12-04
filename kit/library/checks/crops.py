"""crop regions from several images to one row of equal-height tiles.
blender -b -P checks/crops.py -- OUT.png H path:x0:y0:x1:y1 ...   (pixel coords from the TOP-left)"""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
out, H = a[0], int(a[1]); tiles = []
for spec in a[2:]:
    p, x0, y0, x1, y1 = spec.rsplit(':', 4); x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
    im = bpy.data.images.load(p); w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1]          # top-down
    c = np.ascontiguousarray(px[y0:y1, x0:x1][::-1])
    t = bpy.data.images.new('t', c.shape[1], c.shape[0]); t.pixels.foreach_set(c.ravel())
    W = round(c.shape[1] * H / c.shape[0]); t.scale(W, H)
    tiles.append(np.array(t.pixels[:], np.float32).reshape(H, W, 4)); tiles.append(np.ones((H, 8, 4), np.float32))
G = np.concatenate(tiles[:-1], axis=1)
o = bpy.data.images.new('o', G.shape[1], H); o.pixels.foreach_set(G.ravel()); o.filepath_raw = out; o.file_format = 'PNG'; o.save(); print('SAVED', G.shape)
