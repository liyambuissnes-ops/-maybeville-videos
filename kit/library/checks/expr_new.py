"""Dec 8: the new expressions on one head, tiled into a grid with name labels.
blender -b --factory-startup -P checks/expr_new.py -- OUT.png [kid|dad|mom]"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.join(LIB, 'out', a[0] if a else 'expr_new.png')
WHO = a[1] if len(a) > 1 else 'kid'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, faces as F
RU.setup(samples=24, w=360, h=360)
RU.world('#d8c6a4', 0.35)
NAMES = ['smile', 'smirk', 'confused', 'annoyed', 'scared', 'scream', 'disgusted', 'embarrassed', 'shy', 'blush',
         'proud', 'love', 'yawn', 'pout', 'determined']
if WHO == 'dad':
    p = PP.build_person('dad', 'man', 'short', 'tartan_shirt', colors=dict(bottom='#3d5578'), beard='hair', expr='neutral')
elif WHO == 'mom':
    p = PP.build_person('mom', 'woman', 'bob', 'turtleneck', colors=dict(top='#e3c16f', bottom='#4d5d73'), hair_col='#6b3f26', expr='neutral')
else:
    p = PP.build_person('kid', 'kid', 'pigtails', 'tshirt', colors=dict(top='#d9453a', print='none', bottom='#4d6fa8'), hair_col='#5a3220', expr='neutral')
bpy.context.view_layer.update()
v = p.head.matrix_world.translation.copy()
RU.area('key', (v.x - 1.2, -2.0, v.z + 1.0), v, 160, 1.2, (1.0, 0.82, 0.62))
RU.area('fill', (v.x + 1.6, -2.0, v.z), v, 60, 2.5, (1.0, 0.92, 0.84))
c = RU.camera((v.x, -3.0, v.z + 0.02), (v.x, 0, v.z - 0.03), lens=50); c.data.type = 'ORTHO'; c.data.ortho_scale = 0.4 if WHO != 'kid' else 0.36
tiles = []
for ex in NAMES:
    F.set_expr(p.face, ex)
    fp = os.path.join(LIB, 'out', 'expr', 'new_' + ex + '.png'); RU.render(fp)
    im = bpy.data.images.load(fp); w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4); bpy.data.images.remove(im)
    tiles.append(px)
cols = 5; rows = (len(tiles) + cols - 1) // cols
h, w = tiles[0].shape[:2]
grid = np.ones((rows * h, cols * w, 4), dtype=np.float32)
for i, t in enumerate(tiles):
    r, c_ = divmod(i, cols)
    grid[(rows - 1 - r) * h:(rows - r) * h, c_ * w:(c_ + 1) * w] = t
img = bpy.data.images.new('grid', cols * w, rows * h, alpha=True)
img.pixels.foreach_set(grid.ravel()); img.filepath_raw = OUT; img.file_format = 'PNG'; img.save()
print('GRID', OUT, ' '.join(NAMES))
