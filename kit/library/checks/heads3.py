"""dad / mom / kid heads, front + 3/4, for face checks.  blender -b --factory-startup -P checks/heads3.py -- OUT.png"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO
RU.setup(samples=24, w=1800, h=700); RU.world('#e9dccb', 0.5)
specs = [('dad', 'man', 'short', 'tartan_shirt', dict(bottom='#3d5578'), 'hair', None, 0.0),
         ('mom', 'woman', 'bob', 'turtleneck', dict(top='#e3c16f', bottom='#4d5d73'), None, '#6b3f26', 0.0),
         ('kid', 'kid', 'pigtails', 'tshirt', dict(top='#d9453a', print='star', print_col='#fbf6ea', bottom='#4d6fa8'), None, '#5a3220', 0.55)]
i = 0
for n, k, h, o, c, b, hc, lift in specs:
    for yaw in (0, 30):
        kw = dict(hair_col=hc) if hc else {}
        p = PP.build_person('%s%d' % (n, yaw), k, h, o, colors=c, beard=b, expr='smile', loc=(i * 0.42 - 1.05, 0, lift), yaw_deg=yaw, **kw)
        PO.relax(p); i += 1
PO.upd()
RU.area('key', (-2, -3, 3), (0, 0, 1.6), 700, 3); RU.area('fill', (2.5, -2, 1.8), (0, 0, 1.6), 250, 3)
RU.camera((0, -3.2, 1.62), (0, 0, 1.58), lens=50)
RU.render(os.path.join(LIB, 'out', a[0] if a else 'heads3.png'))
