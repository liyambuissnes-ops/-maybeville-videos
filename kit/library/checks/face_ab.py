"""Dec 9: every F.EXPR expression on one head, as a labelled grid (one PNG per character + mode).
    blender -b --factory-startup -P checks/face_ab.py -- dad|mom|kid old|new
FACES_LEGACY=1 in the environment (mode old) renders the pre-Dec-9 painted faces. -> out/faces_ab/<who>_<mode>.png"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
WHO = a[0] if a else 'dad'; MODE = a[1] if len(a) > 1 else 'new'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, faces as F
F.LEGACY = (MODE == 'old')
OUT = os.path.join(LIB, 'out', 'faces_ab'); os.makedirs(OUT, exist_ok=True)
SZ = int(os.environ.get('FA_SIZE', '220'))
RU.setup(samples=16, w=SZ, h=int(SZ * 240 / 220))
RU.world('#d8c6a4', 0.35)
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
sc = 0.42 if WHO != 'kid' else 0.38
c = RU.camera((v.x, -3.0, v.z - 0.02), (v.x, 0, v.z - 0.05), lens=50); c.data.type = 'ORTHO'; c.data.ortho_scale = sc
cu = bpy.data.curves.new('lab', 'FONT'); cu.size = sc * 0.075; cu.align_x = 'CENTER'
lab = bpy.data.objects.new('lab', cu); bpy.context.scene.collection.objects.link(lab)
lab.location = (v.x, -1.0, v.z - 0.05 + sc * 0.43); lab.rotation_euler = (1.5708, 0, 0)
lm = bpy.data.materials.new('labm'); lm.use_nodes = True
lm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.05, 0.04, 0.04, 1)
cu.materials.append(lm)
NAMES = os.environ['FA_NAMES'].split(',') if os.environ.get('FA_NAMES') else list(F.EXPR.keys())
tiles = []
for ex in NAMES:
    F.set_expr(p.face, ex)
    cu.body = ex
    fp = os.path.join(OUT, 'tmp_%s_%s.png' % (WHO, MODE)); RU.render(fp)
    im = bpy.data.images.load(fp); w, h = im.size
    tiles.append(np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)); bpy.data.images.remove(im)
cols = int(os.environ.get('FA_COLS', '10')); rows = (len(tiles) + cols - 1) // cols
h, w = tiles[0].shape[:2]
grid = np.ones((rows * h, cols * w, 4), dtype=np.float32) * 0.85; grid[..., 3] = 1
for i, t in enumerate(tiles):
    r, c_ = divmod(i, cols)
    grid[(rows - 1 - r) * h:(rows - r) * h, c_ * w:(c_ + 1) * w] = t
img = bpy.data.images.new('grid', cols * w, rows * h, alpha=True)
img.pixels.foreach_set(grid.ravel()); img.filepath_raw = os.path.join(OUT, '%s_%s%s.png' % (WHO, MODE, os.environ.get('FA_TAG', ''))); img.file_format = 'PNG'; img.save()
print('FACEGRID', WHO, MODE, len(NAMES))
