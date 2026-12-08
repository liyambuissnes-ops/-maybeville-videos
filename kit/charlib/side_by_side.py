"""Put images side by side at the same height (Blender only, no PIL).
blender -b --factory-startup -P side_by_side.py -- OUT.png H img1 img2 ..."""
import sys, bpy, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
out, H, paths = a[0], int(a[1]), a[2:]
cols = []
for p in paths:
    im = bpy.data.images.load(p)
    w, h = im.size
    W = round(w * H / h)
    im.scale(W, H)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
    px[..., 3] = 1
    cols.append(px)
    cols.append(np.ones((H, 12, 4), np.float32))
img = np.concatenate(cols[:-1], axis=1)
o = bpy.data.images.new('sbs', img.shape[1], H, alpha=False)
o.pixels.foreach_set(img.ravel())
o.filepath_raw = out; o.file_format = 'PNG'; o.save()
print('SAVED', out, img.shape)
