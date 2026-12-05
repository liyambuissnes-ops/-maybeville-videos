"""Close-up check of one outfit (tears, gaps).  blender -b --factory-startup -P checks/wear_close.py -- OUTFIT KIND [YAW] [OUT]"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
a = sys.argv[sys.argv.index('--') + 1:]
outfit, kind = a[0], a[1]; yaw = float(a[2]) if len(a) > 2 else 30; out = a[3] if len(a) > 3 else 'wear_close.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G
from palette import CLOTH
RU.setup(samples=24, w=900, h=900)
RU.world('#8a735e', 0.4)
extra = dict(x.split('=') for x in os.environ.get('WEAR', '').split(',') if '=' in x)
p = PP.build_person('w', kind, 'short', outfit, colors=dict(top=CLOTH['warm_red'], bottom=CLOTH['denim'], **extra), yaw_deg=yaw)
PO.relax(p)
if os.environ.get('RAISE'):
    PO.addr(p, 'upperarm_r', x=float(os.environ['RAISE'])); PO.addr(p, 'upperarm_l', z=float(os.environ['RAISE']) * 0.6)
h = p.J['NT'].z
RU.area('key', (-2, -3, 3), (0, 0, h * 0.7), 500, 3)
RU.area('fill', (2.5, -2, 1.5), (0, 0, h * 0.7), 200, 3)
Z = os.environ.get('ZOOM')
if Z:
    import mathutils; t_ = mathutils.Vector(eval(Z)); RU.camera(tuple(t_ + mathutils.Vector((0.15, -0.45, 0.05))), tuple(t_), lens=50)
else:
    RU.camera((0, -h * 2.4, h * 0.75), (0, 0, h * 0.62), lens=50)
RU.render(os.path.join(LIB, 'out', out))
