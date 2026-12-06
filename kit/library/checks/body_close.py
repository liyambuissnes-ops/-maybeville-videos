"""Rest-pose body check (arm length, hanging arms, wrists): dad, mom, kid side by side, front + side views.
blender -b --factory-startup -P checks/body_close.py -- OUT.png   (env POSE=relax|walk:FRAME)"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0] if a else 'body_close.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, motions as MO
RU.setup(samples=24, w=2400, h=900)
RU.world('#e9dccb', 0.5)
specs = [('dad', 'man', 'short', 'tartan_shirt', dict(bottom='#3d5578'), 'hair'),
         ('mom', 'woman', 'bob', 'turtleneck', dict(top='#e3c16f', bottom='#4d5d73'), None),
         ('kid', 'kid', 'pigtails', 'tshirt', dict(top='#d9453a', print='star', print_col='#fbf6ea', bottom='#4d6fa8'), None)]
for row, yaw in ((0, 0), (1, 90), (2, -90)):
    for i, (n, k, h, o, c, b) in enumerate(specs):
        p = PP.build_person('%s%d' % (n, row), k, h, o, colors=c, beard=b, loc=(i * 0.75 - 0.75 + row * 2.6, 0, 0), yaw_deg=yaw)
        PO.relax(p)
RU.area('key', (-2, -4, 3), (1.3, 0, 1.0), 900, 4); RU.area('fill', (4, -3, 2), (1.3, 0, 1.0), 350, 4)
RU.camera((2.6, -9.5, 1.0), (2.6, 0, 0.85), lens=40)
RU.render(os.path.join(LIB, 'out', out))
