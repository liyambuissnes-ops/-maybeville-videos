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
    for b in bones:
        p = pb(per, b); p.keyframe_insert('rotation_euler', frame=frame)
        if loc:
            p.keyframe_insert('location', frame=frame)


def setr(per, bone, x=None, y=None, z=None, frame=None):
    """absolute rotation in degrees (None = keep)"""
    p = pb(per, bone); e = p.rotation_euler
    p.rotation_euler = (math.radians(x) if x is not None else e.x, math.radians(y) if y is not None else e.y, math.radians(z) if z is not None else e.z)
    if frame is not None:
        p.keyframe_insert('rotation_euler', frame=frame)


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


def relax(per, frame=None):
    """natural standing rest: arms close to the body, soft elbows, slightly curled fingers"""
    for s in ('l', 'r'):
        setr(per, 'upperarm_' + s, 3, 0, (-23 if s == 'l' else 23), frame=frame)
        setr(per, 'lowerarm_' + s, 12, 0, 0, frame=frame)
        setr(per, 'hand_' + s, 6, 0, 0, frame=frame)
        curl(per, s, 0.28, 0.2, frame=frame)


# ------------------------------------------------------------------ analytic IK
def to_arm(per, p):
    return per.arm.matrix_world.inverted() @ Vector(p)


def aim_bone(per, bone, target_arm):
    upd()
    p = pb(per, bone)
    M = p.matrix.copy()
    cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    want = (Vector(target_arm) - M.translation).normalized()
    R = cur.rotation_difference(want).to_matrix()
    p.matrix = Matrix.Translation(M.translation) @ (R @ M.to_3x3()).to_4x4()
    upd()


def two_bone(per, upper, lower, end, target_world, pole_world):
    """place the end joint on target_world, middle joint bends towards pole_world. Returns reach shortfall (m)."""
    upd()
    arm = per.arm; B = arm.data.bones
    S = pb(per, upper).matrix.translation.copy()
    L1 = (B[lower].head_local - B[upper].head_local).length
    L2 = (B[end].head_local - B[lower].head_local).length
    T = to_arm(per, target_world); P = to_arm(per, pole_world)
    d = min((T - S).length, (L1 + L2) * 0.999); dr = (T - S).normalized()
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(L1 * L1 - a * a, 0))
    pv = (P - S); pv = (pv - dr * pv.dot(dr)).normalized()
    aim_bone(per, upper, S + dr * a + pv * h)
    aim_bone(per, lower, S + dr * d)
    return (T - S).length - d


def hand_to(per, side, target_world, pole_world=None, frame=None):
    """put the wrist on target (elbow drops down/back by default)"""
    upd()
    sh = per.arm.matrix_world @ pb(per, 'upperarm_' + side).head
    sx = 1 if side == 'l' else -1
    side_w = per.arm.matrix_world.to_3x3() @ Vector((sx, 0, 0))
    back_w = per.arm.matrix_world.to_3x3() @ Vector((0, 1, 0))
    pole = pole_world or (sh + side_w * 0.4 + back_w * 0.3 - Vector((0, 0, 0.4)))
    miss = two_bone(per, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side, target_world, pole)
    if miss > 0.01:
        print('HANDMISS %s %s %.3f frame %s' % (per.name, side, miss, frame))
    if frame is not None:
        key(per, ['upperarm_' + side, 'lowerarm_' + side], frame)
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
        p = pb(per, b); p.rotation_mode = 'XYZ'
