"""Video 009 'What if you knew it was the LAST time?' - stairs room (rooms_v2 #7), fixed library camera.
One script, one section per run (each section has its own ages + light).
render:  blender -b --factory-startup -P kit/009/scene_009.py -- SEC [START END]
env:     FRAMES=1,60,120 (only these)   SAMPLES=12   JCHECK=1 (glitch scan only)   EXPO=-0.75
out:     kit/009/frames/sSEC/f_0001.png ...  +  kit/009/frames/sSEC/tag.json (tag anchor in 1080x1920 px per frame)"""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(HERE); LIB = os.path.join(KIT, 'library')
sys.path.insert(0, LIB); sys.path.insert(0, os.path.join(LIB, 'rooms_v2'))
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SEC = int(a[0]) if a else 1
NF = 240 if SEC in (6, 7) else 120
OFF = 120 if SEC == 7 else 0                           # S7 = second half of the S6 shot
SPAN = range(OFF + 1, OFF + 121)
F0 = int(a[1]) if len(a) > 1 else 1
F0 += OFF
F1 = (int(a[2]) + OFF) if len(a) > 2 else OFF + 120
OUT = os.path.join(HERE, 'frames', 's%d' % SEC)
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, motions as MO, geo as G, mats as MT
from palette import SKIN, HAIR
import light_presets as LP, rk, rooms_home as RH

LP.render_setup(samples=int(os.environ.get('SAMPLES', '12')))
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF

# ------------------------------------------------------------------ section settings: (room variant, preset, exposure)
LIGHT = {1: ('night', 'night_lamp', -0.65), 2: ('day', 'day_warm', None), 3: ('golden', 'golden', None),
         4: ('night', 'night_lamp', -0.5), 5: ('day', 'dawn', None), 6: ('golden', 'golden', -0.55), 7: ('golden', 'golden', -0.55)}
variant, preset, expo = LIGHT[SEC]
spec = RH.build_stairs(variant)
rk.finish_pose()
for nm in ('laundry',):                                  # the basket on the bottom steps would sit under the feet
    for ob in [o for o in bpy.data.objects if o.name.startswith(nm)]:
        bpy.data.objects.remove(ob, do_unlink=True)

# ------------------------------------------------------------------ stair geometry (rooms_home.build_stairs: stairs2 at (-0.9, -1.75, 0))
SX, SY0, RISE, RUN, NST = -0.9, -1.75, 0.2, 0.25, 13


def tread(j, down=False):
    """(y of a good ankle spot, z of the tread top) for tread j; j = -1 is the hall floor in front of the stair"""
    if j < 0:
        return SY0 - 0.22 + 0.0 * j, 0.0
    if j >= NST:                                         # landing
        return SY0 + NST * RUN + 0.15 + (j - NST) * 0.3, NST * RISE + 0.0
    return SY0 + j * RUN + (0.165 if down else 0.075), RISE * (j + 1) + 0.0175


def ss(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0); return t * t * (3 - 2 * t)


def eio(t):
    t = min(max(t, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * t)


# ------------------------------------------------------------------ cast (same dad + same daughter, different ages)
DAD_TOP, DAD_BOT = '#3f6b45', '#4d4a46'                  # green cardigan every age
GIRL_Y = '#e9b93a'                                       # her yellow thread every age


def dad(age):
    kind = 'grandpa' if age >= 65 else 'man'
    hc = HAIR['dark_brown'] if age < 45 else (HAIR['gray'] if age < 65 else HAIR['white'])
    p = PP.build_person('dad', kind, 'short' if age < 65 else 'bald_fringe', 'cardigan', skin=SKIN['light'],
                        colors=dict(top=DAD_TOP, bottom=DAD_BOT, accent='#efe4cf', shoe='#4a3426', sole='#2b211b'),
                        hair_col=hc, glasses=True, wrinkles=age >= 50, expr='soft')
    return p


def girl(age):
    if age <= 9:
        out = 'pajamas' if SEC in (1,) else 'overalls'
        p = PP.build_person('girl', 'kid', 'pigtails', out, skin=SKIN['light'],
                            colors=dict(top=GIRL_Y, bottom='#3f5a86', pj1='#f6efe0', pj2=GIRL_Y, shoes='socks', sock='#f2ead8'),
                            hair_col=HAIR['auburn'], freckles=True, expr='soft')
        p.arm.scale = (1, 1, 1) if age >= 8 else ((0.86,) * 3 if age <= 4 else (0.93,) * 3)
    elif age < 20:
        p = PP.build_person('girl', 'teen', 'ponytail', 'hoodie', skin=SKIN['light'],
                            colors=dict(top=GIRL_Y, bottom='#3f5a86'), hair_col=HAIR['auburn'], freckles=True, expr='soft')
    else:
        p = PP.build_person('girl', 'woman', 'bob' if age >= 30 else 'ponytail', 'sweater', skin=SKIN['light'],
                            colors=dict(top=GIRL_Y, bottom='#3d4a5c', accent='#f2ead8'), hair_col=HAIR['auburn'], freckles=True, expr='soft')
    return p


# ------------------------------------------------------------------ climbing the stair, one foot per tread
def leg_info(per):
    B = per.arm.data.bones; s = per.arm.scale.z
    L1 = (B['calf_l'].head_local - B['thigh_l'].head_local).length * s
    L2 = (B['foot_l'].head_local - B['calf_l'].head_local).length * s
    return L1 + L2, B['thigh_l'].head_local.z * s, B['foot_l'].head_local.z * s, abs(B['thigh_l'].head_local.x) * s


def _flat_foot(per, side, f):
    """turn the foot bone so the sole is level (rest pitch), after the leg IK"""
    B = per.arm.data.bones['foot_' + side]
    rest = (per.arm.matrix_world.to_3x3() @ (B.tail_local - B.head_local)).normalized()
    want = math.asin(max(-1, min(1, rest.z)))
    pbn = PO.pb(per, 'foot_' + side)
    for _ in range(3):
        PO.upd()
        m = per.arm.matrix_world @ pbn.matrix
        d = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
        err = math.asin(max(-1, min(1, d.z))) - want
        if abs(err) < 0.01:
            break
        pbn.rotation_euler.x += err                       # +x flex lowers the toes for these bones
    pbn.keyframe_insert('rotation_euler', index=0, frame=f)


def stair_climb(per, f0, f1, plan, lane_x, up=True, lean=6.0, frames_per_step=20, t_off=0.0, arms=True, u_of_f=None):
    """plan = list of (side, j_from, j_to) foot moves in order, the first move starts at f0 - t_off*frames_per_step.
    Feet go from tread to tread on an arc; hips follow the feet, never over-stretching a leg (root z from reach)."""
    Lg, Hh, Ah, hx = leg_info(per)
    yaw = 180.0 if up else 0.0
    fw = Vector((0, 1, 0)) if up else Vector((0, -1, 0))
    rt = Vector((1, 0, 0)) if up else Vector((-1, 0, 0))   # walker's right
    pos = {}
    for side, j0, j1 in plan:                              # starting tread per foot = first j_from seen
        pos.setdefault(side, j0)
    T = frames_per_step
    U = {f: (u_of_f(f) if u_of_f else (f - f0) / T + t_off) for f in range(f0, f1 + 1)}
    for i in range(len(plan)):                           # foot landing frames -> steps.json (creaks in music_009.py)
        hit = [f for f in range(f0, f1 + 1) if U[f] >= i + 1 and (f == f0 or U[f - 1] < i + 1)]
        if hit and hit[0] > f0:
            STEPS.append(hit[0])
    roots = []
    feet_t = {}
    for f in range(f0, f1 + 1):
        u = U[f]                                           # move index (float)
        cur = {}
        for side in ('l', 'r'):
            j = pos[side]; jy, jz = tread(j, not up); cur[side] = (Vector((0, jy, jz)), 0.0)
        for i, (side, j0, j1) in enumerate(plan):
            k = u - i
            y0, z0 = tread(j0, not up); y1, z1 = tread(j1, not up)
            if k >= 1:
                cur[side] = (Vector((0, y1, z1)), 0.0)
            elif k > 0:
                e = eio(k)
                lift = 0.09 * math.sin(math.pi * min(1, k * 1.15))
                p = Vector((0, y0 + (y1 - y0) * ss(0.15, 1.0, k), z0 + (z1 - z0) * ss(0.0, 0.7, k) + lift))
                cur[side] = (p, k)
        ft = {}
        for side in ('l', 'r'):
            p, k = cur[side]
            sx = -1 if side == 'l' else 1
            ft[side] = Vector((lane_x + rt.x * sx * hx * 1.05, p.y, p.z + Ah)), k
        feet_t[f] = ft
        # hips: between the feet, a bit over the supporting (higher) foot, forward lean
        (pl, kl), (pr, kr) = ft['l'], ft['r']
        wl = 0.5 + 0.2 * math.tanh((pl.z - pr.z) / 0.12)      # weight drifts onto the higher foot, no switch
        hy = pl.y * wl + pr.y * (1 - wl) + fw.y * 0.03
        zlim = 9.0
        for p in (pl, pr):
            dh = abs(p.y - hy)
            zlim = min(zlim, p.z + math.sqrt(max((0.95 * (Lg)) ** 2 - dh * dh, 0.01)))
        roots.append([f, hy, zlim - Hh])
    # smooth the root height (hips glide), then never above the reach limit
    def smooth(v, r=6, passes=2):
        for _ in range(passes):
            v = [sum(v[max(0, i - r):i + r + 1]) / len(v[max(0, i - r):i + r + 1]) for i in range(len(v))]
        return v
    zs = [r[2] for r in roots]
    sm = smooth(zs)
    over = max(0.0, max(s - z for s, z in zip(sm, zs)))   # lower the whole glide so no leg ever over-stretches
    sm = [s - over for s in sm]
    hys = smooth([r[1] for r in roots], 4, 1)
    for (f, _, _), z, hy in zip(roots, sm, hys):
        sc.frame_set(f)
        MO._root_key(per, f, loc=(lane_x, hy, z), yaw=yaw)
        PO.setr(per, 'spine_01', x=lean, frame=f); PO.setr(per, 'pelvis', x=0, frame=f)
        PO.upd()
        A3 = per.arm.matrix_world.to_3x3()
        for side in ('l', 'r'):
            p, k = feet_t[f][side]
            hip = per.arm.matrix_world @ PO.pb(per, 'thigh_' + side).head
            PO.foot_to(per, side, p, pole_world=hip + fw * 0.8 + Vector((0, 0, -0.2)), frame=f)
            _flat_foot(per, side, f)
        if arms:
            ph = u * math.pi
            for side, sgn in (('l', 1), ('r', -1)):
                PO.setr(per, 'upperarm_' + side, x=3 + 10 * sgn * math.sin(ph), frame=f)
                PO.setr(per, 'lowerarm_' + side, x=18 + 6 * max(0, sgn * math.sin(ph)), frame=f)
    return feet_t


def climb_plan(j_start_l, j_start_r, n, first='r', single=False, down=False):
    """alternate feet going up one tread each move (single=True: both feet to each tread, child/old person)"""
    pl = []; pos = {'l': j_start_l, 'r': j_start_r}; side = first
    for _ in range(n):
        o = 'l' if side == 'r' else 'r'
        to = (pos[o] - 1) if down else (pos[o] + 1) if not single else max(pos[o], pos[side]) + (1 if pos[side] <= pos[o] else 0)
        if single and pos[side] > pos[o]:
            to = pos[side]
        pl.append((side, pos[side], to)); pos[side] = to; side = o
    return pl



def clip_check(people, frames, depth=0.015):
    """mesh clip test: body vertices of one person inside another person's body (evaluated meshes, BVH + normal side)"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); hits = []
    for f in frames:
        sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        data = []
        for per in people:
            vs, polys = [], []
            for nm in ('_body', '_head'):                 # skin body + head (clothes ride on the body)
                ob = bpy.data.objects.get(per.name + nm)
                if not ob:
                    continue
                ev = ob.evaluated_get(dg); me = ev.to_mesh(); o = len(vs)
                mw = ev.matrix_world
                vs += [mw @ v.co for v in me.vertices]
                polys += [tuple(i + o for i in p.vertices) for p in me.polygons]
                ev.to_mesh_clear()
            data.append((per.name, vs, BVHTree.FromPolygons(vs, polys)))
        P = {p.name: p for p in people}
        def part(per, v):
            best = None
            for bn in ('Head', 'neck_01', 'spine_03', 'spine_02', 'spine_01', 'pelvis', 'upperarm_l', 'upperarm_r', 'lowerarm_l',
                       'lowerarm_r', 'hand_l', 'hand_r', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r'):
                pbn = PO.pb(per, bn); h = per.arm.matrix_world @ pbn.head; t = per.arm.matrix_world @ pbn.tail
                d = t - h; u = max(0, min(1, (v - h).dot(d) / max(d.length_squared, 1e-9)))
                dd = (v - (h + d * u)).length
                if best is None or dd < best[0]:
                    best = (dd, bn)
            return best[1]
        for na, va, _ in data:
            for nb, _, tb in data:
                if na == nb:
                    continue
                n = 0; worst = 0.0; pairs = {}
                for v in va[::3]:
                    loc, nor, idx, dist = tb.find_nearest(v)
                    if loc is not None and (v - loc).dot(nor) < 0 and dist > depth:
                        n += 1; worst = max(worst, dist)
                        k = part(P[na], v) + '>' + part(P[nb], loc); pairs[k] = max(pairs.get(k, 0), dist)
                if n:
                    hits.append((f, na, nb, n, worst, ' '.join('%s:%.2f' % kv for kv in sorted(pairs.items(), key=lambda x: -x[1])[:4])))
    for h in hits:
        print('CLIP f%d %s inside %s: %d verts, deepest %.3f m  %s' % h)
    print('CLIPS %d' % len(hits))
    return hits

# ------------------------------------------------------------------ the tag anchor + camera
cam_loc, cam_aim, lens = spec['cam']
SECCAM = {k: ((0.55, -2.5, 1.75), (-0.75, 0.1, 2.35), 24) for k in range(1, 8)}
SECCAM[4] = ((0.6, -2.2, 2.3), (-0.45, 1.2, 3.05), 24)   # aimed up at the landing   # per-section framing (cut between ages)
if SEC in SECCAM:
    cam_loc, cam_aim, lens = SECCAM[SEC]
if os.environ.get('CAMV'):                               # x,y,z,ax,ay,az,lens  (camera tests)
    v = [float(x) for x in os.environ['CAMV'].split(',')]
    cam_loc, cam_aim, lens = tuple(v[:3]), tuple(v[3:6]), v[6]
TAG = {}
STEPS = []


def tag_anchor(points_fn):
    for f in SPAN:
        sc.frame_set(f); PO.upd()
        p = points_fn(f)
        v = world_to_camera_view(sc, sc.camera, p)
        TAG[f - OFF] = (round(v.x * 1080, 1), round((1 - v.y) * 1920, 1))


def head_top(per):
    hc = per.arm.matrix_world @ PO.pb(per, 'Head').head
    return hc + Vector((0, 0, per.head_r * 2.2 * per.arm.scale.z))


# ================================================================== SECTION 1: hook, dad carries the sleeping 4-yr-old up
people = []
if SEC == 1:
    D = dad(34); K = girl(4); people = [D, K]
    PO.relax(D); PO.relax(K)
    plan = climb_plan(5, 4, 9, first='r')                # left foot on tread 3, right on 2; frame 1 is mid-step
    stair_climb(D, 1, NF, plan, lane_x=SX - 0.05, up=True, lean=8, frames_per_step=26, t_off=0.45, arms=False)
    sc.frame_set(1); PO.upd()
    MO.carry(D, K, 1, NF, cradle=False, look_down=False)
    # her body sits on his forearm against his chest, a bit to his right so her head rests on his right shoulder
    A3 = D.arm.matrix_world.to_3x3(); rgt = A3 @ Vector((-1, 0, 0)); fwd = A3 @ Vector((0, -1, 0))
    K.arm.matrix_world = Matrix.Translation(rgt * float(os.environ.get('KX', '0.1')) + fwd * float(os.environ.get('KF', '0.08'))
                                            + Vector((0, 0, float(os.environ.get('KUP', '0.06'))))) @ K.arm.matrix_world
    KZ = float(os.environ.get('KZ', '-40'))
    for f in range(1, NF + 1):
        br = math.sin(f * 2 * math.pi / 70.0)
        for s, sx in (('l', 1), ('r', -1)):                # legs wrap round his waist (not through him)
            PO.setr(K, 'thigh_' + s, x=58, y=0, z=sx * 30, frame=f); PO.setr(K, 'calf_' + s, x=104, frame=f)
        PO.setr(K, 'spine_01', x=10 + br, frame=f); PO.setr(K, 'spine_02', x=6, frame=f)
        PO.setr(K, 'neck_01', x=6, z=KZ * 0.4, frame=f); PO.setr(K, 'Head', x=6, y=-KZ * 0.35, z=KZ * 0.6, frame=f)
        PO.setr(D, 'neck_01', x=2, z=-6, frame=f); PO.setr(D, 'Head', x=4, z=-10, y=-4, frame=f)
    MO.expr(K, 1, 'asleep'); MO.act(D, 1, 'soft')
    MO.blinks(D, 1, NF, 3, every=(50, 80))
    sc.frame_set(1)


# ================================================================== SECTION 2: she's 6, on his shoulders DOWN the stairs, both laughing
if SEC == 2:
    D = dad(36); K = girl(6); people = [D, K]
    PO.relax(D); PO.relax(K)
    plan = climb_plan(10, 9, 9, first='l', down=True)    # facing the camera, coming down
    stair_climb(D, 1, NF, plan, lane_x=SX - 0.02, up=False, lean=4, frames_per_step=22, t_off=0.3, arms=False)
    sc.frame_set(1); PO.upd()
    # SHOULDER RIDE (piggyback hid her behind him from the front): she sits on his shoulders, legs down his chest
    A3 = D.arm.matrix_world.to_3x3(); fw = A3 @ Vector((0, -1, 0)); up = Vector((0, 0, 1))
    nk = D.arm.matrix_world @ PO.pb(D, 'neck_01').head
    hip_k = K.arm.data.bones['thigh_l'].head_local.z * K.arm.scale.z
    hips = nk - fw * float(os.environ.get('SR_B', '0.2')) + up * float(os.environ.get('SR_UP', '0.2'))
    K.arm.parent = D.arm; K.arm.parent_type = 'BONE'; K.arm.parent_bone = 'neck_01'
    PO.upd(); K.arm.matrix_world = Matrix.Translation(hips - A3 @ Vector((0, 0, hip_k))) @ A3.to_4x4(); PO.upd()
    for f in range(1, NF + 1):
        b = math.sin(f * 2 * math.pi / 22.0)
        for s_, sx in (('l', 1), ('r', -1)):
            PO.setr(K, 'thigh_' + s_, x=float(os.environ.get('SR_TX', '50')), y=0, z=sx * float(os.environ.get('SR_TZ', '38')), frame=f); PO.setr(K, 'calf_' + s_, x=float(os.environ.get('SR_CX', '60')), frame=f)
        PO.setr(K, 'spine_01', x=-4 + 3 * b, frame=f); PO.setr(K, 'Head', x=-6 + 4 * b, y=-6, z=8 * math.sin(f * 0.07), frame=f)
        PO.setr(D, 'neck_01', x=-2, frame=f)
        PO.setr(D, 'Head', x=-6 + 2 * b, z=-8 * ss(30, 50, f) + 8 * ss(80, 100, f), frame=f)
        sc.frame_set(f); PO.upd()
        # his hands hold her knees, close in by his shoulders (elbows down, not out)
        drt = A3 @ Vector((-1, 0, 0))
        for s_ in ('l', 'r'):
            kn = K.arm.matrix_world @ PO.pb(K, 'calf_' + s_).head
            dsh = D.arm.matrix_world @ PO.pb(D, 'upperarm_' + s_).head
            sx = -1 if s_ == 'l' else 1
            an = K.arm.matrix_world @ PO.pb(K, 'foot_' + s_).head
            HK = float(os.environ.get('SR_HK', '0.7')); HF = float(os.environ.get('SR_HF', '0.09'))
            PO.hand_to(D, s_, kn.lerp(an, HK) + fw * HF + drt * sx * 0.02, pole_world=dsh + drt * sx * float(os.environ.get('SR_EL', '0.35')) - Vector((0, 0, 0.6)) - fw * 0.25, frame=f)
            PO.curl(D, s_, 0.7, frame=f); PO.palm_to(D, s_, -fw * 0.5 - Vector((0, 0, 0.8)), frame=f)
        # her hands: on his head, then both arms UP (wheee), then back on his head
        ht = D.arm.matrix_world @ PO.pb(D, 'Head').head + up * D.head_r * 1.1
        cheer = eio((f - 38) / 16) * (1 - eio((f - 82) / 16))
        for s_, sx in (('l', -1), ('r', 1)):
            ks = K.arm.matrix_world @ PO.pb(K, 'upperarm_' + s_).head
            krt = K.arm.matrix_world.to_3x3() @ Vector((-1, 0, 0))
            on_head = ht + krt * sx * (D.head_r * float(os.environ.get('SR_HR', '1.3'))) + fw * 0.02 + up * 0.03
            upa = ks + up * 0.33 + krt * sx * 0.14 + fw * 0.06
            PO.hand_to(K, s_, on_head.lerp(upa, cheer), pole_world=ks + krt * sx * 0.3 - fw * 0.2, frame=f)
            PO.curl(K, s_, 0.5 * (1 - cheer), frame=f)
    MO.expr(K, 1, 'laugh'); MO.expr(D, 1, 'grin'); MO.expr(D, 50, 'laugh'); MO.expr(D, 100, 'smile')   # expr, not act: the head is keyed here
    MO.blinks(D, 1, NF, 5, every=(40, 70)); MO.blinks(K, 1, NF, 6, every=(40, 70))
    sc.frame_set(1)


# ================================================================== SECTION 3: she's 9, hand in hand going up... she lets go and runs ahead
LET = 50
if SEC == 3:
    D = dad(39); K = girl(9); people = [D, K]
    PO.relax(D); PO.relax(K)
    DX, KXL = SX - 0.2, SX + 0.2                         # dad by the wall, her by the banister; his right hand holds her left
    stair_climb(D, 1, NF, climb_plan(3, 2, 3, first='r'), lane_x=DX, up=True, lean=5, frames_per_step=22, t_off=0.3, arms=True)
    acc = {}; u = 0.3
    for f in range(1, NF + 1):                           # her pace: his pace, then she lets go and speeds up
        acc[f] = u; v = 1 / 22 + (1 / 7.5 - 1 / 22) * ss(LET, LET + 12, f); u += v
    stair_climb(K, 1, NF, climb_plan(3, 2, 14, first='r'), lane_x=KXL, up=True, lean=10, frames_per_step=22, arms=True,
                u_of_f=lambda f: acc[f])
    held = {}
    for f in range(1, NF + 1):
        sc.frame_set(f); PO.upd()
        sa = D.arm.matrix_world @ PO.pb(D, 'upperarm_r').head
        sk = K.arm.matrix_world @ PO.pb(K, 'upperarm_l').head
        if f <= LET:
            mid = sa.lerp(sk, 0.55); mid.z = min(sa.z, sk.z) - 0.42 + 0.02 * math.sin(f * 0.3); mid.y += 0.08
            held[f] = mid
            PO.hand_to(D, 'r', mid + (sa - sk).normalized() * 0.03, frame=f)
            PO.hand_to(K, 'l', mid - (sa - sk).normalized() * 0.03, frame=f)
            PO.curl(D, 'r', 0.7, frame=f); PO.curl(K, 'l', 0.7, frame=f)
        else:
            if f <= LET + 9:                              # her hand eases out of his into her running swing
                nat = K.arm.matrix_world @ PO.pb(K, 'hand_l').head
                hk = held[LET] + (K.arm.matrix_world.translation - K.arm.matrix_world.translation)
                PO.hand_to(K, 'l', (held[LET] - (sa - sk).normalized() * 0.03).lerp(nat, eio((f - LET) / 9)), frame=f)
                PO.curl(K, 'l', 0.7 * (1 - eio((f - LET) / 9)), frame=f)
            k1 = eio((f - LET) / 10)                     # his hand stays a moment, then he lifts it to look at it
            look = eio((f - 64) / 16) * (1 - eio((f - 100) / 14))
            fw = Vector((0, 1, 0))
            empty = held[LET].lerp(sa + fw * 0.28 + Vector((0.06, 0, -0.18)), look)
            PO.hand_to(D, 'r', empty, frame=f); PO.palm_to(D, 'r', Vector((0, 0, 1)) * look + Vector((0.3, 0, -1)) * (1 - look), frame=f)
            PO.curl(D, 'r', 0.7 - 0.45 * k1, frame=f)
            PO.setr(D, 'neck_01', x=10 * look, z=-6 * look, frame=f)
            PO.setr(D, 'Head', x=16 * look - 8 * eio((f - 102) / 12), z=-14 * look, frame=f)
    MO.expr(K, 1, 'smile'); MO.expr(K, LET - 4, 'joy')
    MO.expr(D, 1, 'smile'); MO.expr(D, LET + 6, 'surprised'); MO.expr(D, 70, 'sad'); MO.expr(D, 104, 'brave_smile')
    MO.blinks(D, 1, NF, 7, every=(40, 70)); MO.blinks(K, 1, NF, 8, every=(40, 70))
    sc.frame_set(1)


# ================================================================== SECTION 4: she's 15, phone in hand, runs up past him; his hug waits
if SEC == 4:
    import props as PR
    D = dad(45); K = girl(15); people = [D, K]
    PO.relax(D); PO.relax(K)
    LAND = NST * RISE
    DPOS = Vector((-0.28, SY0 + NST * RUN + 0.3, LAND))     # on the landing, just right of the stair top, facing the stair
    dyaw = math.degrees(math.atan2(-0.75, 0.66))
    MO._root_key(D, 1, loc=tuple(DPOS), yaw=dyaw)
    MO._root_key(D, NF, loc=tuple(DPOS), yaw=dyaw)
    TOP = 76
    stair_climb(K, 1, TOP, climb_plan(6, 5, 8, first='r') + [('r', 13, 14)], lane_x=SX + 0.05, up=True, lean=12,
                frames_per_step=8.4, t_off=0.2, arms=True)
    sc.frame_set(TOP); PO.upd()
    p0 = Vector((K.arm.location.x, K.arm.location.y)); p2 = Vector((1.6, p0.y + 0.4)); c1 = p0 + Vector((0.3, 0.42))
    path = [tuple((p0 * (1 - u) ** 2 + c1 * 2 * u * (1 - u) + p2 * u * u)) for u in [i / 16 for i in range(17)]]
    d0 = (Vector(path[1]) - Vector(path[0])).normalized(); yaw1 = math.degrees(math.atan2(d0.x, -d0.y))
    r0 = {b: Vector(PO.pb(K, b).rotation_euler) for b in MO.LEG_BONES}
    l0 = Vector(K.arm.location); l1 = Vector((l0.x, l0.y, LAND))
    for f in range(TOP + 1, TOP + 9):                    # turns on the spot towards her room, legs settle to standing
        k = eio((f - TOP) / 8)
        MO._root_key(K, f, loc=tuple(l0.lerp(l1, k)), yaw=180 + (yaw1 - 180) * k)
        for b in MO.LEG_BONES:
            PO.pb(K, b).rotation_euler = r0[b] * (1 - k)
        PO.key(K, MO.LEG_BONES, f)
    sc.frame_set(TOP + 8); PO.upd()
    MO.walk(K, TOP + 9, NF + 10, path, arms=0.3)
    ph = PR.phone('phone', (0, 0, 0), 0, None, screen='chat', glow=2.2)
    MO.hold_item(K, 'r', ph, 'phone', spin=180)
    OPEN0, OPEN1, DROP0 = 34, 50, 84
    for f in range(1, NF + 1):
        sc.frame_set(f); PO.upd()
        A3 = K.arm.matrix_world.to_3x3(); fw = A3 @ Vector((0, -1, 0))
        ch = K.arm.matrix_world @ PO.pb(K, 'spine_03').head
        PO.hand_to(K, 'r', ch + fw * 0.26 + Vector((0, 0, 0.02)), frame=f); PO.palm_to(K, 'r', Vector((0, 0, 1)) * 0.6 - fw * 0.4, frame=f)
        PO.setr(K, 'neck_01', x=14, frame=f); PO.setr(K, 'Head', x=16, frame=f)
        # dad: breathing, arms open a little for the goodnight hug, then they come down
        br = math.sin(f * 2 * math.pi / 64.0)
        PO.setr(D, 'spine_01', x=1 + 0.8 * br, frame=f); PO.setr(D, 'spine_02', x=1, frame=f)
        op = eio((f - OPEN0) / (OPEN1 - OPEN0)) * (1 - eio((f - DROP0) / 18))
        DA = D.arm.matrix_world.to_3x3(); dfw = DA @ Vector((0, -1, 0)); drt = DA @ Vector((-1, 0, 0))
        for s, sx in (('l', -1), ('r', 1)):
            sh = D.arm.matrix_world @ PO.pb(D, 'upperarm_' + s).head
            rest_h = sh + Vector((0, 0, -0.62)) + drt * sx * 0.06 + dfw * 0.03
            open_h = sh + Vector((0, 0, -0.3)) + drt * sx * 0.34 + dfw * 0.3
            PO.hand_to(D, s, rest_h.lerp(open_h, op), pole_world=sh + drt * sx * 0.4 - Vector((0, 0, 0.5)) - dfw * 0.2, frame=f)
            PO.palm_to(D, s, (drt * -sx) * (1 - op) + (dfw * 0.7 - drt * sx * 0.3) * op, frame=f)
            PO.curl(D, s, 0.35, frame=f)
        # his head follows her: down the stair, then past him to the right
        kh = K.arm.matrix_world @ PO.pb(K, 'Head').head
        dh = D.arm.matrix_world @ PO.pb(D, 'Head').head
        v = (kh - dh); ang = math.degrees(math.atan2(v.dot(drt), v.dot(dfw))); down = math.degrees(math.atan2(-v.z, v.xy.length))
        ang = max(-75, min(75, ang)); down = max(-10, min(28, down))
        PO.setr(D, 'neck_01', x=down * 0.4, z=-ang * 0.35, frame=f); PO.setr(D, 'Head', x=down * 0.6, z=-ang * 0.55, frame=f)
    MO.expr(K, 1, 'soft'); MO.expr(K, 58, 'smile')
    MO.expr(D, 1, 'smile'); MO.expr(D, OPEN0, 'joy'); MO.expr(D, 74, 'surprised'); MO.expr(D, 86, 'sad'); MO.expr(D, 108, 'brave_smile')
    MO.blinks(D, 1, NF, 9, every=(40, 70)); MO.blinks(K, 1, NF, 10, every=(40, 70))
    sc.frame_set(1)


# ================================================================== SECTION 5: she's 22, last box, down the stairs; he sits on the top step
if SEC == 5:
    import props3 as P3
    D = dad(52); K = girl(22); people = [D, K]
    PO.relax(D); PO.relax(K)
    LAND = NST * RISE
    seat = Vector((SX - 0.25, SY0 + NST * RUN + 0.06, LAND))
    D.arm.location = (seat.x, seat.y + 0.1, LAND); D.arm.rotation_euler = (0, 0, 0)
    MO.sit_chair(D, -12, tuple(seat), yaw=0, dur=8)
    sc.frame_set(1); PO.upd()
    for f in (1, NF):                                     # feet on the treads below him
        sc.frame_set(f); PO.upd()
        for side, j, sx in (('l', 11, 1), ('r', 10, -1)):
            ty, tz = tread(j, down=True)
            hip = D.arm.matrix_world @ PO.pb(D, 'thigh_' + side).head
            leg = Vector((hip.x, ty + 0.02, tz + leg_info(D)[2]))
            PO.foot_to(D, side, leg, pole_world=hip + Vector((0, -0.8, 0.3)), frame=f); _flat_foot(D, side, f)
    stair_climb(K, 1, NF, climb_plan(9, 10, 9, first='l', down=True), lane_x=SX + 0.2, up=False, lean=3,
                frames_per_step=14, t_off=0.25, arms=False)
    bx = P3.box('box', (0, 0, 0), 0, None, size=(0.44, 0.32, 0.3), col='#c79a62')
    G.box(bx, 'tape', (0.445, 0.06, 0.004), MT.matte('#d9c9a0', 0.6), (0, 0, 0.151))
    G.text(bx, 'HER ROOM', 0.05, MT.matte('#3a2a20', 0.8), (0, -0.162, 0.05), rot=(math.radians(90), 0, 0))
    for f in range(1, NF + 1):
        sc.frame_set(f); PO.upd()
        A3 = K.arm.matrix_world.to_3x3(); fw = A3 @ Vector((0, -1, 0)); rt = A3 @ Vector((-1, 0, 0))
        ch = K.arm.matrix_world @ PO.pb(K, 'spine_03').head
        c = ch + fw * 0.27 - Vector((0, 0, 0.2))
        bx.location = c - Vector((0, 0, 0.15)); bx.rotation_euler = (0, 0, K.arm.rotation_euler.z)
        bx.keyframe_insert('location', frame=f); bx.keyframe_insert('rotation_euler', frame=f)
        for side, sx in (('l', 1), ('r', -1)):
            sh = K.arm.matrix_world @ PO.pb(K, 'upperarm_' + side).head
            PO.hand_to(K, side, c + rt * sx * 0.235 - Vector((0, 0, 0.04)), pole_world=sh + rt * sx * 0.4 - Vector((0, 0, 0.4)), frame=f)
            PO.palm_to(K, side, -rt * sx, frame=f); PO.curl(K, side, 0.55, frame=f)
        PO.setr(K, 'neck_01', x=8, frame=f); PO.setr(K, 'Head', x=10 - 22 * eio((f - 40) / 14) * (1 - eio((f - 70) / 14)), frame=f)
        # dad watches her go down; chin drops as she reaches the bottom
        dn = 14 + 12 * eio((f - 60) / 40)
        PO.setr(D, 'neck_01', x=dn * 0.4, frame=f); PO.setr(D, 'Head', x=dn * 0.6, z=4 * math.sin(f * 0.03), frame=f)
        PO.setr(D, 'spine_02', x=10 + 0.8 * math.sin(f * 2 * math.pi / 70), frame=f)
    MO.expr(K, 1, 'soft'); MO.expr(K, 44, 'brave_smile'); MO.expr(K, 74, 'teary')
    MO.expr(D, 1, 'soft'); MO.expr(D, 46, 'brave_smile'); MO.expr(D, 80, 'sad')
    MO.blinks(D, 1, NF, 11, every=(40, 70)); MO.blinks(K, 1, NF, 12, every=(40, 70))
    sc.frame_set(1)

# ================================================================== SECTIONS 6+7 (one shot): he's 70 and stuck; she walks him up
MEET, TOG = 46, 62
if SEC in (6, 7):
    D = dad(70); K = girl(40); people = [D, K]
    PO.relax(D); PO.relax(K)
    DX, KXL = SX - 0.2, SX + 0.2                         # him by the wall, her on the rail side (camera side)
    # him: one small try at the next step (foot lifts, comes back), then climbs WITH her, one tread at a time
    def dplan():
        return [('r', 3, 3), ('r', 3, 4), ('l', 3, 4), ('r', 4, 5), ('l', 4, 5), ('r', 5, 6), ('l', 5, 6), ('r', 6, 7), ('l', 6, 7)]
    uD = {}; u = 0.0
    for f in range(1, NF + 1):                           # move 0 = the failed try (same tread), then waits for her
        if f < 30:
            u = 0.0 + 0.9 * eio(f / 30) * (1 - eio((f - 22) / 8)) * 0      # stands
        uD[f] = 0.0
    try0, try1 = 8, 34
    for f in range(1, NF + 1):
        if f <= try1:
            uD[f] = 0.0
        elif f < TOG:
            uD[f] = 1.0
        else:
            uD[f] = 1.0 + (f - TOG) / 34.0
    stair_climb(D, 1, NF, dplan(), lane_x=DX, up=True, lean=16, frames_per_step=34, arms=False, u_of_f=lambda f: uD[f])
    for f in range(try0, try1 + 1):                       # the try: right foot lifts a little and sets back down
        sc.frame_set(f); PO.upd()
        k = math.sin(math.pi * (f - try0) / (try1 - try0))
        ty, tz = tread(3)
        hip = D.arm.matrix_world @ PO.pb(D, 'thigh_r').head
        PO.foot_to(D, 'r', Vector((DX + 0.1, ty + 0.1 * k, tz + leg_info(D)[2] + 0.1 * k)), pole_world=hip + Vector((0, 0.8, -0.2)), frame=f)
        _flat_foot(D, 'r', f)
    # her: comes up fast from below to his tread, then matches his slow steps
    kplan = [('r', -1, 0), ('l', -1, 1), ('r', 0, 2), ('l', 1, 3), ('r', 2, 3)] + [(sd, a, b) for sd, a, b in dplan()[1:]]
    uK = {}
    for f in range(1, NF + 1):
        if f < MEET:
            uK[f] = 5.0 * eio(f / MEET) - 0.0
        elif f < TOG:
            uK[f] = 5.0
        else:
            uK[f] = 5.0 + (f - TOG) / 34.0
    stair_climb(K, 1, NF, kplan, lane_x=KXL, up=True, lean=7, frames_per_step=10, arms=True, u_of_f=lambda f: uK[f])
    for f in range(1, NF + 1):
        sc.frame_set(f); PO.upd()
        hug = eio((f - MEET) / 14)
        DA = D.arm.matrix_world.to_3x3(); dfw = DA @ Vector((0, -1, 0)); drt = DA @ Vector((-1, 0, 0))
        # his left hand flat on the wall the whole time
        shl = D.arm.matrix_world @ PO.pb(D, 'upperarm_l').head
        PO.hand_to(D, 'l', Vector((SX - 0.47, shl.y + 0.18, shl.z - 0.08)), pole_world=shl + Vector((0, -0.2, -0.5)), frame=f)
        PO.palm_to(D, 'l', Vector((-1, 0, 0)), frame=f)
        # breathing hard while stuck, calmer once she holds him
        br = math.sin(f * 2 * math.pi / (26 if f < MEET else 60)) * (1.6 if f < MEET else 0.8)
        PO.setr(D, 'spine_02', x=6 + br, frame=f)
        shr = D.arm.matrix_world @ PO.pb(D, 'upperarm_r').head
        ksh = K.arm.matrix_world @ PO.pb(K, 'upperarm_r').head          # her far (rail-side) shoulder
        knr = K.arm.matrix_world @ PO.pb(K, 'neck_01').head
        rail_z = 1.1 + (3.5 - 1.1) * ((shr.y + 0.2 - (-1.625)) / (1.375 + 1.625))
        rest_r = shr + Vector((0.12, 0.25, -0.38))
        # his right arm: on the rail... then over her shoulders (hand on her far shoulder)
        on_rail = Vector((-0.44, shr.y + 0.2, rail_z + 0.04))
        over = ksh + Vector((0.02, 0.02, 0.05))
        PO.hand_to(D, 'r', on_rail.lerp(over, hug), pole_world=shr + drt * 0.3 - Vector((0, 0, 0.3)) - dfw * 0.3, frame=f)
        PO.palm_to(D, 'r', Vector((0, 0, -1)), frame=f); PO.curl(D, 'r', 0.5, frame=f)
        # her: left arm round his back (hand at his far waist), right hand on the rail
        KA = K.arm.matrix_world.to_3x3(); krt = KA @ Vector((-1, 0, 0)); kfw = KA @ Vector((0, -1, 0))
        dwaist = D.arm.matrix_world @ PO.pb(D, 'spine_01').head
        if f >= MEET - 12:
            back = dwaist + drt * -0.16 + dfw * -0.05 + Vector((0, 0, 0.12))
            sk = K.arm.matrix_world @ PO.pb(K, 'upperarm_l').head
            nat = K.arm.matrix_world @ PO.pb(K, 'hand_l').head
            PO.hand_to(K, 'l', nat.lerp(back, hug), pole_world=sk - kfw * 0.5 - Vector((0, 0, 0.2)), frame=f)
            PO.curl(K, 'l', 0.4, frame=f)
            skr = K.arm.matrix_world @ PO.pb(K, 'upperarm_r').head
            rz = 1.1 + (3.5 - 1.1) * ((skr.y + 0.2 - (-1.625)) / (1.375 + 1.625))
            natr = K.arm.matrix_world @ PO.pb(K, 'hand_r').head
            PO.hand_to(K, 'r', natr.lerp(Vector((-0.44, skr.y + 0.22, rz + 0.04)), hug), frame=f)
            PO.palm_to(K, 'r', Vector((0, 0, -1)), frame=f); PO.curl(K, 'r', 0.6 * hug, frame=f)
        # heads: he looks down at the step, then turns to her (towards the camera); she looks at him
        turn = eio((f - MEET - 4) / 14) * (1 - 0.6 * eio((f - 110) / 30))
        PO.setr(D, 'neck_01', x=12 * (1 - turn), z=-22 * turn, frame=f); PO.setr(D, 'Head', x=14 * (1 - turn) - 4 * turn, z=-30 * turn, y=-4 * turn, frame=f)
        kt = eio((f - MEET + 10) / 12)
        PO.setr(K, 'neck_01', x=4, z=16 * kt, frame=f); PO.setr(K, 'Head', x=2, z=22 * kt, y=6 * kt, frame=f)
        if f > 170:                                       # near the end she leans her head to his
            lk = eio((f - 170) / 24)
            PO.setr(K, 'Head', x=2, z=22 * kt, y=6 * kt + 10 * lk, frame=f)
    MO.expr(D, 1, 'worried'); MO.expr(D, 20, 'sad'); MO.expr(D, MEET + 8, 'teary'); MO.expr(D, TOG + 6, 'smile'); MO.expr(D, 150, 'brave_smile')
    MO.expr(K, 1, 'worried'); MO.expr(K, MEET - 6, 'soft'); MO.expr(K, MEET + 10, 'brave_smile'); MO.expr(K, 120, 'smile')
    MO.blinks(D, 1, NF, 13, every=(40, 70)); MO.blinks(K, 1, NF, 14, every=(40, 70))
    sc.frame_set(1)

# ------------------------------------------------------------------ light + camera
L_ = spec['L']; L_['exposure'] = float(os.environ.get('EXPO', expo)) if (expo is not None or os.environ.get('EXPO')) else L_.get('exposure')
if L_['exposure'] is None:
    L_.pop('exposure')
LP.apply(preset, L_)
# warm fill on the stair lane from the camera side (the people read as silhouettes without it)
fl = bpy.data.lights.new('stair_fill', 'AREA'); fl.energy = float(os.environ.get('FILL', '32' if variant == 'night' else '25'))
fl.color = (1.0, 0.74, 0.48); fl.size = 1.2
fo = bpy.data.objects.new('stair_fill', fl); sc.collection.objects.link(fo); fo.location = (0.4, -1.6, 2.6)
fo.rotation_euler = (Vector((-0.9, 0.2, 1.7)) - fo.location).to_track_quat('-Z', 'Y').to_euler()
rk.camera(cam_loc, cam_aim, lens=lens, fstop=spec.get('fstop', 4.0), focus=spec.get('focus') if SEC not in SECCAM else cam_aim)
cam = sc.camera
PUSH = {1: 0.06, 6: 0.08, 7: 0.08}.get(SEC, 0.0)                   # slow push only on the hook and the twist
if PUSH:
    c0 = Vector(cam.location); aim = Vector(cam_aim)
    for f in range(1, NF + 1):
        cam.location = c0.lerp(aim, PUSH * eio((f - 1) / (NF - 1)))
        cam.keyframe_insert('location', frame=f)

if SEC == 7:                                             # golden light sinks towards dusk under the end card
    ex0 = sc.view_settings.exposure
    for f in (121, 170, 240):
        sc.view_settings.exposure = ex0 - 0.45 * eio((f - 150) / 90); sc.view_settings.keyframe_insert('exposure', frame=f)
if people:
    MO.install_face_handler()
if SEC in (1, 2):
    tag_anchor(lambda f: head_top(K if SEC == 2 else D) + Vector((0.08, 0, 0.12)))
if SEC == 4:
    tag_anchor(lambda f: head_top(D) + Vector((0.0, 0, 0.1)))
if SEC == 5:
    tag_anchor(lambda f: head_top(K) + Vector((0.0, 0, 0.1)))
if SEC in (6, 7):
    tag_anchor(lambda f: (head_top(D) + head_top(K)) * 0.5 + Vector((0.0, 0, 0.1)))
if SEC == 3:
    tag_anchor(lambda f: (D.arm.matrix_world @ PO.pb(D, 'hand_r').head) + Vector((0.05, 0, 0.42)))

if os.environ.get('JCHECK'):
    J = ('hand_l', 'hand_r', 'foot_l', 'foot_r', 'Head', 'pelvis')
    Pp = {}
    for i in range(1, NF + 1):
        sc.frame_set(i); bpy.context.view_layer.update()
        for per in people:
            for j in J:
                Pp.setdefault((per.name, j), []).append((per.arm.matrix_world @ PO.pb(per, j).tail).copy())
    pops = []
    for k, ps in Pp.items():
        for i in range(1, len(ps) - 1):
            jerk = (ps[i + 1] - 2 * ps[i] + ps[i - 1]).length
            if jerk > float(os.environ.get('JT', '0.025')):
                pops.append((jerk, i + 1, k))
    pops.sort(reverse=True)
    for jerk, f, k in pops[:15]:
        print('POP %s %s frame %d jerk %.3f' % (k[0], k[1], f, jerk))
    for i in (1, 30, 60, 90, 120) if NF == 120 else (1, 60, 120, 180, 240):   # feet vs treads
        sc.frame_set(i); bpy.context.view_layer.update()
        for per in people:
            if per.arm.parent:
                continue
            for s in ('l', 'r'):
                w = per.arm.matrix_world @ PO.pb(per, 'foot_' + s).head
                print('FOOT %s %s f%d  y %.3f z %.3f' % (per.name, s, i, w.y, w.z))
    print('POPS s%d %d' % (SEC, len(pops)))
    if len(people) > 1:
        clip_check(people, list(SPAN)[::4])
    raise SystemExit

RU.reel_look()
os.makedirs(OUT, exist_ok=True)
json.dump(TAG, open(os.path.join(OUT, 'tag.json'), 'w')); json.dump(sorted(x - OFF for x in STEPS if x - OFF in range(1, 121)), open(os.path.join(OUT, 'steps.json'), 'w'))
t1 = time.time(); n = 0
for f in ([int(x) + OFF for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(F0, F1 + 1)):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % (f - OFF))
    bpy.ops.render.render(write_still=True); n += 1
print('DONE s%d build %.1fs render %.1fs  (%.1f s/frame)' % (SEC, t1 - T0, time.time() - t1, (time.time() - t1) / max(n, 1)))
