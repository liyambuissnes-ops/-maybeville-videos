"""Check render: head close-up matching the user's tinyplanetlab screenshots (refs/user_*.png).
blender -b --factory-startup -P checks/head_closeup.py [-- EXPR]"""
import sys, os, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
ex = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'neutral'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=1200, h=640)
RU.world('#e9d6b4', 0.18)
wl = bpy.data.meshes.new('wall'); wl.from_pydata([(-4, 1.0, 0), (4, 1.0, 0), (4, 1.0, 3), (-4, 1.0, 3)], [], [(0, 1, 2, 3)])
wo = bpy.data.objects.new('wall', wl); bpy.context.scene.collection.objects.link(wo); wl.materials.append(MT.solid('#ecd99a', 0.9))
cast = [
    dict(name='mom', kind='woman', hair='short', hair_col='#5a3220', outfit='turtleneck', colors=dict(top='#e0673a', bottom='#3f4f66'), loc=(-0.6, 0, 0)),
    dict(name='boy', kind='kid', hair='bowl', hair_col='#5a2614', outfit='sweater', colors=dict(top='#8fc23a', bottom='#3f4f66'), loc=(0.05, -0.2, 0.55)),
    dict(name='bday', kind='kid', hair='bowl', hair_col='#4a1a0e', outfit='tshirt', colors=dict(top='#d8231c', print='none', bottom='#3f4f66'), loc=(0.62, -0.2, 0.55)),
]
for c in cast:
    p = PP.build_person(expr=ex, **c); PO.relax(p)
RU.area('sun', (-1.8, -2.0, 3.0), (0, 0, 1.4), 170, 1.0, (1.0, 0.88, 0.72))
RU.area('fill', (2.0, -2.5, 1.6), (0, 0, 1.4), 45, 3.0, (1.0, 0.94, 0.86))
RU.camera((0.0, -2.3, 1.5), (0.0, 0, 1.45), lens=50)
t1 = time.time()
RU.render(os.path.join(LIB, 'out', 'head_closeup.png'))
print('BUILD %.1fs RENDER %.1fs' % (t1 - T0, time.time() - t1))
