"""one nose style close-up (dad + mom + kid).  blender -b --factory-startup -P checks/nose_options.py -- STYLE"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
st = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO
RU.setup(samples=24, w=900, h=360); RU.world('#e9dccb', 0.5)
d = PP.build_person('dad', 'man', 'short', 'tartan_shirt', colors=dict(bottom='#3d5578', nose=st), beard='hair', expr='smile', loc=(-0.36, 0, 0), yaw_deg=12)
m = PP.build_person('mom', 'woman', 'bob', 'turtleneck', colors=dict(top='#e3c16f', bottom='#4d5d73', nose=st), hair_col='#6b3f26', expr='smile', loc=(0.0, 0, 0.06), yaw_deg=0)
k = PP.build_person('kid', 'kid', 'pigtails', 'tshirt', colors=dict(top='#d9453a', print='star', print_col='#fbf6ea', bottom='#4d6fa8', nose=st),
                    hair_col='#5a3220', expr='smile', loc=(0.36, 0, 0.55), yaw_deg=-12)
for p in (d, m, k): PO.relax(p)
PO.upd()
RU.area('key', (-2, -3, 3), (0, 0, 1.6), 700, 3); RU.area('fill', (2.5, -2, 1.8), (0, 0, 1.6), 250, 3)
RU.camera((0, -1.9, 1.66), (0, 0, 1.64), lens=55)
RU.render(os.path.join(LIB, 'out', 'nose_%s.png' % st))
