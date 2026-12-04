"""Heads only (no bodies): 4 heads copied from the user's tinyplanetlab screenshots (refs/user2_*.png).
blender -b --factory-startup -P checks/heads_only.py"""
import sys, os, time, math
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, mats as MT

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=1600, h=480)
RU.world('#d8c6a4', 0.35)
cast = [  # name, kind, hair, hair colour, expression
    ('melon_boy', 'kid', 'bowl', '#4a2214', 'neutral'),
    ('mom', 'woman', 'short', '#3b2b22', 'soft'),
    ('cart_kid', 'kid', 'short', '#5a2614', 'soft'),
    ('pack_boy', 'kid', 'short', '#3e1c10', 'smile'),
]
xs = []
for i, (n, k, h, hc, ex) in enumerate(cast):
    p = PP.build_person(n, k, h, 'tshirt', colors=dict(print='none'), hair_col=hc, expr=ex, loc=(i * 0.6, 0, 0))
    keep = {p.head.name} | {o.name for o in p.parts if o.parent == p.head}
    for o in [p.body] + [o for o in p.parts if o.name not in keep]:
        o.hide_render = True
    bpy.context.view_layer.update()
    xs.append(p.head.matrix_world.translation.copy())
for i, v in enumerate(xs):
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT' or o.type == 'CAMERA']:
        bpy.data.objects.remove(o)
    RU.area('key', (v.x - 1.2, -2.0, v.z + 1.0), v, 160, 1.2, (1.0, 0.8, 0.6))
    RU.area('fill', (v.x + 1.6, -2.0, v.z), v, 60, 2.5, (1.0, 0.92, 0.84))
    c = RU.camera((v.x, -3.0, v.z + 0.03), (v.x, 0, v.z - 0.02), lens=50)
    c.data.type = 'ORTHO'; c.data.ortho_scale = 0.33
    bpy.context.scene.render.resolution_x = bpy.context.scene.render.resolution_y = 500
    RU.render(os.path.join(LIB, 'out', 'head_%d.png' % i))
print('DONE %.1fs' % (time.time() - T0))
