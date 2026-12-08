"""Dec 8 kit scene 'faces': dad, mom and kid close up; every expression in turn (one per 12 frames, name in the
timeline markers). blender -b --factory-startup -P checks/faces_scene.py -- OUT.png"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0] if a else 'faces_scene.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, motions as MO, faces as F
RU.setup(samples=24, w=1080, h=720)
RU.world('#d8c6a4', 0.35)
sc = bpy.context.scene
ppl = [PP.build_person('dad', 'man', 'short', 'tartan_shirt', colors=dict(bottom='#3d5578'), beard='hair', loc=(-0.55, 0, 0)),
       PP.build_person('mom', 'woman', 'bob', 'turtleneck', colors=dict(top='#e3c16f', bottom='#4d5d73'), hair_col='#6b3f26', loc=(0, 0, 0)),
       PP.build_person('kid', 'kid', 'pigtails', 'tshirt', colors=dict(top='#d9453a', print='none', bottom='#4d6fa8'), hair_col='#5a3220', loc=(0.5, 0, 0))]
for p in ppl:
    PO.relax(p)
names = list(F.EXPR.keys())
for i, n in enumerate(names):
    f = 1 + i * 12
    sc.timeline_markers.new(n, frame=f)
    for p in ppl:
        MO.expr(p, f, n)
sc.frame_start, sc.frame_end = 1, len(names) * 12
MO.install_face_handler()
RU.area('key', (-1.2, -2.2, 2.2), (0, 0, 1.2), 300, 2, (1.0, 0.82, 0.62))
RU.area('fill', (1.8, -2.0, 1.4), (0, 0, 1.2), 120, 2.5, (1.0, 0.92, 0.84))
RU.camera((0.0, -2.4, 1.25), (0, 0, 1.15), lens=45)
RU.render(os.path.join(LIB, 'out', out))
