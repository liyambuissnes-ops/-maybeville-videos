"""combine images into a grid (Blender only).  blender -b -P checks/grid.py -- OUT.png COLS CELL_W img1 img2 ..."""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
out, cols, cw, paths = a[0], int(a[1]), int(a[2]), a[3:]
cells = []
for p in paths:
    im = bpy.data.images.load(p); w, h = im.size; ch = round(h * cw / w); im.scale(cw, ch)
    cells.append(np.array(im.pixels[:], np.float32).reshape(ch, cw, 4))
ch = max(c.shape[0] for c in cells); rows = (len(cells) + cols - 1) // cols
G = np.ones((rows * ch, cols * cw, 4), np.float32)
for i, c in enumerate(cells):
    r = rows - 1 - i // cols; k = i % cols
    G[r * ch:r * ch + c.shape[0], k * cw:(k + 1) * cw] = c
o = bpy.data.images.new('g', G.shape[1], G.shape[0]); o.pixels.foreach_set(G.ravel()); o.filepath_raw = out; o.file_format = 'PNG'; o.save()
print('SAVED', out, G.shape)
