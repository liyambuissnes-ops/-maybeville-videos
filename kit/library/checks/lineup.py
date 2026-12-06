"""Check render: lineup of all 8 body kinds with varied hair / clothes / faces.
blender -b --factory-startup -P checks/lineup.py"""
import sys, os, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=1600, h=760)
RU.world('#8a735e', 0.2)
floor = bpy.data.meshes.new('floor'); floor.from_pydata([(-6, -6, 0), (12, -6, 0), (12, 3, 0), (-6, 3, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new('floor', floor); bpy.context.scene.collection.objects.link(fo); floor.materials.append(MT.planks())
wall = bpy.data.meshes.new('wall'); wall.from_pydata([(-6, 1.6, 0), (12, 1.6, 0), (12, 1.6, 4), (-6, 1.6, 4)], [], [(0, 1, 2, 3)])
wo = bpy.data.objects.new('wall', wall); bpy.context.scene.collection.objects.link(wo); wall.materials.append(MT.solid('#e9d8b8', 0.9))

CAST = [
    dict(name='grandpa', kind='grandpa', hair='short', hair_col='#dcd8d0', outfit='sweater', colors=dict(top='#5f8a5a', bottom='#6b6258', shoe='#5b3b28'), expr='soft'),
    dict(name='grandma', kind='grandma', hair='bun', hair_col='#cfcac2', outfit='cardigan', colors=dict(top='#b0584a', bottom='#5f5a6e'), expr='smile'),
    dict(name='dad', kind='man', hair='short', hair_col='#2e1c12', outfit='sweater', colors=dict(top='#5a2f9a', bottom='#2c3e66', shoe='#f2efe8', sole='#f2efe8'), expr='soft'),
    dict(name='mom', kind='woman', hair='bob', hair_col='#3e1e12', outfit='sweater', colors=dict(top='#8a4fb0', bottom='#7f858c', shoe='#f2efe8', sole='#f2efe8', collar='#8a4fb0'), expr='smile'),
    dict(name='teen', kind='teen', hair='short', hair_col='#22160e', outfit='hoodie', colors=dict(top='#6f8f6a', bottom='#3f4f66', accent='#5f7d5b'), expr='neutral'),
    dict(name='sister', kind='kid', hair='pigtails', hair_col='#3e1c10', outfit='sweater', colors=dict(top='#c8261e', print='star', print_col='#f4efe6', bottom='#9aa6b8', shoe='#e8b23a', sole='#e8b23a', collar='#c8261e', tie='#e8b23a'), expr='grin'),
    dict(name='boy', kind='kid', hair='bowl', hair_col='#341810', outfit='sweater', colors=dict(top='#c8261e', bottom='#2a3550', shoe='#f2efe8', sole='#f2efe8'), expr='smile'),
    dict(name='toddler', kind='toddler', hair='bowl', hair_col='#4a2616', outfit='overalls', colors=dict(top='#f2d16b', bottom='#6d8fc4'), expr='joy'),
    dict(name='baby', kind='baby', hair='baby', hair_col='#8a5a3a', outfit='onesie', colors=dict(pj1='#f6efe2', pj2='#e9b0a6'), expr='soft'),
]
x = 0.0
xs = []
for i, c in enumerate(CAST):
    w = {'grandpa': .62, 'grandma': .6, 'man': .64, 'woman': .58, 'teen': .55, 'kid': .45, 'toddler': .38, 'baby': .3}[c['kind']]
    x += w / 2
    p = PP.build_person(loc=(x, 0, 0), yaw_deg=float(os.environ.get("YAW", "0")), **c)
    PO.relax(p)
    if c['kind'] == 'grandpa':
        PO.addr(p, 'spine_02', x=6); PO.addr(p, 'spine_03', x=6); PO.addr(p, 'neck_01', x=-8)
    xs.append(x); x += w / 2 + 0.12
mid = (xs[0] + xs[-1]) / 2
RU.area('key', (mid - 2.5, -4.5, 4.0), (mid, 0, 0.8), 380, 4.0, (1.0, 0.88, 0.74))
RU.area('fill', (mid + 3.5, -3.5, 2.0), (mid, 0, 0.8), 150, 4.0, (0.95, 0.9, 0.85))
RU.area('rim', (mid, 1.3, 3.0), (mid, 0, 0.8), 120, 3.0, (1.0, 0.8, 0.6))
RU.camera((mid, -8.2, 1.0), (mid, 0, 0.9), lens=50)
if os.environ.get('SAVEBLEND'):
    bpy.context.scene.name = 'People'; bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'], copy=True, compress=True); print('SAVED_BLEND people'); raise SystemExit
t1 = time.time()
RU.render(os.path.join(LIB, 'out', os.environ.get('OUT', 'lineup.png')))
print('BUILD %.1fs RENDER %.1fs' % (t1 - T0, time.time() - t1))
