"""5-second test clip 'your mom was never full' (Dec 8): kitchen at night, warm pendant over the table, blue window behind.
Mom slides her plate with the last bite to her son (6), smiles and says she's full; he spears it with his fork and eats it.
Every arm / spine / head bone is keyed EVERY frame by this script (one owner per bone per frame).
render:   blender -b --factory-startup -P kit/scene_mom_last_bite.py -- FRAMES_DIR [START END]
env:      FRAMES=1,60,100 (only these)   SAMPLES=12   JCHECK=1 (glitch scan only)   SAVEBLEND=path.blend"""
import sys, os, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, 'library'); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector, Matrix
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(a[0]) if a else os.path.join(HERE, 'clips', 'mom_last_bite_frames')
F0 = int(a[1]) if len(a) > 1 else 1
NF = 120
F1 = int(a[2]) if len(a) > 2 else NF
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
import tex2 as TX
from palette import CLOTH, HAIR, SKIN

RV2 = os.path.join(LIB, 'rooms_v2'); sys.path.insert(0, RV2)
import light_presets as LP, rk, rooms_home as RH
LP.render_setup(samples=int(os.environ.get('SAMPLES', '12')))
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF
rnd = random.Random(11)

# ================================================================ the room: rooms_v2 'kitchen_night' (Liyams' room library)
spec = RH.build_kitchen_night('night')
CH = 2.65


def _drop(name):                                   # remove the room's own dining corner (we bring our table + people)
    ob = bpy.data.objects.get(name)
    if ob:
        for c in list(ob.children_recursive) + [ob]:
            bpy.data.objects.remove(c, do_unlink=True)


for nm in ('pendant', 'table', 'chair1', 'chair2', 'mug', 'bowl', 'milk', 'candle',
           'herb'):                       # herb pot sat right behind the boy's head and read like a green tuft of hair
    _drop(nm)
R = G.root('dinner')
# night sky IN the window opening (the library's dark garden view read black at this exposure)
WX, WZ, WW, WH, WYB = 0.55, 1.6, 0.95, 0.85, 1.5
G.box(R, 'night_sky', (WW, 0.004, WH), MT.emission('#2f55a0', float(os.environ.get('SKY_K', '1.6')), name='night_glow'), (WX, WYB + 0.11, WZ))
G.ball(R, 'moon', 0.035, MT.emission('#eef2fb', 4.0, name='moon'), (WX + 0.25, WYB + 0.105, WZ + 0.24), seg=16)
for i, (hx, hh) in enumerate(((-0.36, 0.2), (-0.12, 0.13), (0.1, 0.24), (0.33, 0.16))):     # far roofs, darker than the sky
    G.box(R, 'roof', (0.22, 0.003, hh), MT.emission('#14203c', 0.6, name='roofs'), (WX + hx, WYB + 0.1, WZ - WH / 2 + hh / 2))
    if i in (0, 2):
        G.box(R, 'far_window', (0.025, 0.002, 0.03), MT.emission('#ffcf7a', 2.5, name='far_win'), (WX + hx + 0.04, WYB + 0.098, WZ - WH / 2 + hh * 0.55))
# Dec 8 look pass vs the watermelon reel: night window must read BLUE (was black), backsplash not blown out
VIEW_K = float(os.environ.get('VIEW_K', '4.0'))
for mt in bpy.data.materials:
    if mt.name.startswith('view_') and mt.use_nodes:
        for nd in mt.node_tree.nodes:
            if nd.type == 'EMISSION':
                nd.inputs['Strength'].default_value *= VIEW_K
            elif 'Emission Strength' in nd.inputs:
                nd.inputs['Emission Strength'].default_value *= VIEW_K
            elif nd.type == 'BACKGROUND':
                nd.inputs['Strength'].default_value *= VIEW_K
for ob in bpy.data.objects:
    if ob.type == 'LIGHT' and ob.name.startswith('under_cab'):
        ob.data.energy *= 0.4
    if ob.type == 'MESH' and ob.name.startswith('under_cab_light'):
        for sl in ob.material_slots:
            for nd in sl.material.node_tree.nodes:
                if nd.type == 'EMISSION':
                    nd.inputs['Strength'].default_value = 2.5
# our layout: the boy sits under the night window (x 0.55), mom at the left end of the table, facing him
BX = 0.55


def M(x, y, z=0.0):                                # old layout coords -> this room (mirrored in x, moved back)
    return Vector((0.83 - x, y - 0.1, z))


# ================================================================ the table
TXc, TYc = M(0.2, 0.17).xy
P2.dining_table2('table', (TXc, TYc, 0), 0, None, w=0.9, d=0.7, wood='#8a5530')
TOP = 0.75
P2.chair2('chair_boy', tuple(M(0.28, 0.68)), 0, None, wood='#7a4a2a', cushion='#b8483a')
G.box(R, 'booster', (0.36, 0.34, 0.07), MT.weave('#8a6a4a', 120.0, name='booster'), tuple(M(0.28, 0.66, 0.5)), bevel=0.01)
P2.chair2('chair_mom', tuple(M(0.95, 0.15)), 90, None, wood='#7a4a2a', cushion='#b8483a')
mat_fab = MT.weave('#c9b48a', 160.0, name='placemat', bump=0.2)
G.box(R, 'placemat_boy', (0.36, 0.26, 0.003), mat_fab, tuple(M(0.27, 0.36, TOP + 0.0015)))
G.box(R, 'placemat_mom', (0.26, 0.36, 0.003), mat_fab, tuple(M(0.5, 0.12, TOP + 0.0015)))
napkin = MT.gingham('#efe4cf', '#b8483a', freq=22.0, name='napkin')
G.box(R, 'napkin', (0.12, 0.12, 0.006), napkin, tuple(M(0.4, -0.14, TOP + 0.004)), rot=(0, 0, math.radians(-12)))
G.cyl(R, 'cup_boy', 0.035, 0.09, MT.matte('#e9e1cf', 0.6), (BX - 0.22, 0.3, TOP), seg=20)
G.cyl(R, 'milk', 0.031, 0.002, MT.matte('#f6f2ea', 0.7), (BX - 0.22, 0.3, TOP + 0.08), seg=20)
P.mug('mug_mom', tuple(M(0.6, -0.1, TOP)), 0, None, col='#3f5a7a', drink='#4a2a18')
G.cyl(R, 'salt', 0.018, 0.07, MT.matte('#efe8d8', 0.6), tuple(M(0.05, -0.08, TOP)), r2=0.014, seg=12)
G.cyl(R, 'pepper', 0.018, 0.07, MT.matte('#3a2a20', 0.6), tuple(M(0.1, -0.09, TOP)), r2=0.014, seg=12)
# serving dish in the middle: empty, a spoon resting in it (dinner is over)
G.cyl(R, 'dish', 0.13, 0.05, MT.matte('#b8483a', 0.6), tuple(M(-0.06, 0.12, TOP)), r2=0.1, seg=28)
G.cyl(R, 'dish_in', 0.11, 0.004, MT.matte('#e9dcc0', 0.7), tuple(M(-0.06, 0.12, TOP + 0.047)), seg=28)
G.rod(R, tuple(M(-0.09, 0.09, TOP + 0.05)), tuple(M(0.05, 0.0, TOP + 0.09)), 0.008, MT.matte('#c9ccd0', 0.5), 'serving_spoon', seg=8)

# --- mom's plate (moves): plate, blue rim, sauce smear, a few peas, THE last bite
PL = G.root('plate')
G.cyl(PL, 'plate_body', 0.115, 0.016, MT.matte('#efe8d8', 0.55), (0, 0, 0), r2=0.09, seg=40)
G.torus(PL, 'plate_rim', 0.106, 0.005, MT.matte('#3f6a9a', 0.55), (0, 0, 0.015), seg=40, rseg=6)
G.cyl(PL, 'smear', 0.05, 0.002, MT.matte('#9a5a2a', 0.7), (0.02, -0.015, 0.016), seg=20).scale = (1.3, 0.7, 1)
for i in range(4):
    G.ball(PL, 'pea', 0.008, MT.matte('#5f8a3a', 0.6), (-0.04 + i * 0.012, 0.035 + (i % 2) * 0.01, 0.022), seg=8, rings=6)
P0 = M(0.53, 0.12, TOP + 0.004); P1 = Vector((BX + 0.01, 0.23, TOP + 0.004))
PL.location = P0
BITE_OFF = Vector((-0.015, -0.01, 0.03))
bite = G.root('bite')
G.box(bite, 'bite_meat', (0.04, 0.034, 0.026), MT.matte('#8a4a22', 0.75), (0, 0, 0), bevel=0.007, seg=2)
G.box(bite, 'bite_top', (0.03, 0.026, 0.006), MT.matte('#b8622a', 0.7), (0.002, 0, 0.013), bevel=0.003)
# mom's fork, laid on the napkin
G.rod(R, tuple(M(0.36, -0.17, TOP + 0.01)), tuple(M(0.47, -0.1, TOP + 0.01)), 0.005, MT.matte('#c9ccd0', 0.45), 'mom_fork', seg=8)


def make_fork(name):
    F = G.root(name); m = MT.matte('#c9ccd0', 0.45)
    G.box(F, 'handle', (0.012, 0.005, 0.1), m, (0, 0, 0.05), bevel=0.002)
    G.box(F, 'neck', (0.016, 0.004, 0.02), m, (0, 0, 0.11))
    for i in range(3):
        G.box(F, 'tine', (0.0028, 0.003, 0.035), m, (-0.006 + i * 0.006, 0, 0.137))
    return F


fork = make_fork('fork_boy')       # tines toward local +Z, tips at z = 0.155

# ================================================================ pendant lamp over the table (matte shade, warm bulb)
LX, LY = M(0.32, 0.22).xy; SHADE_Z = 1.62
lamp = G.root('our_pendant', (LX, LY, CH))
G.cyl(lamp, 'canopy', 0.05, 0.02, MT.matte('#2f4a38', 0.7), (0, 0, -0.02), seg=16)
G.rod(lamp, (0, 0, -0.02), (0, 0, SHADE_Z - CH + 0.18), 0.004, MT.matte('#1f1c1a', 0.6), 'cord', seg=6)
G.cyl(lamp, 'shade', 0.21, 0.18, MT.matte('#2f5a44', 0.75), (0, 0, SHADE_Z - CH), r2=0.035, cap=False, seg=32)
G.cyl(lamp, 'shade_in', 0.205, 0.175, MT.emission('#ffcf8a', 1.4, name='shade_inside'), (0, 0, SHADE_Z - CH + 0.002), r2=0.032, cap=False, seg=32)
G.ball(lamp, 'bulb', 0.04, MT.emission('#fff0d0', 6.0, name='bulb'), (0, 0, SHADE_Z - CH + 0.04), seg=14)
sp = bpy.data.lights.new('lamp_spot', 'SPOT'); sp.energy = 260; sp.color = (1.0, 0.68, 0.38)
sp.spot_size = math.radians(118); sp.spot_blend = 0.5; sp.shadow_soft_size = 0.06
so = bpy.data.objects.new('lamp_spot', sp); sc.collection.objects.link(so); so.location = (LX, LY, SHADE_Z + 0.02)
pt = bpy.data.lights.new('lamp_up', 'POINT'); pt.energy = 9; pt.color = (1.0, 0.7, 0.42); pt.shadow_soft_size = 0.05
po = bpy.data.objects.new('lamp_up', pt); sc.collection.objects.link(po); po.location = (LX, LY, SHADE_Z + 0.2)   # faint glow on the ceiling

# ================================================================ people
mom = PP.build_person('mom', 'woman', 'bun', 'cardigan', skin=SKIN['light'],
                      colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf', shoe='#5b3b28'),
                      hair_col=HAIR['dark_brown'], expr='soft', loc=tuple(M(0.95, 0.15)), yaw_deg=90)
boy = PP.build_person('boy', 'kid', 'spiky', 'tshirt', skin=SKIN['light'],
                      colors=dict(top='#d9a52a', print='none', bottom=CLOTH['navy'], shoes='socks', sock='#8a8f96'),
                      hair_col=HAIR['brown'], expr='soft', loc=tuple(M(0.28, 0.68)))
PO.relax(mom); MO.sit_chair(mom, -6, tuple(M(0.95, 0.15, 0.45)), yaw=90, dur=2)
PO.relax(boy); MO.sit_chair(boy, -6, tuple(M(0.28, 0.68, 0.535)), yaw=0, dur=2)
sc.frame_set(1); PO.upd()
MO.hold_item(boy, 'r', fork, 'handle', grip='pinch', lean=45)


def ease(t):
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


def eio(t):                                    # softer ease in/out (cosine)
    t = min(max(t, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * t)


# ---------------------------------------------------------------- timing (frames)
PUSH0, PUSH1 = -8, 34          # plate slides (already moving on frame 1: the hook)
LET = 34                       # mom lets go, hand back to the table edge
TALK0, TALK1 = 44, 66          # "I'm full."
STAB0, STAB1 = 68, 80          # boy: fork down into the bite
MOUTH0, MOUTH1 = 94, 101       # fork at the mouth, bite gone at EAT
EAT = 98
BACK1 = 114


def plate_at(f):
    return P0.lerp(P1, eio((f - PUSH0) / (PUSH1 - PUSH0)))


fwd_m = Vector((1, 0, 0)); up = Vector((0, 0, 1))
mom_rest = M(0.7, 0.25, TOP + 0.045)         # left hand resting on the table edge after the push
sc.frame_set(1); PO.upd()
boy_l_rest = Vector((BX + 0.18, 0.4, TOP + 0.04))
boy_r_rest = Vector((BX - 0.12, 0.4, TOP + 0.05))


def fork_tip():
    bpy.context.view_layer.update()
    return fork.matrix_world @ Vector((0, 0, 0.15))


def place_fork(f, tip_target, P, pole, w=1.0, start=None):
    """slide the boy's right wrist until the fork tip lands on tip_target (palm direction P; fingers follow the forearm)"""
    W = tip_target - up * 0.07 + Vector((0, 0.05, 0))
    for _ in range(4):
        Wk = start.lerp(W, w) if start is not None else W
        MO._put(boy, 'r', f, wrist=Wk, P=P, pole=pole, w=1.0)
        W = W + (tip_target - fork_tip()) * (1.0 if start is None else 1.0)


bite_track = {}
for f in range(1, NF + 1):
    sc.frame_set(f); PO.upd()
    pl = plate_at(f); PL.location = pl; PL.keyframe_insert('location', frame=f)
    # ------------------------------------------------ mom
    breath = math.sin(f * 2 * math.pi / 60.0)
    lean = 4 + 20 * ease((f + 8) / 20) * (1 - ease((f - 28) / 16))                            # leans in for the push, sits back
    PO.setr(mom, 'spine_01', x=lean * 0.5 + 0.6 * breath, frame=f); PO.setr(mom, 'spine_02', x=lean * 0.5, frame=f)
    look_son = ease((f - 30) / 12)
    tilt = 4 * ease((f - TALK1) / 10)                                     # soft head tilt while she watches him eat
    PO.setr(mom, 'neck_01', x=8 * (1 - look_son) + 1, y=8 * look_son, frame=f)
    PO.setr(mom, 'Head', x=10 * (1 - look_son) - 2 * look_son, y=14 * look_son, z=-tilt, frame=f)
    fw, sd, upv, S, L = MO._fr(mom, 'l')
    rim = pl + Vector((-0.095, 0.0, 0.022))                              # near-camera back rim of the plate
    grab_w = Vector(rim) + Vector((-0.06, 0.0, 0.035))
    if f <= LET:
        Wt = grab_w; w = 1.0
    else:
        Wt = grab_w.lerp(mom_rest, eio((f - LET) / 14)) + up * 0.04 * math.sin(math.pi * min(1, (f - LET) / 14)); w = 1.0
    PO.hand_to(mom, 'l', Wt, pole_world=S + sd * 0.35 - upv * 0.45 + Vector((-0.1, 0, 0)), frame=f)
    PO.palm_to(mom, 'l', Vector((0, 0, -1)), frame=f)
    PO.hand_aim(mom, 'l', Vector((0.8, 0.45, -0.3)), frame=f)
    # ------------------------------------------------ boy
    bl = math.sin(f * 2 * math.pi / 52.0 + 1.0)
    look_up = ease((f - 40) / 8) * (1 - ease((f - 64) / 6))               # looks up at mom while she talks
    look_down = 1 - look_up
    happy = ease((f - 104) / 8)                                           # looks back up at her, chewing
    PO.setr(boy, 'spine_01', x=2 + 0.5 * bl, frame=f); PO.setr(boy, 'spine_02', x=4 + 3 * ease((f - STAB0) / 8) * (1 - ease((f - 84) / 10)), frame=f)
    hy = 22 * look_up + 18 * happy
    PO.setr(boy, 'neck_01', x=6 * look_down * (1 - happy), y=-hy * 0.4, frame=f)
    PO.setr(boy, 'Head', x=10 * look_down * (1 - happy) - 3 * look_up - 2 * happy, y=-hy * 0.6, z=3 * look_up, frame=f)
    fwb, sdb, upb, Sb, Lb = MO._fr(boy, 'l')
    PO.hand_to(boy, 'l', boy_l_rest + Vector((0, 0, 0.005 * bl)), pole_world=Sb + sdb * 0.3 - upb * 0.5, frame=f)
    PO.palm_to(boy, 'l', Vector((0, 0, -1)), frame=f); PO.hand_aim(boy, 'l', Vector((-0.4, -0.9, -0.1)), frame=f)
    fwr, sdr, upr, Sr, Lr = MO._fr(boy, 'r')
    poler = Sr + sdr * 0.3 - upr * 0.55 - fwr * 0.05
    hc = boy.arm.matrix_world @ PO.pb(boy, 'Head').head; hr = boy.head_r
    mouth = hc + fwr * hr * 1.02 - up * hr * 0.38
    bite_w = pl + BITE_OFF
    Pb = -sdr * 0.8 - up * 0.35; Pm = -sdr * 0.9 + up * 0.15 + fwr * 0.1
    idle_tip = boy_r_rest + Vector((0.03, -0.1, 0.09))
    Pi = -sdr * 0.6 - up * 0.6
    if f < STAB0 - 10:
        tip = idle_tip + Vector((0, 0, 0.004 * bl)); P = Pi
    elif f < STAB0:                                                      # lifts the fork, ready
        k = eio((f - STAB0 + 10) / 10); tip = idle_tip.lerp(bite_w + up * 0.07, k); P = Pi.lerp(Pb, k)
    elif f <= STAB1:                                                     # down into the bite
        k = eio((f - STAB0) / (STAB1 - STAB0)); tip = (bite_w + up * 0.07).lerp(bite_w + up * 0.004, k); P = Pb
    elif f <= MOUTH0:                                                    # arc up to the mouth
        k = eio((f - STAB1) / (MOUTH0 - STAB1)); b0 = bite_w + up * 0.004
        tip = MO._bez(b0, b0 + up * 0.2 + fwr * 0.02, mouth, k); P = Pb.lerp(Pm, k)
    elif f <= MOUTH1:
        tip = mouth; P = Pm
    else:                                                                # back down to rest
        k = eio((f - MOUTH1) / (BACK1 - MOUTH1))
        tip = MO._bez(mouth, mouth - up * 0.1 + fwr * 0.06, idle_tip, k); P = Pm.lerp(Pi, k)
    place_fork(f, tip, P, poler)
    if STAB1 <= f < EAT:
        ft = fork_tip(); fa = (fork.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        bite_track[f] = ft - fa * 0.012
    else:
        bite_track[f] = None
for f in range(1, NF + 1):                    # the bite: on the plate, then on the fork tip, then gone (in his mouth)
    if f < STAB1:
        bite.location = plate_at(f) + BITE_OFF
    elif f < EAT:
        bite.location = bite_track[f]
    else:
        bite.location = bite_track[EAT - 1] or bite.location
    bite.keyframe_insert('location', frame=f)
    for ob in bite.children:
        ob.hide_render = f >= EAT; ob.keyframe_insert('hide_render', frame=f)
for ob in [PL, bite]:
    if ob.animation_data and ob.animation_data.action:
        act = ob.animation_data.action
        fcs = act.fcurves if hasattr(act, 'fcurves') else []
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

# ---------------- faces
MO.expr(mom, 1, 'soft'); MO.expr(mom, 36, 'smile')
MO.talk(mom, TALK0, TALK1, seed=3, end='smile', nod=False, rate=3.0)
MO.expr(mom, TALK1 + 4, 'soft'); MO.expr(mom, 104, eyes='happy', mouth='smile')
MO.gaze(mom, 1, 6, -8); MO.gaze(mom, 32, -4, 0)
MO.blinks(mom, 1, NF, 5, every=(40, 70))
MO.expr(boy, 1, 'soft'); MO.expr(boy, 40, 'surprised'); MO.expr(boy, 50, 'grin'); MO.expr(boy, 66, 'smile')
MO.expr(boy, MOUTH0 - 4, mouth='O'); MO.expr(boy, EAT, mouth='talk_m')
for j, mm in enumerate(('soft', 'talk_m', 'soft', 'talk_m', 'smile', 'talk_m', 'smile')):   # chewing
    MO.expr(boy, EAT + 3 + j * 3, mouth=mm)
MO.expr(boy, 104, eyes='happy')
MO.gaze(boy, 1, 0, -10); MO.gaze(boy, 40, -6, 4); MO.gaze(boy, 64, 0, -10); MO.gaze(boy, 104, -8, 2)
MO.blinks(boy, 1, 38, 9); MO.blinks(boy, 70, 92, 4)
MO.install_face_handler()

# ---------------- light: warm pendant (key) against a blue window (rim), warm under-cabinet corner, tiny warm fill
C_A = Vector((0.98, -1.2, 0.99)); C_B = Vector((0.93, -1.08, 0.98))
L_ = spec['L']; L_['cam'] = tuple(C_A); L_['lamps'] = [Vector((LX, LY, SHADE_Z))]
L_['exposure'] = float(os.environ.get('EXPO', '-0.5'))
LP.apply('night_lamp', L_)

# ---------------- camera: slow push from the front-right, table height (like the dinner reels)
AIM = Vector((0.24, 0.24, 0.96))
RU.camera(tuple(C_A), tuple(AIM), lens=26, fstop=4.0, focus=(0.3, 0.2, 0.95))
cam = sc.camera
for f in range(1, NF + 1):
    k = eio((f - 1) / (NF - 1))
    cam.location = C_A.lerp(C_B, k)
    cam.rotation_euler = (AIM - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.dof.focus_distance = ((Vector((0.3, 0.2, 0.95)) - cam.location).length); cam.data.keyframe_insert('dof.focus_distance', frame=f)

if os.environ.get('PROBE'):                        # what is near the boy's left hand at frame 80
    sc.frame_set(80); bpy.context.view_layer.update()
    tgt = boy.arm.matrix_world @ PO.pb(boy, 'hand_l').head
    print('PROBE hand_l', tuple(round(v, 3) for v in tgt))
    for ob in sc.objects:
        if ob.type == 'MESH' and not ob.name.startswith(('boy', 'mom')):
            near = min((ob.matrix_world @ Vector(c) - tgt).length for c in ob.bound_box)
            if near < 0.12:
                print('PROBE', ob.name, 'parent', ob.parent.name if ob.parent else '-', round(near, 3))
    raise SystemExit

if os.environ.get('JCHECK'):                       # same pop finder as checks/motion_clip.py
    J = ('hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r', 'Head', 'pelvis')
    Pp = {}
    for i in range(1, NF + 1):
        sc.frame_set(i); bpy.context.view_layer.update()
        for per in (mom, boy):
            for j in J:
                Pp.setdefault((per.name, j), []).append((per.arm.matrix_world @ PO.pb(per, j).tail).copy())
        Pp.setdefault(('fork', 'tip'), []).append(fork_tip())
        Pp.setdefault(('plate', 'loc'), []).append(PL.matrix_world.translation.copy())
    pops = []
    for k, ps in Pp.items():
        for i in range(1, len(ps) - 1):
            jerk = (ps[i + 1] - 2 * ps[i] + ps[i - 1]).length
            if jerk > float(os.environ.get('JT', '0.025')):
                pops.append((jerk, i + 1, k))
    pops.sort(reverse=True)
    for jerk, f, k in pops[:20]:
        print('POP %s %s frame %d jerk %.3f' % (k[0], k[1], f, jerk))
    # contact: mom's fingertips vs plate rim while pushing; fork tip vs bite while stabbing
    for i in (1, 10, 20, 30, 34):
        sc.frame_set(i); bpy.context.view_layer.update()
        tipm = mom.arm.matrix_world @ PO.pb(mom, 'middle_02_l').tail
        pl = PL.matrix_world.translation
        print('MOMHAND f%d dist_to_plate_centre %.3f  z_above_table %.3f' % (i, (tipm.xy - pl.xy).length, tipm.z - TOP))
    for i in (STAB1, 86, MOUTH0):
        sc.frame_set(i); bpy.context.view_layer.update()
        print('FORK f%d tip %s bite %s' % (i, tuple(round(v, 3) for v in fork_tip()), tuple(round(v, 3) for v in bite.matrix_world.translation)))
    print('POPS mom_last_bite %d' % len(pops)); raise SystemExit

if os.environ.get('SAVEBLEND'):
    sc.name = 'mom_last_bite'; MO.bake_faces_for_save()
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'], copy=True, compress=True); print('SAVED_BLEND'); raise SystemExit

RU.reel_look()
os.makedirs(OUT, exist_ok=True)
t1 = time.time(); n = 0
for f in ([int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(F0, F1 + 1)):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % f)
    bpy.ops.render.render(write_still=True); n += 1
print('DONE build %.1fs render %.1fs  (%.1f s/frame)' % (t1 - T0, time.time() - t1, (time.time() - t1) / max(n, 1)))
