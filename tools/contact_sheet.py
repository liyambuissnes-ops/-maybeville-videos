"""Contact sheet from rendered frames (Blender only, no PIL): a grid of frames, a thin red line at the frame centre.
Run:  blender -b --factory-startup -P tools/contact_sheet.py -- FRAMES_DIR OUT.png f1,f2,... [cols] [scale]"""
import sys, os
import bpy, numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
FR, OUT, frames = os.path.abspath(a[0]), a[1], [int(x) for x in a[2].split(',')]
cols = int(a[3]) if len(a) > 3 else 5
sc_ = float(a[4]) if len(a) > 4 else 0.5
tiles = []
for f in frames:
    p = os.path.join(FR, 'f_%04d.png' % f) if os.path.isdir(FR) else FR
    im = bpy.data.images.load(p); w, h = im.size
    px = np.array(im.pixels[:]).reshape(h, w, 4)
    tw, th = int(w * sc_), int(h * sc_)
    t = px[(np.arange(th) / sc_).astype(int)][:, (np.arange(tw) / sc_).astype(int)].copy()
    t[:, tw // 2, :3] = (1, 0.2, 0.2)                                  # centre line
    t[:3, :, :3] = 0; t[-3:, :, :3] = 0; t[:, :3, :3] = 0; t[:, -3:, :3] = 0   # borders
    for b in range(f // 10 + 1):
        t[th - 14:th - 6, 6 + b * 4:8 + b * 4, :3] = 1
    tiles.append(t)
    bpy.data.images.remove(im)
th, tw = tiles[0].shape[:2]
rows = (len(tiles) + cols - 1) // cols
sheet = np.zeros((rows * th, cols * tw, 4)); sheet[..., 3] = 1
for i, t in enumerate(tiles):
    r, c = divmod(i, cols); rr = rows - 1 - r                          # Blender images start at the bottom
    sheet[rr * th:(rr + 1) * th, c * tw:(c + 1) * tw] = t
img = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0]); img.pixels = sheet.ravel()
img.filepath_raw = os.path.abspath(OUT); img.file_format = 'PNG'; img.save()
print('SHEET', OUT, len(tiles), 'frames')
