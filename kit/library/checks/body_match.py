"""Body-only match: our bodies in the reel poses (point, raised fist, bent arm + fist, grip). out/body_<n>.png"""
import sys, os, math
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G
from palette import CLOTH, HAIR
RU.setup(samples=int(os.environ.get('SAMPLES', '24')), w=420, h=420)
RU.world('#6b4a32', 0.3)
R = G.root('room'); G.box(R, 'wall', (12, 0.1, 4), MT.solid('#d98f5c', 0.9), (2, 1.2, 2)); G.box(R, 'floor', (12, 6, 0.02), MT.planks(), (2, 0, -0.01))
def fingers(p, s, point=False, fist=1.0):
    PO.curl(p, s, fist)
    if point:
        PO.setr(p, 'index_01_' + s, x=0); PO.setr(p, 'index_02_' + s, x=0)
shots = []
# 1 controller boy: blue T-shirt, right arm pointing forward-across
a = PP.build_person('pt', 'kid', 'short', 'tshirt', colors=dict(top='#3f7fc8', print='none', bottom=CLOTH['navy']), hair_col=HAIR['black'], loc=(0, 0, 0), yaw_deg=60)
PO.relax(a); PO.upd(); sh = a.arm.matrix_world @ PO.pb(a, 'upperarm_r').head
PO.hand_to(a, 'r', sh + Vector((-0.12, -0.32, 0.0)), pole_world=sh + Vector((0.3, 0.1, -0.3))); fingers(a, 'r', point=True)
shots.append((a, 0.75))
# 2 sister: red sweater, left fist straight up
b = PP.build_person('fi', 'kid', 'pigtails', 'sweater', colors=dict(top=CLOTH['warm_red'], print='star', print_col='#f4efe6', bottom=CLOTH['gray']), hair_col=HAIR['auburn'], loc=(1.2, 0, 0))
PO.relax(b); PO.setr(b, 'upperarm_l', 0, 0, 150); PO.setr(b, 'lowerarm_l', 12, 0, 0); fingers(b, 'l', fist=1.0)
shots.append((b, 0.9))
# 3 cart kid: purple sweater, right arm bent fist up, left hand gripping
c = PP.build_person('ck', 'kid', 'short', 'sweater', colors=dict(top=CLOTH['purple'], print='planet', print_col='#f4efe6', bottom=CLOTH['gray']), hair_col=HAIR['auburn'], loc=(2.4, 0, 0), yaw_deg=-15)
PO.relax(c); PO.upd(); shc = c.arm.matrix_world @ PO.pb(c, 'upperarm_r').head
PO.hand_to(c, 'r', shc + Vector((0.05, -0.2, -0.08)), pole_world=shc + Vector((-0.3, 0.2, -0.4))); fingers(c, 'r', fist=1.0)
shl = c.arm.matrix_world @ PO.pb(c, 'upperarm_l').head
PO.hand_to(c, 'l', shl + Vector((0.02, -0.22, -0.28))); fingers(c, 'l', fist=0.7)
shots.append((c, 0.75))
for i, (p, sc_) in enumerate(shots):
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
        bpy.data.objects.remove(o)
    PO.upd(); v = p.arm.matrix_world @ PO.pb(p, 'spine_03').head + Vector((0, 0, 0.02 if i != 1 else 0.12))
    RU.area('key', (v.x - 1.5, -2.2, v.z + 1.4), v, 260, 1.5, (1.0, 0.84, 0.66))
    RU.area('fill', (v.x + 1.8, -2.0, v.z), v, 90, 3.0, (1.0, 0.9, 0.8))
    cam = RU.camera((v.x, -3.0, v.z + 0.05), (v.x, 0, v.z), lens=50); cam.data.type = 'ORTHO'; cam.data.ortho_scale = sc_
    RU.render(os.path.join(LIB, 'out', 'body_%d.png' % i))
