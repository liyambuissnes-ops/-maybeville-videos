"""Check render: all face expressions on round heads (one grid).
blender -b --factory-startup -P checks/face_sheet.py"""
import sys, os, math, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, faces as F, hair as HR, mats as MT

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=1600, h=900)
RU.world('#e9dcc4', 0.9)
sc = bpy.context.scene
NAMES = ['neutral', 'soft', 'smile', 'grin', 'laugh', 'laugh_closed', 'joy', 'sad', 'teary', 'cry', 'surprised', 'worried',
         'angry', 'sleepy', 'eyes_closed', 'whistle', 'wink', 'talk_a']
COLS = 6; r = 0.2; gap = 0.56
base_kid = F.paint_base('#eab08c', freckles=False)
base_dad = F.paint_base('#e2a47f', beard='#5a3a26')
tm = MT.solid('#2b2b2b', 0.5)
for i, ex in enumerate(NAMES):
    cx = (i % COLS - (COLS - 1) / 2) * gap; cz = -(i // COLS) * 0.66
    dad = i % 2 == 1
    m, face = F.face_material('f_' + ex, base_dad if dad else base_kid)
    F.set_expr(face, ex)
    me = HR.sphere_uv_mesh('h_' + ex, 1.0, 64, 40); me.materials.append(m)
    h = bpy.data.objects.new('h_' + ex, me); sc.collection.objects.link(h)
    h.location = (cx, 0, cz); h.scale = (r * 0.88, r * 0.93, r * 1.07)
    for o in HR.build('short' if dad else 'bob', 'h' + ex, 1.0, '#3b2a20' if dad else '#3a2418'):
        sc.collection.objects.link(o); o.parent = h
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = ex; cu.size = 0.07; cu.align_x = 'CENTER'
    t = bpy.data.objects.new('t', cu); sc.collection.objects.link(t); cu.materials.append(tm)
    t.location = (cx, -0.25, cz - 0.3); t.rotation_euler = (math.radians(90), 0, 0)
RU.area('key', (-1.5, -3.5, 2.5), (0, 0, -0.5), 600, 3.0, (1, 0.9, 0.8))
RU.area('fill', (2.0, -3.0, 0.5), (0, 0, -0.5), 300, 3.0)
c = RU.camera((0, -6.0, -0.62), (0, 0, -0.66), lens=50)
c.data.type = 'ORTHO'; c.data.ortho_scale = 3.6
t1 = time.time()
RU.render(os.path.join(LIB, 'out', 'face_sheet.png'))
print('BUILD %.1fs RENDER %.1fs' % (t1 - T0, time.time() - t1))
