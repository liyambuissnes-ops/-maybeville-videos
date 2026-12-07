"""Posing helpers for library people (people.py). Euler XYZ per bone, degrees.
Bone rolls: +X = flex (bend forward / curl / knee bend), arms: abduct() raises the arm sideways.
Every helper can key the result (key=frame) so motions are plain keyframes."""
import math
import bpy
from mathutils import Vector, Matrix


def upd():
    bpy.context.view_layer.update()


def pb(per, bone):
    return per.arm.pose.bones[bone]


def key(per, bones, frame, loc=False):
    bones = list(bones) + ['clavicle_' + b[-1] for b in bones if b.startswith('upperarm_') and ('clavicle_' + b[-1]) not in bones]
    for b in bones:
        p = pb(per, b); p.keyframe_insert('rotation_euler', frame=frame)
        if loc:
            p.keyframe_insert('location', frame=frame)


def setr(per, bone, x=None, y=None, z=None, frame=None):
    """absolute rotation in degrees (None = keep)"""
    p = pb(per, bone); e = p.rotation_euler
    p.rotation_euler = (math.radians(x) if x is not None else e.x, math.radians(y) if y is not None else e.y, math.radians(z) if z is not None else e.z)
    if frame is not None:                       # key ONLY the axes this call sets, so moves layer instead of fighting
        for i, v in enumerate((x, y, z)):
            if v is not None:
                p.keyframe_insert('rotation_euler', index=i, frame=frame)


def addr(per, bone, x=0.0, y=0.0, z=0.0):
    p = pb(per, bone); e = p.rotation_euler
    p.rotation_euler = (e.x + math.radians(x), e.y + math.radians(y), e.z + math.radians(z))


def abduct(per, side, deg):
    """raise (+) / lower (-) the whole arm sideways"""
    addr(per, 'upperarm_' + side, z=deg if side == 'l' else -deg)


def curl(per, side, amount=1.0, thumb=None, frame=None):
    """amount 0 = flat open hand, 1 = fist/grip"""
    th = amount if thumb is None else thumb
    for f in ('index', 'middle', 'ring', 'pinky'):
        setr(per, f'{f}_01_{side}', x=62 * amount, frame=frame)
        setr(per, f'{f}_02_{side}', x=75 * amount, frame=frame)
    setr(per, 'thumb_01_' + side, x=22 * th, frame=frame)
    setr(per, 'thumb_02_' + side, x=35 * th, frame=frame)


# Dec 6 hand shapes for HOLDING things: (finger_01, finger_02) curl per finger, thumb (01, 02, swing toward palm z).
# Sized so a handle of ~2 cm radius at the hand_prop socket sits inside the closed fingers.
GRIPS = {
    'power': dict(index=(74, 80), middle=(76, 82), ring=(78, 84), pinky=(80, 86), thumb=(34, 44, 18)),   # bottle, handle, broom, bat
    'cup':   dict(index=(48, 52), middle=(52, 56), ring=(56, 60), pinky=(60, 64), thumb=(22, 26, 24)),   # big mug / glass / jar wrap
    'pinch': dict(index=(42, 48), middle=(52, 62), ring=(66, 76), pinky=(70, 80), thumb=(32, 44, 32)),   # pen, spoon, card, a crayon
    'phone': dict(index=(30, 22), middle=(40, 28), ring=(48, 34), pinky=(52, 38), thumb=(14, 10, 6)),    # flat thing held at the edges
    'hook':  dict(index=(18, 96), middle=(20, 98), ring=(22, 98), pinky=(24, 96), thumb=(6, 6, 0)),      # bag / bucket handle, hanging
    'flat':  dict(index=(4, 4), middle=(4, 4), ring=(5, 5), pinky=(6, 6), thumb=(6, 4, -10)),            # tray, plate, book on the palm
    'fist':  dict(index=(88, 96), middle=(90, 98), ring=(92, 98), pinky=(92, 96), thumb=(40, 55, 30)),
    'open':  dict(index=(8, 8), middle=(8, 8), ring=(10, 10), pinky=(12, 12), thumb=(8, 6, 0)),
}


def grip(per, side, shape='power', frame=None, amount=1.0):
    """pose the fingers of one hand into a holding shape (see GRIPS). amount 0..1 blends from open."""
    g = GRIPS[shape]
    for f in ('index', 'middle', 'ring', 'pinky'):
        a, b = g[f]
        setr(per, f'{f}_01_{side}', x=a * amount, frame=frame)
        setr(per, f'{f}_02_{side}', x=b * amount, frame=frame)
    a, b, sw = g['thumb']
    setr(per, 'thumb_01_' + side, x=a * amount, z=(sw if side == 'l' else -sw) * amount, frame=frame)
    setr(per, 'thumb_02_' + side, x=b * amount, frame=frame)


def twist(per, limb, side, deg, frame=None):
    """turn a limb around its own length. limb: 'forearm' (palm over / under, spread along the forearm by the twist
    bone), 'upperarm', 'thigh', 'hand'. +deg turns the palm / knee outward on the left side (mirrored on the right)."""
    bone = {'forearm': 'hand_', 'hand': 'hand_', 'upperarm': 'upperarm_', 'thigh': 'thigh_'}[limb] + side
    if limb == 'forearm':
        bone = 'lowerarm_' + side
    d = deg if side == 'l' else -deg
    p = pb(per, bone); p.rotation_euler.y += math.radians(d)
    if frame is not None:
        p.keyframe_insert('rotation_euler', index=1, frame=frame)


def relax(per, frame=None):
    """natural standing rest, matched to the reference reels: arms hang straight down CLOSE to the body with only a
    soft elbow, palms face the thighs, the wrist continues the line of the forearm (no tray-hands), fingers loosely
    curled. Left and right are exactly symmetric. The arm values are solved once in the rest pose
    (forearm twist so the palm faces the leg, wrist aimed down the arm) and cached on the armature."""
    cache = per.arm.get('relax_arm')
    if cache is None:
        cache = _solve_relax(per)
    vals = list(cache)
    i = 0
    for s in ('l', 'r'):
        for b in ('clavicle_', 'upperarm_', 'lowerarm_', 'hand_'):
            pb(per, b + s).rotation_euler = (vals[i], vals[i + 1], vals[i + 2]); i += 3
            if frame is not None:
                pb(per, b + s).keyframe_insert('rotation_euler', frame=frame)
        curl(per, s, 0.3, 0.22, frame=frame)


def _solve_relax(per):
    keep = {p.name: (p.rotation_mode, tuple(p.rotation_euler), tuple(p.location)) for p in per.arm.pose.bones}
    mw = per.arm.matrix_world.copy()
    for p in per.arm.pose.bones:
        p.rotation_euler = (0, 0, 0); p.location = (0, 0, 0)
    upd()
    out = []
    M = per.arm.matrix_world.to_3x3()
    for s, sx, ux, el in (('l', 1, 2.5, 11.5), ('r', -1, 2.5, 11.5)):   # Dec 6: exactly symmetric (Liyams)
        side = M @ Vector((sx, 0, 0)); fwd = M @ Vector((0, -1, 0))
        setr(per, 'clavicle_' + s, 0, 0, 0)
        setr(per, 'upperarm_' + s, ux, 0, -sx * 22)
        setr(per, 'lowerarm_' + s, el, 0, 0)
        setr(per, 'hand_' + s, 0, 0, 0)
        upd()
        palm_to(per, s, -side + fwd * 0.15)                       # palm towards the thigh
        upd()
        lb = pb(per, 'lowerarm_' + s)
        fa = (per.arm.matrix_world.to_3x3() @ (lb.matrix.to_3x3() @ Vector((0, 1, 0)))).normalized()
        hand_aim(per, s, fa + fwd * 0.08 - side * 0.04)            # wrist continues the forearm, a hair forward
        upd()
        for b in ('clavicle_', 'upperarm_', 'lowerarm_', 'hand_'):
            out += list(pb(per, b + s).rotation_euler)
    for p in per.arm.pose.bones:
        m, r, l = keep[p.name]; p.rotation_euler = r; p.location = l
    upd()
    per.arm['relax_arm'] = out
    return out


# ------------------------------------------------------------------ analytic IK
def to_arm(per, p):
    return per.arm.matrix_world.inverted() @ Vector(p)


def aim_bone(per, bone, target_arm):
    upd()
    p = pb(per, bone)
    old = p.rotation_euler.copy()                 # keep the euler continuous with the previous pose (no 360 spins between keys)
    M = p.matrix.copy()
    cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    want = (Vector(target_arm) - M.translation).normalized()
    R = cur.rotation_difference(want).to_matrix()
    p.matrix = Matrix.Translation(M.translation) @ (R @ M.to_3x3()).to_4x4()
    upd()
    if p.rotation_mode in ('XYZ', 'XZY', 'YXZ', 'YZX', 'ZXY', 'ZYX'):
        p.rotation_euler = p.rotation_euler.to_matrix().to_euler(p.rotation_mode, old)


def two_bone(per, upper, lower, end, target_world, pole_world, soft=False):
    """place the end joint on target_world, middle joint bends towards pole_world. Returns reach shortfall (m).
    soft=True (arms): the joint never snaps fully straight - it eases towards ~96% of full reach like a real elbow."""
    upd()
    arm = per.arm; B = arm.data.bones
    S = pb(per, upper).matrix.translation.copy()
    L1 = (B[lower].head_local - B[upper].head_local).length
    L2 = (B[end].head_local - B[lower].head_local).length
    T = to_arm(per, target_world); P = to_arm(per, pole_world)
    Lm = L1 + L2; d = (T - S).length
    if soft:
        ds, dm = 0.84 * Lm, 0.965 * Lm
        if d > ds:
            d = ds + (dm - ds) * (1 - math.exp(-(d - ds) / (dm - ds)))
    d = min(d, Lm * 0.999); dr = (T - S).normalized()
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(L1 * L1 - a * a, 0))
    pv = (P - S); pv = (pv - dr * pv.dot(dr)).normalized()
    aim_bone(per, upper, S + dr * a + pv * h)
    aim_bone(per, lower, S + dr * d)
    return (T - S).length - d


def shoulder_for(per, side, target_world, frame=None):
    """real shoulders move: the collarbone lifts when the hand goes above the shoulder and rolls forward when
    the hand reaches far out in front (arms raised with a dead-still shoulder look robotic)"""
    sx = 1 if side == 'l' else -1
    setr(per, 'clavicle_' + side, 0, 0, 0); upd()
    S = per.arm.matrix_world @ pb(per, 'upperarm_' + side).head
    T = Vector(target_world)
    B = per.arm.data.bones
    Lm = (B['lowerarm_' + side].head_local - B['upperarm_' + side].head_local).length + \
         (B['hand_' + side].head_local - B['lowerarm_' + side].head_local).length
    Lm *= per.arm.matrix_world.to_scale().x
    fwd = per.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
    up = max(0.0, min(1.0, (T.z - S.z + 0.05) / (0.45 * Lm)))
    far = max(0.0, min(1.0, ((T - S).length - 0.75 * Lm) / (0.35 * Lm))) * max(0.0, (T - S).normalized().dot(fwd) + 0.3)
    setr(per, 'clavicle_' + side, 15 * up ** 1.3, 0, -sx * 11 * min(1.0, far), frame=frame)
    upd()


def hand_to(per, side, target_world, pole_world=None, frame=None, shoulder=True):
    """put the wrist on target (elbow drops down/back by default), shoulder follows, elbow never locks"""
    upd()
    if shoulder:
        shoulder_for(per, side, target_world)
    sh = per.arm.matrix_world @ pb(per, 'upperarm_' + side).head
    sx = 1 if side == 'l' else -1
    side_w = per.arm.matrix_world.to_3x3() @ Vector((sx, 0, 0))
    back_w = per.arm.matrix_world.to_3x3() @ Vector((0, 1, 0))
    T = Vector(target_world)
    hi = max(0.0, min(1.0, (T.z - sh.z + 0.1) / 0.4))       # hand up high: elbow goes out to the side, not back
    pole = pole_world or (sh + side_w * (0.4 + 0.3 * hi) + back_w * 0.3 * (1 - hi) - Vector((0, 0, 0.4 * (1 - hi))))
    miss = two_bone(per, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side, target_world, pole, soft=True)
    if miss > 0.04:
        print('HANDMISS %s %s %.3f frame %s' % (per.name, side, miss, frame))
    if frame is not None:
        key(per, ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side], frame)
    return miss


def foot_to(per, side, target_world, pole_world=None, frame=None):
    upd()
    hp = per.arm.matrix_world @ pb(per, 'thigh_' + side).head
    fwd = per.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
    pole = pole_world or (hp + fwd * 0.8)
    miss = two_bone(per, 'thigh_' + side, 'calf_' + side, 'foot_' + side, target_world, pole)
    if frame is not None:
        key(per, ['thigh_' + side, 'calf_' + side], frame)
    return miss


def matrices_to_euler(per, bones):
    """after aim/two_bone (which set pose matrices) make sure the euler values are stored (for keying)"""
    for b in bones:
        p = pb(per, b)


def palm_to(per, side, dir_world, frame=None, amount=1.0):
    """twist the forearm (about its own length) so the palm faces dir_world. Palm normal = hand local +Z."""
    upd()
    lb = pb(per, 'lowerarm_' + side); hb = pb(per, 'hand_' + side)
    Mw = per.arm.matrix_world
    a = (Mw.to_3x3() @ (lb.matrix.to_3x3() @ Vector((0, 1, 0)))).normalized()
    n = (Mw.to_3x3() @ (hb.matrix.to_3x3() @ Vector((0, 0, 1)))).normalized()
    # Dec 6: hand bones are NOT mirrored - local +Z is the palm on BOTH hands (old right-hand flip turned that palm outward)
    d = Vector(dir_world).normalized()
    n_p = (n - a * n.dot(a)); d_p = (d - a * d.dot(a))
    if n_p.length < 1e-4 or d_p.length < 1e-4:
        return
    n_p.normalize(); d_p.normalize()
    ang = math.atan2(a.dot(n_p.cross(d_p)), n_p.dot(d_p)) * amount
    old = lb.rotation_euler.copy()
    R = old.to_matrix() @ Matrix.Rotation(ang, 3, 'Y')
    lb.rotation_euler = R.to_euler(lb.rotation_mode, old)
    if frame is not None:
        lb.keyframe_insert('rotation_euler', frame=frame)


def hand_orient(per, side, fingers_world, palm_world, frame=None, w=1.0):
    """turn the whole hand: fingers point along fingers_world, palm faces palm_world. The twist part also rolls the
    lower forearm (twist bone driver), so palm-up / palm-down reads like a real forearm, not a wrung wrist."""
    upd()
    hb = pb(per, 'hand_' + side); Ai = per.arm.matrix_world.inverted().to_3x3()
    Y = (Ai @ Vector(fingers_world)).normalized(); Z = Ai @ Vector(palm_world)
    Z = (Z - Y * Z.dot(Y)).normalized(); X = Y.cross(Z)
    M = Matrix((X, Y, Z)).transposed().to_4x4(); M.translation = hb.matrix.translation
    old = hb.rotation_euler.copy()
    hb.matrix = M; upd()
    if w < 1.0:
        q = old.to_quaternion().slerp(hb.rotation_euler.to_quaternion(), max(0.0, w))
        hb.rotation_euler = q.to_euler(hb.rotation_mode, old)
    if frame is not None:
        hb.keyframe_insert('rotation_euler', frame=frame)


def hand_aim(per, side, dir_world, w=1.0, frame=None):
    """turn the hand (wrist) so its length (fingers) runs along dir_world; w blends from the current wrist pose"""
    upd()
    hb = pb(per, 'hand_' + side)
    old = hb.rotation_euler.copy()
    tip = hb.matrix.translation + per.arm.matrix_world.inverted().to_3x3() @ Vector(dir_world).normalized() * 0.2
    aim_bone(per, 'hand_' + side, tip)
    if w < 1.0:
        q = old.to_quaternion().slerp(hb.rotation_euler.to_quaternion(), max(0.0, w))
        hb.rotation_euler = q.to_euler(hb.rotation_mode, old)
    if frame is not None:
        hb.keyframe_insert('rotation_euler', frame=frame)
