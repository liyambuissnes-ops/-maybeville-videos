"""Handling pack moves (Dec 9, 2026): hands on objects, built on the motions.eat_drink v3 pattern
(hand_prop socket + HOLD_STYLES + keyed hold, the hand steered with _put until the held object lands on its target,
then the arm goes back to the pose it had before). Kept apart from motions.py so other chats can edit that file.
Every move is fn(person(s), f0, ...) so a story beat can call it: dict(f=20, who='mom', do='phone_scroll', until=80, phone='@phone').

Phone (step 1): hold_phone, phone_scroll, phone_type, phone_photo, show_phone, phone_drop_to_lap, phone_call (motions).
Phone axes (props.phone): screen faces local -Y, top = local +Z. Style 'phone': back on the palm, top along the fingers.
"""
import math
import bpy
from mathutils import Vector, Matrix
import pose as PO
import motions as MO
from motions import _fr, _hd, _put, _hold_matrix, hold_item, expr, look_at, ss

MO.HOLD_STYLES.setdefault('phone_end', dict(map=('-T', '-P', 'F'), free='X', along='Z', at=0.2, grip='phone', palm=True))

_HELD = {}      # object name -> dict(per, side, style, con, f_on, f_off)


def _bones(per, side, head=False):
    b = ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side] + \
        ['%s_%s_%s' % (d, i, side) for d in ('thumb', 'index', 'middle', 'ring', 'pinky') for i in ('01', '02')]
    if head:
        b += ['Head', 'neck_01']
    return [x for x in b if x in per.arm.pose.bones]


def _snap(per, bones):
    return {b: PO.pb(per, b).rotation_euler.copy() for b in bones}


def _put_back(per, pose, f):
    for b, v in pose.items():
        pb_ = PO.pb(per, b); pb_.rotation_euler = v; pb_.keyframe_insert('rotation_euler', frame=f)


def _sock(per, side):
    bpy.context.view_layer.update()
    return per.arm.matrix_world @ PO.pb(per, 'hand_prop_' + side).matrix


def _pole(per, side):
    fw, sd, up, S, _ = _fr(per, side)
    return S + fw * 0.3 + sd * 0.22 - up * 0.5


def place(per, side, obj, f, L, tgt, F=None, P=None, T=None, local_pt=(0, 0, 0), pole=None):
    """eat_drink's steering: put the hand_prop socket so the held obj's local_pt lands on tgt, hand turned F/P (or T/P)"""
    sc = bpy.context.scene
    sc.frame_set(f); PO.upd()
    sp = Vector(tgt); pole = pole if pole is not None else _pole(per, side)
    for _ in range(5):
        _put(per, side, f, sock=sp, F=F, P=P, T=T, pole=pole)
        sp = sp + (Vector(tgt) - _sock(per, side) @ L @ Vector(local_pt))
    return sp


def grab(per, side, obj, f, style='phone'):
    """the object is in this hand from frame f (no-op if it already is). -> L (prop matrix in socket space)"""
    h = _HELD.get(obj.name)
    if h and h['per'] == per.name and h['side'] == side and (h['f_off'] is None or h['f_off'] > f):
        return h['L']
    bpy.context.view_layer.update()
    L = _hold_matrix(per, side, obj, style)
    con = obj.constraints.new('CHILD_OF'); con.name = 'held_%s_%s_%d' % (per.name, side, f)
    con.target = per.arm; con.subtarget = 'hand_prop_' + side; con.set_inverse_pending = False
    con.inverse_matrix = L @ obj.matrix_basis.inverted()
    for c in obj.constraints:                           # an earlier hold ends where this one starts
        if c is not con and c.type == 'CHILD_OF':
            c.influence = 0.0; c.keyframe_insert('influence', frame=f)
    con.influence = 0.0; con.keyframe_insert('influence', frame=f - 1)
    con.influence = 1.0; con.keyframe_insert('influence', frame=f)
    PO.grip(per, side, MO.HOLD_STYLES[style]['grip'], frame=f)
    _HELD[obj.name] = dict(per=per.name, side=side, style=style, con=con, L=L, f_on=f, f_off=None, rest=_snap(per, _bones(per, side)))
    return L


def release(obj, f):
    """let go at frame f: the object STAYS where the hand left it (its own transform is keyed to that spot)"""
    h = _HELD.get(obj.name)
    if not h:
        return
    sc = bpy.context.scene
    sc.frame_set(f - 1); bpy.context.view_layer.update()
    M = obj.matrix_world.copy()
    obj.keyframe_insert('location', frame=f - 1); obj.keyframe_insert('rotation_euler', frame=f - 1)
    con = h['con']
    con.influence = 1.0; con.keyframe_insert('influence', frame=f - 1)
    con.influence = 0.0; con.keyframe_insert('influence', frame=f)
    obj.matrix_basis = M
    obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)
    if obj.animation_data and obj.animation_data.action:
        _constant(obj, f)
    h['f_off'] = f
    PO.grip(per_by_name(h['per']), h['side'], 'open', frame=f + 4)


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    try:
        return list(ad.action.fcurves)
    except Exception:
        fcs = []
        for ly in getattr(ad.action, 'layers', []):
            for st in ly.strips:
                for cb in st.channelbags:
                    fcs += list(cb.fcurves)
        return fcs


def _cut(per, bones, f0):
    """a new move takes over these bones: drop the keys an earlier move left AFTER f0 (it was interrupted)"""
    want = set('pose.bones["%s"].rotation_euler' % b for b in bones)
    for fc in _fcurves(per.arm):
        if fc.data_path in want:
            for kp in reversed(list(fc.keyframe_points)):
                if kp.co[0] > f0 + 0.5:
                    fc.keyframe_points.remove(kp)


def _constant(obj, f):
    """step (no slide) between the two keys around a release"""
    fcs = _fcurves(obj)
    for fc in fcs:
        for kp in fc.keyframe_points:
            if abs(kp.co[0] - (f - 1)) < 0.5:
                kp.interpolation = 'CONSTANT'


_PEOPLE = {}


def per_by_name(n):
    return _PEOPLE[n]


def _reg(*people):
    for p in people:
        _PEOPLE[p.name] = p


def _reading_spot(per, side, dist=0.3, drop=0.17, out=0.03):
    """phone centre in front of the chest, screen to the eyes, top tipped away. -> (centre, F up, P screen)"""
    fw, sd, up, S, _ = _fr(per, side); hc, hr = _hd(per)
    c = hc + fw * dist - up * drop + sd * out
    eyes = hc + fw * hr * 0.85 + up * hr * 0.25
    P = (eyes - c).normalized()
    F = (up - P * up.dot(P)).normalized()
    return c, F, P


def _thumb_taps(per, side, f0, f1, every=7, seed=0, big=35):
    k = 0
    for f in range(f0, f1 - 3, every):
        a = big * (0.7 + 0.3 * ((k * 7 + seed) % 3) / 2)
        PO.setr(per, 'thumb_02_' + side, x=10, frame=f)
        PO.setr(per, 'thumb_02_' + side, x=10 + a, frame=f + 2)
        PO.setr(per, 'thumb_02_' + side, x=10, frame=f + 4)
        k += 1


def _breathe(per, side, obj, L, fa, fb, spot, F, P, amp=0.004):
    """keep a held pose alive: tiny drift keys every ~20 frames (never a frozen statue)"""
    n = max(1, (fb - fa) // 20)
    for i in range(1, n):
        f = fa + i * (fb - fa) // n
        d = Vector((0, 0, amp * math.sin(i * 1.7))) + Vector((amp * 0.5 * math.cos(i * 2.3), 0, 0))
        place(per, side, obj, f, L, spot + d, F=F, P=P)


def hold_phone(per, f0, phone, side='r', style='phone'):
    """the phone is simply in the hand from f0 (arm stays as it is). Use before a walk, or when the story starts mid-use."""
    _reg(per)
    grab(per, side, phone, f0, style)


def phone_scroll(per, f0, f1, phone, side='r', look=True, flick=11, up=14, seed=0):
    """one hand: phone comes up in front of the chest, screen to the eyes, head bends to it, the THUMB flicks up the
    screen every `flick` frames; at f1 the arm (and head) are back exactly where they were at f0."""
    _reg(per); sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    bones = _bones(per, side, head=True); before = _snap(per, bones)
    PO.key(per, bones, f0); _cut(per, bones, f0)
    L = grab(per, side, phone, f0)
    fa, fb = f0 + up, f1 - up
    spot, F, P = _reading_spot(per, side)
    place(per, side, phone, fa, L, spot, F=F, P=P)
    _breathe(per, side, phone, L, fa, fb, spot, F, P)
    place(per, side, phone, fb, L, spot, F=F, P=P)
    PO.grip(per, side, 'phone', frame=fa); PO.grip(per, side, 'phone', frame=fb)
    _thumb_taps(per, side, fa + 4, fb, every=flick, seed=seed, big=40)
    if look:
        look_at(per, f0 + 4, spot, dur=10)
        PO.key(per, ['Head', 'neck_01'], fb)
    _put_back(per, before, f1)


def phone_type(per, f0, f1, phone, side='r', up=16, seed=1):
    """both hands: phone a bit lower and closer, the other hand cups the far edge, BOTH thumbs tap in turns"""
    _reg(per); sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    sc.frame_set(f0); PO.upd()
    bones = _bones(per, side, head=True) + _bones(per, o); before = _snap(per, bones)
    PO.key(per, bones, f0); _cut(per, bones, f0)
    L = grab(per, side, phone, f0)
    fa, fb = f0 + up, f1 - up
    spot, F, P = _reading_spot(per, side, dist=0.28, drop=0.22, out=-0.03)
    for f in (fa, fb):
        place(per, side, phone, f, L, spot, F=F, P=P)
        _other_edge(per, o, phone, f, F, P)
    for g in (fa, fb):
        PO.grip(per, side, 'phone', frame=g); PO.grip(per, o, 'phone', frame=g)
    _thumb_taps(per, side, fa + 3, fb, every=8, seed=seed, big=32)
    _thumb_taps(per, o, fa + 7, fb, every=8, seed=seed + 1, big=32)
    look_at(per, f0 + 4, spot, dur=10); PO.key(per, ['Head', 'neck_01'], fb)
    _put_back(per, before, f1)


def _other_edge(per, o, phone, f, F, P, along=0.0):
    """second hand on the phone's far side edge, palm behind it, fingers up its back"""
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update()
    M = phone.matrix_world
    fw, sd, up_, S, _ = _fr(per, o)
    x = M.to_3x3().col[0].normalized()
    if x.dot(sd) < 0:
        x = -x
    edge = M.translation + x * 0.05 + M.to_3x3().col[2].normalized() * along - P * 0.004
    _put(per, o, f, sock=edge, F=F, P=P, pole=_pole(per, o))


def phone_photo(per, f0, phone, side='r', at=None, dur=16, hold=40, shots=2):
    """take a picture: phone up in LANDSCAPE with both hands in front of the face, back of the phone toward `at`
    (a point / '^kid'), screen to the eyes, the thumb taps the shutter; then both arms go back."""
    _reg(per); sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    sc.frame_set(f0); PO.upd()
    bones = _bones(per, side, head=True) + _bones(per, o); before = _snap(per, bones)
    PO.key(per, bones, f0); _cut(per, bones, f0)
    h = _HELD.get(phone.name)
    L = grab(per, side, phone, f0, 'phone' if h else 'phone_end')
    fw, sd, up, S, _ = _fr(per, side); hc, hr = _hd(per)
    look_dir = (Vector(at) - hc).normalized() if at is not None else fw
    eyes = hc + up * hr * 0.9                                   # Head bone head = neck: lift to eye level
    c = eyes + look_dir * 0.36 - up * 0.05
    P = (hc - c).normalized()                                   # screen to the face
    F = (-sd - P * (-sd).dot(P)).normalized()                   # phone top toward the other hand: landscape
    fa, fb = f0 + dur, f0 + dur + hold
    for f in (fa, fb):
        place(per, side, phone, f, L, c, F=F, P=P)
        _other_edge2(per, o, phone, f, P)
        PO.grip(per, side, 'phone', frame=f); PO.grip(per, o, 'phone', frame=f)
    for k in range(shots):
        fk = fa + 10 + k * max(8, (hold - 14) // max(1, shots))
        PO.setr(per, 'thumb_02_' + side, x=10, frame=fk); PO.setr(per, 'thumb_02_' + side, x=48, frame=fk + 2)
        PO.setr(per, 'thumb_02_' + side, x=10, frame=fk + 5)
    look_at(per, f0 + 2, c, dur=10); PO.key(per, ['Head', 'neck_01'], fb)
    expr(per, f0 + 4, 'smile')
    _put_back(per, before, fb + dur)


def _other_edge2(per, o, phone, f, P):
    """landscape: the other hand holds the phone's TOP end"""
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update()
    M = phone.matrix_world; z = M.to_3x3().col[2].normalized()
    end = M.translation + z * 0.06 - P * 0.004
    _put(per, o, f, sock=end, F=-z, P=P, pole=_pole(per, o))


def show_phone(per, other, f0, phone, side='r', dur=22, hold=36):
    """turn the screen to another person: the arm reaches toward them, screen faces their eyes, they look at it"""
    _reg(per, other); sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    bones = _bones(per, side, head=True); before = _snap(per, bones)
    PO.key(per, bones, f0); _cut(per, bones, f0)
    L = grab(per, side, phone, f0)
    fw, sd, up, S, Lr = _fr(per, side); hc, hr = _hd(per); oc, ohr = _hd(other)
    to = oc - S; to.z = 0; d = to.length; to.normalize()
    c = S + to * min(0.5 * Lr * 2.0, max(0.25, d * 0.45)) - up * 0.18
    c.z = max(c.z, min(hc.z, oc.z) - 0.22)
    eyes = oc + (hc - oc).normalized() * ohr * 0.8
    P = (eyes - c).normalized(); F = (up - P * up.dot(P)).normalized()
    fa, fb = f0 + dur, f0 + dur + hold
    place(per, side, phone, fa, L, c, F=F, P=P)
    place(per, side, phone, fb, L, c + Vector((0, 0, 0.004)), F=F, P=P)
    look_at(per, f0 + 2, oc, dur=10); PO.key(per, ['Head', 'neck_01'], fb)
    look_at(other, fa - 4, c, dur=10)
    _put_back(per, before, fb + dur)


def phone_drop_to_lap(per, f0, phone, side='r', face_down=False, dur=16):
    """seated: the hand lowers the phone flat onto the thigh (screen up, or face down), lets go, the arm settles back
    to the lap. The phone stays on the thigh."""
    _reg(per); sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    bones = _bones(per, side); before = _snap(per, bones)
    before = _HELD.get(phone.name, {}).get('rest', before)      # end where the arm was before the phone came up (lap)
    PO.key(per, bones, f0); _cut(per, bones, f0)
    L = grab(per, side, phone, f0)
    fw, sd, up, S, _ = _fr(per, side)
    th = per.arm.matrix_world @ PO.pb(per, 'thigh_' + side).head
    kn = per.arm.matrix_world @ PO.pb(per, 'calf_' + side).head
    spot = th.lerp(kn, 0.55) + up * 0.075 - sd * 0.01
    P = -up if face_down else up
    F = (kn - th); F.z = 0; F.normalize()
    place(per, side, phone, f0 + dur - 4, L, spot + up * 0.05, F=F, P=P)
    place(per, side, phone, f0 + dur, L, spot, F=F, P=P)
    release(phone, f0 + dur + 2)
    _put_back(per, before, f0 + dur + 20)


def phone_call(per, f0, phone, side='r', talk_frames=56, seed=4, dur=18, talk=True):
    """(replaces motions.phone_call, Dec 9: that one popped at the start and tipped the phone's top forward)
    phone comes up past the chest to the ear: screen on the cheek, top at the ear, bottom toward the mouth; head
    tilts into it, talks; then down the same way and the arm is back where it was."""
    _reg(per); sc = bpy.context.scene; sx = 1 if side == 'l' else -1
    sc.frame_set(f0); PO.upd()
    bones = _bones(per, side, head=True); before = _snap(per, bones)
    PO.key(per, bones, f0); _cut(per, bones, f0)
    L = grab(per, side, phone, f0)
    r1 = f0 + dur; t1 = r1 + talk_frames; e1 = t1 + dur
    fw, sd, up, S, _ = _fr(per, side); hc, hr = _hd(per)
    ear = hc + sd * (hr * 1.02 + 0.012) + fw * hr * 0.32 + up * hr * 0.35
    F = (up * 0.8 - fw * 0.55).normalized()                 # bottom of the phone toward the mouth
    P = -sd                                                 # screen against the cheek
    mid = S + fw * 0.26 - up * 0.05 - sd * 0.06             # comes up in front of the chest, never through the shoulder
    Fm = (up * 0.9 + fw * 0.2).normalized(); Pm = (-fw - sd * 0.6).normalized()
    place(per, side, phone, f0 + int(dur * 0.55), L, mid, F=Fm, P=Pm)
    place(per, side, phone, r1, L, ear, F=F, P=P)
    place(per, side, phone, t1, L, ear + up * 0.003, F=F, P=P)
    place(per, side, phone, t1 + int(dur * 0.45), L, mid, F=Fm, P=Pm)
    PO.setr(per, 'Head', z=sx * 7, frame=r1 + 2); PO.setr(per, 'neck_01', z=sx * 3, frame=r1 + 2)
    PO.setr(per, 'Head', z=sx * 7, frame=t1); PO.setr(per, 'neck_01', z=sx * 3, frame=t1)
    if talk:
        MO.talk(per, r1 + 3, t1 - 2, seed=seed, end='smile', nod=True, rate=3.0)
    _put_back(per, before, e1)


MOVES = ['phone_call', 'hold_phone', 'phone_scroll', 'phone_type', 'phone_photo', 'show_phone', 'phone_drop_to_lap']
