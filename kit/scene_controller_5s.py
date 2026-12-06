"""5-second test clip in the style of the tinyplanetlab controller reel (our own take, not a copy):
brother + sister on the green couch playing a race game; she wins, throws a fist up; he turns and points at her.
Every arm / spine / head bone is keyed EVERY frame by this script (one owner per bone per frame).
render:   blender -b --factory-startup -P kit/scene_controller_5s.py -- FRAMES_DIR [START END]
save:     SAVEBLEND=path.blend  (same command, saves the scene instead of rendering)"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, 'library'); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(a[0]) if a else os.path.join(LIB, 'out', 'controller_5s')
F0 = int(a[1]) if len(a) > 1 else 1
NF = 120
F1 = int(a[2]) if len(a) > 2 else NF
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
import tex2 as TX
from palette import CLOTH, HAIR, SKIN

RU.setup(samples=int(os.environ.get('SAMPLES', '40')), w=720, h=1280)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF
RU.world('#2a1a10', 0.04)
# ---------------------------------------------------------------- room (same set as checks/match_living.py)
R = G.root('living_room')
WALL_Y = 1.05
wall = TX.plaster('#a8644a', amount=0.16)
dx, dw, dh = -0.15, 0.9, 2.05
G.box(R, 'wall_l', (2.5, 0.1, 3.4), wall, (dx - dw / 2 - 1.25, WALL_Y + 0.05, 1.7))
G.box(R, 'wall_r', (2.5, 0.1, 3.4), wall, (dx + dw / 2 + 1.25, WALL_Y + 0.05, 1.7))
G.box(R, 'wall_top', (dw, 0.1, 3.4 - dh), wall, (dx, WALL_Y + 0.05, dh + (3.4 - dh) / 2))
P2.door_opening2(R, dx, WALL_Y + 0.05, dw, dh, light=False)   # lit below by a low sun spot instead (diagonal light patch)
P2.frame2('hall_frame', (dx + 0.15, WALL_Y + 1.42, 1.45), 0, None, w_=0.3, h_=0.38, picture='flowers', seed=5)
G.box(R, 'hall_rail', (0.05, 1.3, 0.05), MT.wood('#7a4a2a', '#9a6438', 7), (dx - 0.62, WALL_Y + 0.75, 0.95), bevel=0.006)
for i in range(5):
    G.rod(R, (dx - 0.62, WALL_Y + 0.25 + i * 0.25, 0), (dx - 0.62, WALL_Y + 0.25 + i * 0.25, 0.93), 0.012, MT.matte('#f2ead8', 0.6), 'baluster', seg=8)
G.box(R, 'floor', (8, 6, 0.02), MT.weave('#b8976c', 140.0, bump=0.15), (0, 0, -0.01))
P2.baseboard2(R, -3, dx - dw / 2 - 0.08, WALL_Y); P2.baseboard2(R, dx + dw / 2 + 0.08, 3, WALL_Y)
P2.switch2(R, dx + dw / 2 + 0.2, 1.15, WALL_Y); P2.outlet2(R, 1.1, 0.3, WALL_Y)
P2.frame2('frame_l', (-1.25, WALL_Y, 1.55), 0, None, w_=0.4, h_=0.5, picture='family', seed=1)
P2.frame2('frame_r', (1.05, WALL_Y, 1.65), 0, None, w_=0.5, h_=0.38, picture='landscape', seed=2)
P2.wall_shelf2('shelf', (1.15, WALL_Y, 1.1), 0, None, w=0.7)
P2.couch2('couch', (0.05, 0.55, 0), 0, None, colour='#145a2e', width=2.1, seats=2)
P2.side_table2('side', (-1.35, 0.65, 0), 0, None)
P2.floor_lamp2('lamp', (1.4, 0.7, 0), 0, None, on=True, power=25)
P.mug('bowl', (-1.35, 0.65, 0.55), 0, None, col='#d9c9a8')

# ---------------------------------------------------------------- the two kids
bro = PP.build_person('brother', 'kid', 'short', 'tshirt', skin=SKIN['tan'], colors=dict(top='#3f7fc8', print='none', bottom=CLOTH['navy'], shoes='socks', sock='#8a8f96'),
                      hair_col=HAIR['black'], expr='soft', loc=(-0.45, 0.12, 0))
sis = PP.build_person('sister', 'kid', 'pigtails', 'sweater', skin=SKIN['tan'], colors=dict(top=CLOTH['warm_red'], print='star', print_col='#f4efe6', bottom='#b8c0cc', shoes='kid', shoe=CLOTH['mustard'], tie='#e8b23a'),
                      hair_col=HAIR['brown'], expr='soft', loc=(0.5, 0.12, 0))
for p, x in ((bro, -0.45), (sis, 0.5)):
    PO.relax(p); MO.sit_chair(p, -4, (x, 0.24, 0.43), yaw=0, dur=2)   # already seated before frame 1
sc.frame_set(1); PO.upd()


def ease(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


def grip_centre(per):
    A3 = per.arm.matrix_world.to_3x3()
    base = per.arm.matrix_world @ PO.pb(per, 'spine_01').head
    fwd = A3 @ Vector((0, -1, 0))
    return base + fwd * 0.26 + Vector((0, 0, 0.12))


GC = {p.name: grip_centre(p) for p in (bro, sis)}
c1 = P.controller('ct1', tuple(GC['brother']), 0, None, col='#b9b2a4')
c2 = P.controller('ct2', tuple(GC['sister']), 0, None, col='#b9b2a4')
for c in (c1, c2):                                  # controllers rest on the laps: they never move, so cables stay put
    ob = bpy.data.objects.get(c.name + '_cable')
    if ob:
        bpy.data.objects.remove(ob)
for c, end, col in ((c1, (-0.9, -1.6, 0.0), '#3a3f46'), (c2, (0.2, -1.7, 0.0), '#2f9aa0')):
    s0 = c.matrix_world.translation.copy(); e = Vector(end)
    knee_y = s0.y - 0.2                                      # over the lap and knees, then hangs down to the floor
    pts = [s0 + Vector((0, -0.03, -0.005)), Vector((s0.x + 0.01, s0.y - 0.1, s0.z - 0.03)), Vector((s0.x + 0.02, knee_y, s0.z - 0.06)),
           Vector((s0.x + 0.03, knee_y - 0.05, 0.25)), Vector((s0.x + 0.04, knee_y - 0.08, 0.012)),
           Vector((s0.x * 0.6 + e.x * 0.4 + 0.15, (knee_y - 0.08) * 0.5 + e.y * 0.5, 0.012)), Vector((e.x, e.y, 0.012))]
    G.tube(None, [tuple(p) for p in pts], 0.0045, MT.matte(col, 0.6), c.name + '_cable2')

W = 62          # she wins
B = 70          # he notices
FINGERS = ('middle', 'ring', 'pinky')


def hold_pose(per, f, side, thumb_phase):
    """hand on the controller grip, thumb mashing"""
    A3 = per.arm.matrix_world.to_3x3(); sd = A3 @ Vector((1 if side == 'l' else -1, 0, 0)); fwd = A3 @ Vector((0, -1, 0))
    PO.hand_to(per, side, GC[per.name] + sd * 0.075 - fwd * 0.05, frame=f)          # wrists behind the grips: controller shows between the hands
    PO.palm_to(per, side, Vector((0, 0, 1)) * 0.6 - sd * 0.8, frame=f, amount=0.6)     # palms in/under the grips
    PO.curl(per, side, 0.55, thumb=0.3 + 0.18 * math.sin(f * 1.1 + (0 if side == 'l' else 1.7)) ** 2, frame=f)


def arm_path(per, side, f, t, P0, P1, P2_, pole=None):
    PO.hand_to(per, side, MO._bez(P0, P1, P2_, ease(t)), pole_world=pole, frame=f)


# precompute arm frames (rest pose at frame 2)
def frame_of(per, side):
    fwd, sd, up = MO._frame(per, side)
    S = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
    return fwd, sd, up, S, MO._arm_len(per, side)


fS = frame_of(sis, 'r'); fB = frame_of(bro, 'l')
sis_head = sis.arm.matrix_world @ PO.pb(sis, 'Head').head + Vector((0, 0, 0.08))

for f in range(1, NF + 1):
    sc.frame_set(f)
    # ---------------- sister
    lean = 2.5 * math.sin(f * 0.19) + (3.0 * ease((f - 40) / 20) if f < W else 0)       # leans in as the race gets close
    hold_pose(sis, f, 'l', f)
    fwd, sd, up, S, L = fS
    grip_r = GC['sister'] + sd * 0.075 - fwd * 0.05
    top = S + up * 0.93 * L + sd * 0.16 * L + fwd * 0.08 * L                          # fist up beside the head
    if f < W:
        hold_pose(sis, f, 'r', f)
        PO.setr(sis, 'spine_02', x=8 + lean * 0.5, z=lean * 0.6, frame=f); PO.setr(sis, 'neck_01', x=4, y=0, frame=f); PO.setr(sis, 'Head', x=4, y=0, z=0, frame=f)
    else:
        t = (f - W) / 11.0
        pole = S + sd * 0.55 * L - fwd * 0.15 * L - up * 0.2 * L                       # elbow out to the side
        if f == W:                                                                      # start the elbow where it really is
            sc.frame_set(W - 1); PO.upd()
            E0 = sis.arm.matrix_world @ PO.pb(sis, 'lowerarm_r').head
            sc.frame_set(f); PO.upd()
            E0 = E0 + (E0 - S) * 0.6                                                   # pole a bit beyond the elbow
        pole = E0.lerp(pole, ease(t / 0.6))
        if t < 1:
            arm_path(sis, 'r', f, t, grip_r, S + fwd * 0.45 * L + sd * 0.1 * L, top + up * 0.04 * L, pole)   # rises in front, tiny overshoot
        else:
            pump = 0.05 * L * math.sin(min((f - W - 11) / 16.0, 1.0) * math.pi * 2) * (1 - ease((f - W - 27) / 10))
            settle = top + up * (0.04 * L * (1 - ease((f - W - 11) / 5)))
            PO.hand_to(sis, 'r', settle + up * pump, pole_world=pole, frame=f)
        u_ = ease(t / 0.8)
        PO.palm_to(sis, 'r', (Vector((0, 0, 0.6)) - sd * 0.8).lerp(-fwd * 0.4 - sd * 0.6, u_), frame=f, amount=0.6 + 0.2 * u_)
        k = ease((f - W) / 4)
        for fn in FINGERS + ('index',):
            PO.setr(sis, f'{fn}_01_r', x=62 + 26 * k, frame=f); PO.setr(sis, f'{fn}_02_r', x=75 + 20 * k, frame=f)
        PO.setr(sis, 'thumb_01_r', x=22 + 30 * k, frame=f); PO.setr(sis, 'thumb_02_r', x=35 + 30 * k, frame=f)
        u = ease((f - W) / 8)
        bounce = 2.5 * math.sin(min((f - W) / 20.0, 1) * math.pi * 3) * (1 - ease((f - W - 20) / 15))
        PO.setr(sis, 'spine_02', x=(8 + 1.5) * (1 - u) - 3 * u + bounce, z=-5 * u, frame=f)
        gl = ease((f - 92) / 8)                                                          # glances at her brother, proud
        PO.setr(sis, 'neck_01', x=4 * (1 - u) - 4 * u, y=-14 * gl, frame=f); PO.setr(sis, 'Head', x=4 * (1 - u) - 6 * u, y=-18 * gl, z=6 * u, frame=f)
    # ---------------- brother
    blean = 2.0 * math.sin(f * 0.23 + 1.0) + (2.5 * ease((f - 40) / 20) if f < W else 2.5 * (1 - ease((f - W) / 10)))
    hold_pose(bro, f, 'r', f)
    turn = ease((f - B) / 9)                                                             # head + chest turn to her
    PO.setr(bro, 'spine_02', x=8 * (1 - turn) + 2 * turn, y=12 * turn, z=blean * 0.6, frame=f)
    PO.setr(bro, 'neck_01', x=4 * (1 - turn), y=20 * turn, frame=f); PO.setr(bro, 'Head', x=4 * (1 - turn) - 2 * turn, y=28 * turn, z=-4 * turn, frame=f)
    fwdb, sdb, upb, Sb, Lb = fB
    P0 = B + 7
    if f < P0:
        hold_pose(bro, f, 'l', f)
    else:
        t = (f - P0) / 10.0
        grip_l = GC['brother'] + sdb * 0.075 - fwdb * 0.05
        Sb_now = bro.arm.matrix_world @ PO.pb(bro, 'upperarm_l').head
        d = (sis_head - Sb_now).normalized()
        Pt = Sb_now + d * 0.86 * Lb - upb * 0.08 * Lb
        pole = Sb_now - upb * 0.6 * Lb + sdb * 0.1 * Lb                                 # elbow down, soft
        if t < 1:
            arm_path(bro, 'l', f, t, grip_l, Sb_now + fwdb * 0.5 * Lb - upb * 0.2 * Lb, Pt + d * 0.05 * Lb, pole)
        else:
            pump = 0.04 * Lb * math.sin(min((f - P0 - 10) / 14.0, 1.0) * math.pi * 2)
            PO.hand_to(bro, 'l', Pt + d * (0.05 * Lb * (1 - ease((f - P0 - 10) / 5)) + pump), pole_world=pole, frame=f)
        PO.hand_aim(bro, 'l', d, w=ease(t) * 0.8, frame=f)
        PO.palm_to(bro, 'l', -upb, frame=f, amount=0.7)
        k = ease((f - P0) / 5)
        for fn in FINGERS:
            PO.setr(bro, f'{fn}_01_l', x=62 + 22 * k, frame=f); PO.setr(bro, f'{fn}_02_l', x=75 + 17 * k, frame=f)
        PO.setr(bro, 'index_01_l', x=62 * (1 - k), frame=f); PO.setr(bro, 'index_02_l', x=75 * (1 - k), frame=f)
        PO.setr(bro, 'thumb_01_l', x=22 + 18 * k, frame=f); PO.setr(bro, 'thumb_02_l', x=35, frame=f)

# ---------------- faces
MO.expr(sis, 1, 'soft'); MO.expr(sis, 50, 'worried'); MO.expr(sis, W, 'laugh_closed'); MO.expr(sis, W + 14, 'grin')
MO.expr(bro, 1, 'soft'); MO.expr(bro, B + 2, 'surprised'); MO.expr(bro, B + 22, 'grin')
MO.gaze(bro, 1, 0, 0); MO.gaze(bro, B - 2, 12, 2); MO.gaze(sis, 1, 0, 0); MO.gaze(sis, 90, -10, 0)
MO.blinks(sis, 1, W - 4, 3); MO.blinks(bro, 1, B - 2, 9)
MO.install_face_handler()

# ---------------- light + camera (slow push in, like the reel)
# Dec 6 look pass (Liyams: "too bright, like a white recording set"): reel = warm late-afternoon sun through the
# doorway + one warm key from the front-left, very little fill -> deep shadows, rich colours, darker corners.
RU.area('window_key', (-2.0, -1.4, 2.0), (0, 0.5, 0.7), 230, 0.7, (1.0, 0.72, 0.45))       # smaller = crisper shadows
RU.area('fill', (1.4, -2.6, 1.4), (0, 0.5, 0.8), 9, 3.0, (1.0, 0.8, 0.6))
sun = bpy.data.lights.new('door_sun', 'SPOT'); sun.energy = 700; sun.color = (1.0, 0.78, 0.42)
sun.spot_size = math.radians(38); sun.spot_blend = 0.25; sun.shadow_soft_size = 0.05
so = bpy.data.objects.new('door_sun', sun); sc.collection.objects.link(so)
so.location = (dx + 1.7, WALL_Y + 0.75, 2.2)                                               # low sun from the hallway's open right side
so.rotation_euler = (Vector((dx - 0.55, WALL_Y + 1.05, 0.6)) - so.location).to_track_quat('-Z', 'Y').to_euler()
sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -0.35
RU.area('hall_fill', (dx + 0.6, WALL_Y + 0.9, 2.3), (dx, WALL_Y + 1.0, 0.5), 14, 0.8, (1.0, 0.85, 0.65))
RU.camera((-0.64, -1.6, 0.86), (0.0, 0.35, 0.6), lens=26, fstop=5.6, focus=(0.0, 0.25, 0.7))
cam = sc.camera
cam.location = (-0.64, -1.6, 0.86); cam.keyframe_insert('location', frame=1)
cam.location = (-0.58, -1.44, 0.85); cam.keyframe_insert('location', frame=NF)
for fc in (cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, 'fcurves') else []):
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'

if os.environ.get('JCHECK'):                       # same pop finder as checks/motion_clip.py
    J = ('hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r', 'foot_l', 'foot_r', 'Head', 'pelvis')
    Pp = {}
    for i in range(1, NF + 1):
        sc.frame_set(i); bpy.context.view_layer.update()
        for per in (bro, sis):
            for j in J:
                Pp.setdefault((per.name, j), []).append((per.arm.matrix_world @ PO.pb(per, j).tail).copy())
    pops = []
    for k, ps in Pp.items():
        for i in range(1, len(ps) - 1):
            jerk = (ps[i + 1] - 2 * ps[i] + ps[i - 1]).length
            if jerk > float(os.environ.get('JT', '0.025')):
                pops.append((jerk, i + 1, k))
    pops.sort(reverse=True)
    for jerk, f, k in pops[:14]:
        print('POP %s %s frame %d jerk %.3f' % (k[0], k[1], f, jerk))
    print('POPS controller_5s %d' % len(pops)); raise SystemExit

if os.environ.get('SAVEBLEND'):
    sc.name = 'controller_5s'; MO.bake_faces_for_save()
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'], copy=True, compress=True); print('SAVED_BLEND controller_5s'); raise SystemExit

RU.reel_look()
os.makedirs(OUT, exist_ok=True)
t1 = time.time()
for f in ([int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(F0, F1 + 1)):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % f)
    bpy.ops.render.render(write_still=True)
print('DONE build %.1fs render %.1fs' % (t1 - T0, time.time() - t1))
