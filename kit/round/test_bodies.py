"""Body check for the Round kit: mom + kid standing in a warm room, one frame.
Run:  blender -b -P test_bodies.py -- OUT.png [EXPR]"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Quaternion
import common as C
from common import mat, srgb, box

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(a[0]) if a else os.path.join(HERE, 'out', 'bodies.png')
EXPR = a[1] if len(a) > 1 else 'softsmile'
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for nm in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try:
        sc.render.engine = nm
        break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y = 540, 960
if hasattr(sc.eevee, 'taa_render_samples'):
    sc.eevee.taa_render_samples = 64
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    pass
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.35, 0.3, 0.25, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6

box('floor', (8, 8, 0.02), mat('floor', srgb('#d9c7a5'), 0.8), (0, 1, -0.01))
box('wall', (8, 0.1, 4), mat('wall', srgb('#d98c5f'), 0.9), (0, 1.6, 2))
box('wains', (8, 0.12, 0.9), mat('wains', srgb('#6b3b2a'), 0.8), (0, 1.55, 0.45))

mom = C.make_round_char('mom', 1.65, skin='#e8b08c', hair='#4a2a1c', top='#7f8f3a', bottom='#506c9a',
                        shoes='#e8e2d8', hair_style='bun', collar='#f2ead8')
kid = C.make_round_char('kid', 1.15, skin='#efc29c', hair='#7a3a1e', top='#7a3a9a', bottom='#7f8a96',
                        shoes='#efe9e0', hair_style='short', head_scale=1.3)
mom.root.location = (-0.32, 0.4, 0); kid.root.location = (0.32, 0.25, 0)
for c, yaw in ((mom, 12), (kid, -8)):
    c.root.rotation_euler = (0, 0, math.radians(yaw))
    for nm, sgn in (('L', 1), ('R', -1)):
        sj, ej, _ = c.arm[nm]
        sj.rotation_quaternion = Quaternion((0, 1, 0), math.radians(8 * sgn))
        ej.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-10))
    C.set_expression(c, 1, EXPR)

def light(name, kind, e, col, loc, size=0.5):
    ld = bpy.data.lights.new(name, kind); ld.energy = e; ld.color = col
    if kind == 'AREA':
        ld.size = size
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((0, 0.5, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob
light('key', 'AREA', 260, (1, 0.82, 0.62), (1.6, -1.4, 2.6), 1.5)
light('fill', 'AREA', 120, (0.75, 0.85, 1.0), (-2, -1.5, 1.6), 2.5)

cd = bpy.data.cameras.new('cam'); cd.lens = 40
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0.15, -2.9, 1.15)
cam.rotation_euler = (Vector((0, 0.4, 0.85)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.frame_set(1)
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('MADE', OUT)
