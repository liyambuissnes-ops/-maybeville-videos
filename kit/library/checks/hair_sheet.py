"""All hair styles on the new heads (heads only), one grid.  blender -b --factory-startup -P checks/hair_sheet.py"""
import sys, os, time, math
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, mats as MT
RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=1600, h=820)
RU.world('#d8c6a4', 0.35)
SET = [('short', 'man', '#3e2a1e'), ('buzz', 'man', '#2a1d16'), ('receding', 'grandpa', '#dcd8d0'), ('bald_fringe', 'grandpa', '#cfcac2'),
       ('bowl', 'kid', '#6a321e'), ('bob', 'woman', '#5a2e1c'), ('bun', 'grandma', '#cfcac2'), ('pigtails', 'kid', '#5a2a18'),
       ('ponytail', 'teen', '#4a2a1a'), ('curly', 'teen', '#2a1d16'), ('long', 'woman', '#6a3a22'), ('baby', 'baby', '#8a5a3a')]
if os.environ.get('HAIRSET') == 'new':
    NEW = [('side_swept', 'teen', '#3e2a1e'), ('spiky', 'kid', '#2a1d16'), ('perm', 'grandma', '#cfcac2'), ('braids', 'kid', '#4a2414'),
           ('afro', 'woman', '#1e1410'), ('afro_puffs', 'kid', '#24170f')]
    SET = NEW + NEW
COLS = 6
heads = []
for i, (h, k, col) in enumerate(SET):
    p = PP.build_person('h%d' % i, k, h, 'tshirt', colors=dict(print='none', tie='#e8b23a'), hair_col=col, expr='soft', loc=(i * 0.7, 0, 0), yaw_deg=(140 if i >= 6 and os.environ.get('HAIRSET') == 'new' else 0))
    keep = {p.head.name} | {o.name for o in p.parts if o.parent == p.head}
    for o in [p.body] + [o for o in p.parts if o.name not in keep] + [o for o in bpy.data.objects if o.name.startswith('h%d_' % i) and o.type == 'MESH' and o.name not in keep]:
        o.hide_render = True
    bpy.context.view_layer.update()
    hc = p.head.matrix_world.translation.copy()
    # move each head into a grid slot
    gx, gz = (i % COLS) * 0.42, -(i // COLS) * 0.5
    off = (gx - hc.x, -hc.y, gz + 2.0 - hc.z)
    p.arm.location = (p.arm.location.x + off[0], p.arm.location.y + off[1], p.arm.location.z + off[2])
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = h; cu.size = 0.05; cu.align_x = 'CENTER'
    t = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(t); cu.materials.append(MT.solid('#2b2b2b', 0.6))
    t.location = (gx, -0.2, gz + 2.0 - 0.21); t.rotation_euler = (math.radians(90), 0, 0)
cx, cz = (COLS - 1) * 0.42 / 2, 2.0 - 0.25
RU.area('key', (cx - 1.5, -3, cz + 1.5), (cx, 0, cz), 450, 2.0, (1.0, 0.86, 0.7))
RU.area('fill', (cx + 2, -3, cz), (cx, 0, cz), 160, 3.0, (1.0, 0.92, 0.84))
c = RU.camera((cx, -5, cz), (cx, 0, cz), lens=50); c.data.type = 'ORTHO'; c.data.ortho_scale = 2.75
RU.render(os.path.join(LIB, 'out', 'hair_sheet_new.png' if os.environ.get('HAIRSET') == 'new' else 'hair_sheet.png'))
print('DONE %.1fs' % (time.time() - T0))
