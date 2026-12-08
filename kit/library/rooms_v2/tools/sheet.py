"""Contact sheet with labels. blender -b --factory-startup -P sheet.py -- OUT.jpg COLS TILE_W img1 img2 ...  (labels = file stem)"""
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
out, cols, tw = a[0], int(a[1]), int(a[2]); files = a[3:]
th = int(tw * 16 / 9)
tiles = []
for f in files:
    im = bpy.data.images.load(f); w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    ys = (np.arange(th) * h / th).astype(int); xs = (np.arange(tw) * w / tw).astype(int)
    tiles.append(px[ys][:, xs]); bpy.data.images.remove(im)
rows = (len(tiles) + cols - 1) // cols
S = np.ones((rows * (th + 4), cols * (tw + 4), 4), np.float32) * 0.1; S[..., 3] = 1
for i, t in enumerate(tiles):
    r, c = divmod(i, cols); y0 = (rows - 1 - r) * (th + 4); S[y0:y0 + th, c * (tw + 4):c * (tw + 4) + tw] = t
o = bpy.data.images.new('s', S.shape[1], S.shape[0]); o.pixels = S.ravel(); o.filepath_raw = out; o.file_format = 'JPEG'; o.save()
print('SHEET', out, S.shape[1], S.shape[0])
