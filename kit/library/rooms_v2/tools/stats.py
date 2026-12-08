import bpy, sys, numpy as np
for f in sys.argv[sys.argv.index('--') + 1:]:
    im = bpy.data.images.load(f); a = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]
    print('MEAN', f.split('/')[-1], a.mean().round(3), np.percentile(a.mean(1), [10, 50, 90]).round(3))
