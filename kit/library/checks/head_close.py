"""Head close-ups of the motion-test dad (beard / face checks): front, 3/4, profile in one strip.
blender -b --factory-startup -P checks/head_close.py -- OUT.png"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0] if a else 'head_close.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO
RU.setup(samples=24, w=1500, h=560)
RU.world('#e9dccb', 0.5)
for i, yaw in enumerate((0, 35, 80)):
    p = PP.build_person('dad%d' % i, 'man', 'short', 'tartan_shirt', colors=dict(bottom='#3d5578'), beard='hair',
                        expr=os.environ.get('EXPR', 'smile'), loc=(i * 0.7 - 0.7, 0, 0), yaw_deg=yaw)
    PO.relax(p)
PO.upd()
h = bpy.data.objects['dad0'].matrix_world @ bpy.data.objects['dad0'].pose.bones['Head'].head
RU.area('key', (-2, -3, 3), (0, 0, h.z), 600, 3); RU.area('fill', (2.5, -2, 1.8), (0, 0, h.z), 250, 3)
RU.camera((0, -2.6, h.z + 0.12), (0, 0, h.z + 0.08), lens=55)
RU.render(os.path.join(LIB, 'out', out))
