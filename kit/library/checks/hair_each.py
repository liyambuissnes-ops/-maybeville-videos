"""Every hair style on its own head (heads only), one image each: out/hair_each/<style>.png"""
import sys, os, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP
RU.setup(samples=int(os.environ.get('SAMPLES', '24')), w=500, h=500)
RU.world('#d8c6a4', 0.35)
SET = [('short', 'man', '#2a1a10'), ('bob', 'woman', '#2a1a12'), ('bowl', 'kid', '#3e1a0e'), ('pigtails', 'kid', '#5a2a18'),
       ('receding', 'grandpa', '#e2ded6'), ('long', 'woman', '#5a3a26'), ('buzz', 'man', '#2a1d16'), ('curly', 'teen', '#22160e'),
       ('ponytail', 'teen', '#4a2a1a'), ('bald_fringe', 'grandpa', '#8c877e'), ('bun', 'grandma', '#cfcac2'), ('baby', 'baby', '#8a5a3a')]
heads = []
for i, (h, k, col) in enumerate(SET):
    p = PP.build_person('p%d' % i, k, h, 'tshirt', colors=dict(print='none', top='#7f8a9a'), hair_col=col, expr='soft', loc=(i * 1.0, 0, 0))
    bpy.context.view_layer.update(); heads.append((h, p.head.matrix_world.translation.copy()))
os.makedirs(os.path.join(LIB, 'out', 'hair_each'), exist_ok=True)
for h, v in heads:
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
        bpy.data.objects.remove(o)
    RU.area('key', (v.x - 1.2, -2.0, v.z + 1.0), v, 160, 1.2, (1.0, 0.86, 0.7))
    RU.area('fill', (v.x + 1.6, -2.0, v.z), v, 60, 2.5, (1.0, 0.92, 0.84))
    sc = 0.5 if h in ('long', 'bob') else 0.38
    c = RU.camera((v.x + 0.45, -2.6, v.z + 0.02), (v.x, 0, v.z - (0.08 if h == 'long' else 0.03)), lens=50); c.data.type = 'ORTHO'; c.data.ortho_scale = sc
    RU.render(os.path.join(LIB, 'out', 'hair_each', h + '.png'))
