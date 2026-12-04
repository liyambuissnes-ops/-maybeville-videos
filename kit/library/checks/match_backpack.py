"""Exact-match test: rebuild the user's tinyplanetlab screenshot refs/user_backpack.png (boy with backpack at the front door)
and save it next to the real frame. blender -b --factory-startup -P checks/match_backpack.py"""
import sys, os, math, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector, Matrix
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, props as P

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=540, h=1170)
RU.world('#d9c4a0', 0.35)
R = G.root('set')
G.box(R, 'floor', (6, 6, 0.02), MT.planks('#b98552', '#cf9a62', '#7a5232', 0.14), (0, 0, -0.01))
G.box(R, 'wall', (6, 0.1, 3), MT.solid('#efe2b8', 0.9), (0, 1.3, 1.5))
G.box(R, 'wainscot', (6, 0.03, 1.0), MT.stripes('#f2ead8', '#e6dcc6', None, 12, 'X', 0.15, 'wains'), (1.6, 1.24, 0.5))
P.door('door', (-0.35, 1.18, 0), 0, None, col='#5f9a92', frame='#e9e2d2', window=False)
for i, x in enumerate((-0.62, -0.35, -0.08)):
    G.box(R, 'transom', (0.22, 0.03, 0.42), MT.emission('#d7ecef', 1.2), (x, 1.24, 2.45))
G.box(R, 'transom_frame', (0.95, 0.06, 0.06), MT.solid('#4f8a82', 0.6), (-0.35, 1.22, 2.2))
G.box(R, 'switch', (0.08, 0.02, 0.12), MT.solid('#f6f2e8', 0.5), (0.95, 1.24, 1.25))
rug = G.box(R, 'rug', (1.6, 1.0, 0.01), MT.stripes('#e9dcc4', '#c9573e', None, 7, 'Y', 0.18, 'rug_k'), (-0.2, 0.55, 0.005))
G.box(R, 'rug_band', (1.62, 0.12, 0.012), MT.solid('#2f4f86', 0.9), (-0.2, 0.2, 0.006))
boy = PP.build_person('boy', 'kid', 'bowl', 'turtleneck', colors=dict(top='#c8261e', bottom='#2a3550', shoe='#f2efe8', sole='#f2efe8'),
                      hair_col='#4a1a0e', expr='laugh_closed', loc=(0.15, 0.55, 0), yaw_deg=-8)
PO.relax(boy)
# white collar on the turtleneck like the reel
for p in boy.parts:
    if p.name.endswith('_turtle'):
        p.material_slots[0].material = MT.solid('#f4efe2', 0.7) if p.material_slots else None
        p.data.materials[0] = MT.solid('#f4efe2', 0.7)
# backpack on the back
bpy.context.view_layer.update()
J = boy.J
bp = G.box(None, 'backpack', (0.44, 0.2, 0.5), MT.solid('#2a4fa8', 0.6), (0, 0, 0), bevel=0.06, seg=4)
PP.bone_child(bp, boy.arm, 'spine_02', boy.arm.matrix_world @ Matrix.Translation(Vector((0, J['C'].y + 0.17, J['C'].z - 0.02))))
for sx in (-1, 1):
    st = G.box(None, 'strap', (0.035, 0.02, 0.32), MT.solid('#24479a', 0.6), (0, 0, 0), bevel=0.008)
    PP.bone_child(st, boy.arm, 'spine_03', boy.arm.matrix_world @ Matrix.Translation(Vector((sx * 0.065, J['C'].y - 0.118, J['C'].z + 0.02))))
# hands holding the straps
bpy.context.view_layer.update()
for s, sx in (('l', 1), ('r', -1)):
    PO.hand_to(boy, s, boy.arm.matrix_world @ Vector((sx * 0.075, -0.2, J['C'].z - 0.01)))
    PO.curl(boy, s, 0.6)
RU.area('window_sun', (2.0, -1.0, 2.4), (0.1, 0.6, 1.0), 170, 1.2, (1.0, 0.82, 0.6))
RU.area('fill', (-1.0, -2.5, 1.6), (0.1, 0.6, 0.9), 70, 3.0, (1.0, 0.88, 0.75))
RU.camera((0.3, -1.05, 1.15), (0.1, 0.6, 0.92), lens=28)
t1 = time.time()
out = os.path.join(LIB, 'out', 'match_backpack.png')
RU.render(out)
print('BUILD %.1fs RENDER %.1fs' % (t1 - T0, time.time() - t1))
