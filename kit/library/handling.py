"""Handling pack moves (Dec 9, 2026): hands on objects, built on the motions.eat_drink v3 pattern
(hand_prop socket + HOLD_STYLES + keyed hold, the hand steered with _put until the held object lands on its target,
then the arm goes back to the pose it had before). Kept apart from motions.py so other chats can edit that file.
Every move is fn(person(s), f0, ...) so a story beat can call it: dict(f=20, who='mom', do='phone_scroll', until=80, phone='@phone').

Phone (step 1): hold_phone, phone_scroll, phone_type, phone_photo, show_phone, phone_drop_to_lap, phone_call (motions).
Phone axes (props.phone): screen faces local -Y, top = local +Z. Style 'phone': back on the palm, top along the fingers.
"""
import math
import bpy
from mathutils import Vector, Matrix, Euler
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
    fcs = PO._fcs(per.arm)
    for b, v in pose.items():
        pb_ = PO.pb(per, b); e = v.copy(); prev = PO._prev_euler(per, b, f, fcs)
        if prev is not None and len(pb_.rotation_mode) == 3:
            e = PO.near_euler(Euler(tuple(e), pb_.rotation_mode), prev)                 # Dec 11: back the short way (a flipped euler swung the arm out)
        pb_.rotation_euler = e; pb_.keyframe_insert('rotation_euler', frame=f)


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
    sp = Vector(tgt); pole = pole if pole is not None else _pole(per, side); best = None
    for _ in range(5):
        _put(per, side, f, sock=sp, F=F, P=P, T=T, pole=pole)
        err = Vector(tgt) - _sock(per, side) @ L @ Vector(local_pt)
        if best is not None and err.length >= best[0] - 1e-4:          # out of reach: corrections only run away
            break
        best = (err.length, sp.copy()); sp = sp + err
    _put(per, side, f, sock=best[1], F=F, P=P, T=T, pole=pole)        # keep the closest try (keys it again)
    if best[0] > 0.04:
        print('PLACEMISS %s %s %.3f frame %s' % (per.name, side, best[0], f))
    return best[1]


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
    sc_ = bpy.context.scene; fr_ = sc_.frame_current
    sc_.frame_set(f - 1)
    for c in obj.constraints:                           # an earlier hold ends where this one starts: full until f-1,
        if c is not con and c.type == 'CHILD_OF':       # off at f (Dec 10: keying only the 0 faded it out over the
            v = c.influence                             # whole scene and the object slid out of the giver's hand)
            c.influence = v; c.keyframe_insert('influence', frame=f - 1)
            c.influence = 0.0; c.keyframe_insert('influence', frame=f)
    sc_.frame_set(fr_)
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


def phone_call(per, f0, phone, side='r', talk_frames=56, seed=4, dur=28, talk=True):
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


# =========================================================================== STEP 2: kids, babies, care (Dec 9)
def _H(per):
    """head frame now: centre C, X = their left, Y = up, Z = where the face looks, head radius"""
    bpy.context.view_layer.update()
    M = per.arm.matrix_world @ PO.pb(per, 'Head').matrix
    R = M.to_3x3().normalized(); hr = per.head_r
    return M.translation + R.col[1] * hr, R.col[0].normalized(), R.col[1].normalized(), R.col[2].normalized(), hr


def _bw(per, bone, tail=False):
    pb_ = PO.pb(per, bone)
    return per.arm.matrix_world @ (pb_.tail if tail else pb_.head)


def _axes(per):
    """body: forward, left, up (from the root's yaw)"""
    A3 = per.arm.matrix_world.to_3x3().normalized()
    fw = A3 @ Vector((0, -1, 0)); fw.z = 0; lf = A3 @ Vector((1, 0, 0)); lf.z = 0
    return fw.normalized(), lf.normalized(), Vector((0, 0, 1))


def _yawM(fwd, loc):
    """root matrix facing fwd (kit: local -Y = front)"""
    y = math.atan2(fwd.x, -fwd.y)
    return Matrix.Translation(loc) @ Matrix.Rotation(y, 4, 'Z')


def _hipz(per):
    return per.arm.data.bones['thigh_l'].head_local.z * per.arm.matrix_world.to_scale().z


def _key_root(per, f, M, prev=None):
    """key the root to world matrix M (no parent): location + rotation, euler kept continuous"""
    a = per.arm
    loc, rot, _ = M.decompose()
    a.location = loc; a.rotation_euler = rot.to_euler('XYZ', prev or a.rotation_euler)
    a.keyframe_insert('location', frame=f); a.keyframe_insert('rotation_euler', frame=f)
    return a.rotation_euler.copy()


def _attach(kid, adult, bone, f):
    """kid follows the adult's bone from frame f on, from exactly where it is at f (no jump)"""
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update()
    T = adult.arm.matrix_world @ PO.pb(adult, bone).matrix
    W = kid.arm.matrix_world.copy(); B = kid.arm.matrix_basis.copy()
    con = kid.arm.constraints.new('CHILD_OF'); con.name = 'on_%s_%d' % (adult.name, f)
    con.target = adult.arm; con.subtarget = bone; con.set_inverse_pending = False
    con.inverse_matrix = T.inverted() @ W @ B.inverted()
    con.influence = 0.0; con.keyframe_insert('influence', frame=f - 1)
    con.influence = 1.0; con.keyframe_insert('influence', frame=f)
    kid.arm.keyframe_insert('location', frame=f); kid.arm.keyframe_insert('rotation_euler', frame=f)
    return con


def _skin(per, pt, out, gap=0.0):
    """point on per's skin (every mesh of the person as posed now, hair + clothes too): a ray from outside along -out
    toward pt; + out * gap. Use it for a hand ON a body (back, cheek, belly) instead of a guessed offset from a bone.
    Dec 11: = motions._skin_pt (the old copy capped the ray at 0.8 mesh units and missed scaled head meshes)."""
    return MO._skin_pt(per, pt, out, gap)


def _clear_range(per, bones, fa, fb):
    want = set('pose.bones["%s"].rotation_euler' % b for b in bones)
    for fc in _fcurves(per.arm):
        if fc.data_path in want:
            for kp in reversed(list(fc.keyframe_points)):
                if fa - 0.5 < kp.co[0] < fb + 0.5:
                    fc.keyframe_points.remove(kp)


ARMS = ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r']
LEGS = ['thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']


def _hip_M(adult, kid, side):
    """world root matrix for a kid sitting on the adult's hip (side), chest against the adult's side, facing in"""
    fw, lf, up = _axes(adult); sd = lf if side == 'l' else -lf
    pel = _bw(adult, 'pelvis')
    kp = pel + sd * 0.2 + fw * 0.13 + up * 0.16
    kf = -(sd * 0.85 + fw * 0.55); kf.z = 0; kf.normalize()
    M = _yawM(kf, Vector((0, 0, 0)))
    return Matrix.Translation(kp - M.to_3x3() @ Vector((0, 0, _hipz(kid)))) @ M, kp, kf


def _hip_pose(adult, kid, side, f, hroll=0.0, lean=0.0):
    """kid limbs straddling the hip + adult arms holding: keyed at f (positions measured at f)"""
    sc = bpy.context.scene; sc.frame_set(f); PO.upd()
    fw, lf, up = _axes(adult); sd = lf if side == 'l' else -lf; o = 'r' if side == 'l' else 'l'
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(kid, 'thigh_' + s, x=62, y=0, z=sx * 42, frame=f); PO.setr(kid, 'calf_' + s, x=78, frame=f)
        PO.setr(kid, 'foot_' + s, x=-20, frame=f)
    PO.setr(kid, 'spine_01', x=8, frame=f); PO.setr(kid, 'Head', x=4, z=hroll, frame=f); PO.setr(kid, 'spine_03', z=lean, frame=f)   # Dec 11: head tips off his
    PO.upd()
    sh = _bw(adult, 'upperarm_' + side); chest = _bw(adult, 'spine_03') + fw * 0.11
    kfw, klf, _ = _axes(kid)
    ksl = _bw(kid, 'upperarm_l')
    PO.hand_to(kid, 'l', sh - up * 0.02 + fw * 0.03, pole_world=ksl - up * 0.4 - kfw * 0.2, frame=f); PO.curl(kid, 'l', 0.5, frame=f)
    co = (sd + fw * 0.5).normalized()                                    # adult's chest on the kid's side
    ksr = _bw(kid, 'upperarm_r')
    PO.hand_to(kid, 'r', _skin(adult, chest - fw * 0.11 + up * 0.02, co, gap=0.03), pole_world=ksr - up * 0.45 + kfw * 0.1, frame=f)
    PO.curl(kid, 'r', 0.4, frame=f)
    kh = _bw(kid, 'thigh_l').lerp(_bw(kid, 'thigh_r'), 0.5)
    # Dec 11: the holding hand went to a guessed point under her thighs (forearm 5.4 cm in her waist): cup her on the skin
    PO.hand_to(adult, side, _skin(kid, kh + fw * 0.02, -up, gap=0.05), pole_world=sh + sd * 0.25 - up * 0.9 - fw * 0.15, frame=f)   # elbow down by his hip
    PO.palm_to(adult, side, up, frame=f)
    PO.curl(adult, side, 0.35, frame=f)
    # free hand rests on the kid's leg that crosses the adult's front (reaching round the back goes through the kid)
    kn = max(('l', 'r'), key=lambda s: _bw(kid, 'calf_' + s).dot(fw))
    knee = _bw(kid, 'thigh_' + kn).lerp(_bw(kid, 'calf_' + kn), 0.7)
    lo = (up * 0.8 + fw * 0.4).normalized()
    PO.hand_to(adult, o, _skin(kid, knee, lo, gap=0.035), frame=f)
    PO.palm_to(adult, o, -lo, frame=f); PO.curl(adult, o, 0.35, frame=f)


def _hip_search(adult, kid, side, M, f):
    """Dec 11: measured hip seat: try her a little further out on his hip and her head rolled away (cheeks met), keep
    the clearest (bodies + 2.5 cm between heads, scan's own tests). Leaves her root keyed at f. Returns (M, hroll)."""
    fw_, lf_, _ = _axes(adult); sd = lf_ if side == 'l' else -lf_; best = None
    for ln in (0, 10, -10, 18, -18, 26, -26):       # her upper back leans away too (the neck alone stops at 15 deg)
        for hr in (0, 15, -15):                     # her head tips away (neck roll limit 15)
            for out in (0.0, 0.04, 0.08, 0.12, 0.16):
                _key_root(kid, f, Matrix.Translation(sd * out) @ M)
                _hip_pose(adult, kid, side, f, hroll=hr, lean=ln)
                d = max(MO._part_depth(adult, kid, f)[0], MO._part_depth(kid, adult, f)[0])
                d += max(0.0, 0.025 - MO._head_gap(kid, adult, f)) * 4 + out * 0.1 + (abs(hr) + abs(ln)) * 0.0003
                if best is None or d < best[0]:
                    best = (d, out, hr, ln)
    Mb = Matrix.Translation(sd * best[1]) @ M
    _key_root(kid, f, Mb)
    return Mb, (best[2], best[3])


def carry_on_hip(adult, kid, f0, f1=None, side='l', every=6):
    """kid on the adult's hip: straddling it, chest against the adult's side, one arm round the adult's shoulder;
    the adult's arm under the kid's bottom, the other hand on the kid's back. Follows a walk (call after the walk)."""
    _reg(adult, kid); sc = bpy.context.scene
    f1 = f1 or f0
    sc.frame_set(f0); PO.upd()
    M, _, _ = _hip_M(adult, kid, side)
    M, hroll = _hip_search(adult, kid, side, M, f0)
    _attach(kid, adult, 'pelvis', f0)
    _clear_range(adult, ARMS, f0, f1)
    for f in list(range(f0, f1, every)) + [f1]:
        _hip_pose(adult, kid, side, f, hroll=hroll[0], lean=hroll[1])
    expr(kid, f0, 'soft')


def kid_on_shoulders(adult, kid, f0, f1, **kw):
    """= motions.shoulder_ride (009 chat): kid on the adult's shoulders, his hands on her shins"""
    return MO.shoulder_ride(adult, kid, f0, f1, **kw)


def spin_kid(adult, kid, f0, **kw):
    """= motions.swing_round"""
    return MO.swing_round(adult, kid, f0, **kw)


def sit_on_lap(adult, kid, f0, f1=None, every=12, hug=True):
    """adult already seated: the kid sits on the adult's thighs facing the same way, legs over the knees,
    leaning back on the chest; the adult's arms wrap round the kid's belly and the head tips to one side"""
    _reg(adult, kid); sc = bpy.context.scene
    f1 = f1 or f0
    sc.frame_set(f0); PO.upd()
    fw, lf, up = _axes(adult)
    lap = (_bw(adult, 'thigh_l').lerp(_bw(adult, 'calf_l'), 0.5) + _bw(adult, 'thigh_r').lerp(_bw(adult, 'calf_r'), 0.5)) / 2
    kp = lap + up * 0.085 + fw * 0.07                              # on the front of the thighs: head clear of the chest
    M = _yawM(fw, Vector((0, 0, 0)))
    M = Matrix.Translation(kp - M.to_3x3() @ Vector((0, 0, _hipz(kid)))) @ M
    _key_root(kid, f0, M)
    # Dec 11: measured legs + seat (before she is attached). Her shins hung straight down through his (6.6 cm): bend
    # her knees less / sit her legs a little wider until they clear his; then lift her until her thighs sit ON his.
    legs_ = ('calf_l', 'calf_r', 'foot_l', 'foot_r')
    leg = (8, 72)
    for cz, cx in ((8, 72), (8, 56), (14, 56), (8, 42), (14, 42), (20, 42), (14, 30), (20, 30), (24, 20)):
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'thigh_' + s, x=84, y=0, z=sx * cz, frame=f0); PO.setr(kid, 'calf_' + s, x=cx, frame=f0)
        leg = (cz, cx)
        if MO._part_depth(kid, adult, f0, legs_)[0] < 0.03:
            break
    for lift in (0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06):
        _key_root(kid, f0, Matrix.Translation(up * lift) @ M)
        if MO._part_depth(kid, adult, f0, ('thigh_l', 'thigh_r', 'pelvis'))[0] < 0.03:
            break
    _attach(kid, adult, 'pelvis', f0)
    _clear_range(adult, ARMS + ['Head', 'neck_01'], f0, f1)
    for f in list(range(f0, f1, every)) + [f1]:
        sc.frame_set(f); PO.upd()
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'thigh_' + s, x=84, y=0, z=sx * leg[0], frame=f); PO.setr(kid, 'calf_' + s, x=leg[1], frame=f)
            PO.setr(kid, 'upperarm_' + s, x=12, z=-sx * 12, frame=f); PO.setr(kid, 'lowerarm_' + s, x=40, frame=f)
        PO.setr(kid, 'spine_01', x=3, frame=f)
        PO.upd()
        if hug:
            kfw, klf, _ = _axes(kid); belly = _bw(kid, 'spine_01')
            for s, sx in (('l', 1), ('r', -1)):
                PO.hand_to(adult, s, MO._skin_pt(kid, belly + klf * sx * 0.05 + up * 0.03 * sx, kfw, gap=0.045), frame=f)
                PO.palm_to(adult, s, -kfw, frame=f); PO.curl(adult, s, 0.3, frame=f)
        PO.setr(adult, 'Head', z=10, x=6, frame=f); PO.setr(adult, 'neck_01', z=4, frame=f)
    expr(kid, f0, 'smile'); expr(adult, f0, 'soft')


def lift_overhead(adult, kid, f0, dur=30, hold=40, down=True, wobble=8.0):
    """'airplane': the kid stands right in front of the adult, FACING AWAY (same way, ~0.35 m); hands at the kid's ribs, the
    kid swings up overhead, lying flat face down, arms out, legs back; a little flying wobble; then back down."""
    _reg(adult, kid); sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    fw, lf, up = _axes(adult)
    M0 = kid.arm.matrix_world.copy(); sp_l = kid.arm.data.bones['spine_02'].head_local.z * kid.arm.matrix_world.to_scale().z
    hd = _bw(adult, 'Head')
    shm = (_bw(adult, 'upperarm_l') + _bw(adult, 'upperarm_r')) / 2
    top = shm + up * 0.52 + fw * 0.46                               # up + out; held at the belly/hips (in reach)
    R1 = Matrix((up.cross(fw), up, fw)).transposed()               # kid: X = up x fw, Y(back) = up, Z(head) = fw
    M1 = Matrix.Translation(top - R1 @ Vector((0, 0, sp_l))) @ R1.to_4x4()
    q0, q1 = M0.to_quaternion(), M1.to_quaternion()
    c0 = M0 @ Vector((0, 0, sp_l)); mid = _bw(adult, 'spine_03') + fw * 0.68 + up * 0.25
    RCH = 16                                                         # hands reach in first, the lift starts after
    fl = f0 + RCH
    f_up, f_hold, f_end = fl + dur, fl + dur + hold, fl + dur + hold + (dur if down else 0)
    before = _snap(adult, ARMS + ['Head', 'neck_01']); hand0 = {s: _bw(adult, 'hand_' + s) for s in ('l', 'r')}
    prev = _key_root(kid, f0, M0)
    for f in range(fl, f_end + 1):
        if f <= f_up:
            t = ss(0, 1, (f - fl) / dur); c = MO._bez(c0, mid, top, t); q = q0.slerp(q1, t)
        elif f <= f_hold:
            w = math.sin((f - f_up) / 14.0) * min(1, (f - f_up) / 8) * min(1, (f_hold - f) / 8)
            c = top + up * 0.03 * math.sin((f - f_up) / 9.0) * min(1, (f - f_up) / 8) * min(1, (f_hold - f) / 8)
            q = (Matrix.Rotation(math.radians(wobble * w), 3, fw) @ q1.to_matrix()).to_quaternion()
        else:
            t = ss(0, 1, (f - f_hold) / dur); c = MO._bez(top, mid, c0, t); q = q1.slerp(q0, t)
        R = q.to_matrix()
        prev = _key_root(kid, f, Matrix.Translation(c - R @ Vector((0, 0, sp_l))) @ R.to_4x4(), prev)
    for f, k in ((fl, 0.0), (f_up, 1.0), (f_hold, 1.0), (f_end, 0.0)):
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'upperarm_' + s, x=-10 * k, z=-sx * 80 * k, frame=f); PO.setr(kid, 'lowerarm_' + s, x=10 * k, frame=f)
        PO.setr(kid, 'Head', x=-30 * k, frame=f)
    lu, ld = fl + int(dur * 0.55), f_hold + int(dur * 0.85)            # legs hang straight until the kid is above the
    for f, k in ((fl, 0.0), (lu, 0.0), (f_up + 4, 1.0), (f_hold, 1.0), (ld, 0.0)):   # adult, then the knees bend up
        for s in ('l', 'r'):
            PO.setr(kid, 'thigh_' + s, x=-12 * k, frame=f); PO.setr(kid, 'calf_' + s, x=55 * k, frame=f)
    # Dec 11: on the way up/down the kid's legs swung through his belly (11 cm): slide the kid out along his front
    MO._push_clear(kid, adult, range(fl, f_end + 1), fw, b_parts=('pelvis', 'spine', 'neck', 'thigh', 'clavicle', 'Head'))
    PO.key(adult, ARMS + ['Head', 'neck_01'], f0)
    f_last = f_end + (RCH if down else 0)
    for f in range(f0 + RCH // 2, f_last - 1, 2):                    # hands reach in, stay on the ribs, let go again
        sc.frame_set(f); PO.upd()
        hl = ss(0, 1, (f - fl) / dur) * (1 - ss(0, 1, (f - f_hold) / max(1, dur)))   # ribs when standing, belly when up
        kc = _bw(kid, 'spine_03').lerp(_bw(kid, 'spine_01'), hl); kx = (kid.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        w = ss(0, 1, (f - f0) / RCH) * (1 - (ss(0, 1, (f - f_end) / RCH) if down else 0))
        for s, sx in (('l', 1), ('r', -1)):
            ad = _bw(adult, 'upperarm_' + s)
            sx_ = kx if kx.dot(lf if s == 'l' else -lf) > 0 else -kx
            tgt = MO._skin_pt(kid, kc, sx_, gap=0.042)                     # Dec 11: ON the kid's side skin (bone+10 cm sank 5.5 cm)
            PO.hand_to(adult, s, hand0[s].lerp(tgt, w), pole_world=ad + lf * sx * 0.4 - up * 0.3, frame=f)
            PO.curl(adult, s, 0.55 * w, frame=f)
        lk = ss(0, 1, (f - fl) / dur) * (1 - ss(0, 1, (f - f_hold) / max(1, dur)))
        PO.setr(adult, 'Head', x=-28 * lk, frame=f); PO.setr(adult, 'neck_01', x=-8 * lk, frame=f)
    if down:
        _put_back(adult, before, f_last + 2)
    expr(kid, f0 + 6, 'joy'); expr(adult, f0 + 6, 'grin')


def burp_on_shoulder(adult, baby, f0, f1, pats=None, every=8, shift=(0.08, 0.1, 0.2)):
    """baby upright against the chest, chin on the adult's right shoulder (motions.carry_asleep_shoulder); the
    left hand pats the baby's back in a slow rhythm"""
    _reg(adult, baby); sc = bpy.context.scene
    MO.carry_asleep_shoulder(adult, baby, f0, f1, shift=shift)
    _clear_range(adult, _bones(adult, 'l'), f0 + 1, f1)               # carry keyed this arm every frame: the pats take it over
    for k, f in enumerate(range(f0 + 12, f1 + 1, every)):
        sc.frame_set(f); PO.upd()
        bf, bl, up = _axes(baby); back = _bw(baby, 'spine_02') - bf * 0.07
        out = -bf * (0.045 if k % 2 == 0 else 0.0)
        PO.hand_to(adult, 'l', back + out, frame=f); PO.palm_to(adult, 'l', bf, frame=f); PO.curl(adult, 'l', 0.15, frame=f)
    expr(baby, f0, 'eyes_closed'); expr(adult, f0, 'soft')


def bottle_feed(adult, baby, f0, f1, bottle, side='r', every=6):
    """feeding cradle: the baby lies across the adult's front, head in the crook of the LEFT elbow, face up toward
    the adult, that forearm under the back and the hand under the bottom; the right hand holds the bottle, teat in
    the baby's mouth, bottom of the bottle tipped up; small sucking nudges; the adult looks down at the baby"""
    _reg(adult, baby); sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    sc.frame_set(f0); PO.upd()
    fw, lf, up = _axes(adult); so = lf if o == 'l' else -lf             # the cradling arm's side
    chest = _bw(adult, 'spine_03')
    Zb = (so * 0.93 + up * 0.36).normalized()                           # baby's head toward the cradling elbow, a bit up
    front = (up * 0.9 + fw * 0.3); front = (front - Zb * front.dot(Zb)).normalized()      # face up (the viewer sees it)
    Yb = -front; Xb = Yb.cross(Zb)
    R = Matrix((Xb, Yb, Zb)).transposed()
    sp = baby.arm.data.bones['spine_02'].head_local.z * baby.arm.matrix_world.to_scale().z
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(baby, 'thigh_' + s, x=55, z=sx * 10, frame=f0); PO.setr(baby, 'calf_' + s, x=55, frame=f0)
        PO.setr(baby, 'upperarm_' + s, x=35, z=-sx * 8, frame=f0); PO.setr(baby, 'lowerarm_' + s, x=80, frame=f0)
        PO.curl(baby, s, 0.5, frame=f0)
    # Dec 11: measured cradle: the forearm ran 5 cm through her back. Try her a little further out / up from his chest
    # (scan's own inside test on the cradling arm), first spot that clears wins; then attach.
    centre = chest + fw * 0.2 - up * 0.2
    _key_root(baby, f0, Matrix.Translation(centre - R @ Vector((0, 0, sp))) @ R.to_4x4())
    under = 0.07                                   # how far under her back his cradling hand / forearm sits
    for under in (0.07, 0.085, 0.1, 0.115, 0.13):
        sc.frame_set(f0); PO.upd()
        head = _bw(baby, 'Head'); bottom = _bw(baby, 'pelvis')
        PO.hand_to(adult, o, bottom - front * under - Zb * 0.02, pole_world=head + so * 0.25 - up * 0.15 - front * 0.1, frame=f0)
        if MO._part_depth(adult, baby, f0, ('lowerarm_' + o, 'hand_' + o))[0] < 0.03:
            break
    _attach(baby, adult, 'spine_02', f0)
    bones = _bones(adult, o) + _bones(adult, side); _clear_range(adult, bones, f0, f1)
    L = grab(adult, side, bottle, f0, 'bottle')
    lo, hi = MO._local_bbox(bottle); tip = (0, 0, hi.z)
    for k, f in enumerate(list(range(f0, f1, every)) + [f1]):
        sc.frame_set(f); PO.upd()
        head = _bw(baby, 'Head'); bottom = _bw(baby, 'pelvis')
        PO.hand_to(adult, o, bottom - front * under - Zb * 0.02, pole_world=head + so * 0.25 - up * 0.15 - front * 0.1, frame=f)
        PO.palm_to(adult, o, front, frame=f); PO.curl(adult, o, 0.35, frame=f)
        C, X, Y, Z, hr = _H(baby)
        mouth = C + Z * hr * 0.98 - Y * hr * 0.42 + Z * (0.004 if k % 2 else 0.0)
        T = -(Z * 0.6 + up * 0.8).normalized()                         # bottle base up and out, teat down into the mouth
        place(adult, side, bottle, f, L, mouth, T=T, local_pt=tip)
    sc.frame_set(f0); PO.upd()
    look_at(adult, f0 - 8, _H(baby)[0] + up * 0.16, dur=2)                # a touch above her head: his neck stays in range
    expr(baby, f0, 'eyes_closed'); expr(adult, f0, 'smile')


def pick_up_crying_kid(adult, kid, f0, dur=42, side='l', hold=40, reach=18):
    """the kid stands crying in front of the adult; the adult bends, hands go under the kid's arms, lifts the kid
    up onto the hip (carry_on_hip from then on), the crying calms down"""
    _reg(adult, kid); sc = bpy.context.scene
    f_reach, f_lift = f0 + reach, f0 + dur; f_grip = f_reach + 4             # squat, hold the bottom, lift
    sc.frame_set(f0); PO.upd()
    fw, lf, up = _axes(adult)
    PO.key(adult, ['spine_01', 'spine_02', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r'] + ARMS, f0)
    for fr in (f_reach, f_grip):
        PO.setr(adult, 'spine_01', x=30, frame=fr); PO.setr(adult, 'spine_02', x=12, frame=fr)
    PO.setr(adult, 'spine_01', x=0, frame=f_lift); PO.setr(adult, 'spine_02', x=0, frame=f_lift)
    base = adult.arm.location.copy(); MO._root_key(adult, f0, loc=base)      # knees bend so the hands reach the
    MO._crouch(adult, f0, base, 0, 0)                                         # armpits, then lift with the legs
    MO._crouch(adult, f_reach, base, 75, 125); MO._crouch(adult, f_grip, base, 75, 125)
    MO._crouch(adult, f_lift, base, 0, 0)
    MO.ground_lock(adult, f0, f_lift, both=True, xy=True)
    LEGS_ = ['thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r']
    PO.key(kid, LEGS_, f0); PO.key(kid, LEGS_, f_grip)               # standing legs held until the grip (the hip-seat search
    M0 = kid.arm.matrix_world.copy()
    sc.frame_set(f_lift); PO.upd()
    M1, _, _ = _hip_M(adult, kid, side)
    M1, hroll = _hip_search(adult, kid, side, M1, f_lift)              # Dec 11: the measured hip seat (as carry_on_hip)
    q0, q1 = M0.to_quaternion(), M1.to_quaternion(); p0, p1 = M0.translation, M1.translation
    mid = p0.lerp(p1, 0.5) + up * 0.18
    prev = None
    for f in range(f_grip, f_lift + 1):
        t = ss(0, 1, (f - f_grip) / (f_lift - f_grip))
        R = q0.slerp(q1, t).to_matrix()
        prev = _key_root(kid, f, Matrix.Translation(MO._bez(p0, mid, p1, t)) @ R.to_4x4(), prev)
    _key_root(kid, f0, M0)
    hand0 = {s: None for s in ('l', 'r')}
    sc.frame_set(f0); PO.upd(); hand0 = {s: _bw(adult, 'hand_' + s) for s in ('l', 'r')}
    for f in range(f0 + 2, f_lift + 1, 2):                            # hands come to the kid's armpits and lift
        sc.frame_set(f); PO.upd()
        kx = (kid.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        k = ss(0, 1, (f - f0) / reach)
        for s, sx in (('l', 1), ('r', -1)):
            ks = _bw(kid, 'upperarm_' + ('l' if kx.dot(lf) * sx > 0 else 'r')) - up * 0.06
            kc = _bw(kid, 'spine_03'); dsd = Vector((ks.x - kc.x, ks.y - kc.y, 0)).normalized()
            ks = _skin(kid, ks - up * 0.02, dsd, gap=0.04)                     # Dec 11: ON her sides (armpit bone = inside her)
            here = hand0[s]
            PO.hand_to(adult, s, here.lerp(ks, k), frame=f); PO.curl(adult, s, 0.5 * k, frame=f)
    PO.key(kid, ARMS, f0)                                              # "up, up": the kid lifts both arms to be
    for fr in (f0 + 10, f_grip + 6):                                   # picked up, so the adult's hands go
        for s, sx in (('l', 1), ('r', -1)):                            # under them, not through them
            PO.setr(kid, 'upperarm_' + s, x=95, z=-sx * 35, frame=fr); PO.setr(kid, 'lowerarm_' + s, x=25, frame=fr)
            PO.curl(kid, s, 0.3, frame=fr)
    for s, sx in (('l', 1), ('r', -1)):                                # Dec 11: her arms open out wide as she comes in
        PO.setr(kid, 'upperarm_' + s, x=50, z=-sx * 85, frame=f_lift - 4)  # (raised arms went 9 cm into his chest)
        PO.setr(kid, 'lowerarm_' + s, x=30, frame=f_lift - 4)
    _attach(kid, adult, 'pelvis', f_lift)
    _hip_pose(adult, kid, side, f_lift + 10, hroll=hroll[0], lean=hroll[1])             # hands slide from the armpits to the hold
    for f in range(f_lift + 16, f_lift + hold + 1, 6):
        _hip_pose(adult, kid, side, f, hroll=hroll[0], lean=hroll[1])
    expr(kid, f0, 'cry'); expr(kid, f_lift + 6, 'sad'); expr(kid, f_lift + 26, 'soft')
    expr(adult, f0, 'worried'); expr(adult, f_lift, 'soft')
    sc.frame_set(f_lift); PO.upd()
    C, _, _, _, _ = _H(kid); look_at(adult, f_lift, C, dur=10, amount=0.6)   # Dec 12: a full turn brought their heads together


def tickle(adult, kid, f0, f1, wiggle=3):
    """both hands at the kid's ribs, fingers wiggling; the kid laughs, bounces and squirms"""
    _reg(adult, kid); sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    PO.key(adult, ARMS, f0)
    for k, f in enumerate(range(f0 + 8, f1 - 8, wiggle)):
        sc.frame_set(f); PO.upd()
        kx = (kid.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); kc = _bw(kid, 'spine_02')
        for s, sx in (('l', 1), ('r', -1)):
            ad = _bw(adult, 'upperarm_' + s); flip = 1 if (kc + kx * 0.1 - ad).length > (kc - kx * 0.1 - ad).length else -1
            tgt = kc - kx * 0.11 * flip * (1 if s == 'l' else -1) * -1 + Vector((0, 0, 0.012 * ((k + (s == 'l')) % 2)))
            PO.hand_to(adult, s, tgt, frame=f); PO.curl(adult, s, 0.25 + 0.3 * ((k + (s == 'r')) % 2), frame=f)
    PO.key(adult, ARMS, f1)
    for f in range(f0 + 6, f1, 3):                                    # gentle giggle bounce (laugh_bounce is too jerky on a small kid)
        PO.setr(kid, 'spine_03', x=-3 - 3 * math.sin((f - f0) * 0.6), frame=f); PO.setr(kid, 'Head', x=-6 - 3 * math.sin((f - f0) * 0.6 + 0.5), frame=f)
    expr(kid, f0 + 6, 'laugh')
    for f in range(f0, f1, 4):
        PO.setr(kid, 'spine_02', z=6 * math.sin(f * 0.22), frame=f)
    expr(adult, f0, 'grin')


def wipe_tears(adult, kid, f0, side='r', strokes=2, hold=10, dur=20):
    """the adult's hand cups the kid's cheek, the THUMB wipes under the eye (outward strokes), then lets go"""
    _reg(adult, kid); sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    bones = _bones(adult, side); before = _snap(adult, bones); PO.key(adult, bones, f0); _cut(adult, bones, f0)
    C, X, Y, Z, hr = _H(kid)
    fw, lf, up = _axes(adult); sd = lf if side == 'l' else -lf
    ks = X if X.dot(sd) < 0 else -X                                   # the kid's cheek on this hand's side
    cheek = C + Z * hr * 0.55 + ks * hr * 0.82 - Y * hr * 0.25
    P = (C - cheek).normalized(); F = Y
    fa = f0 + dur
    _put(adult, side, fa, sock=cheek + ks * 0.03, F=F, P=P, pole=_pole(adult, side))
    PO.grip(adult, side, 'flat', frame=fa)
    for k in range(strokes):
        f = fa + 4 + k * 10
        PO.setr(adult, 'thumb_01_' + side, x=10, z=(8 if side == 'l' else -8), frame=f)
        PO.setr(adult, 'thumb_01_' + side, x=30, z=(-18 if side == 'l' else 18), frame=f + 6)
    fb = fa + 6 + strokes * 10 + hold
    _put(adult, side, fb, sock=cheek + ks * 0.03, F=F, P=P, pole=_pole(adult, side))
    _put_back(adult, before, fb + 14)
    expr(kid, f0, 'teary'); expr(kid, fa + 12, 'sad'); expr(kid, fb, 'soft'); expr(adult, f0, 'soft')
    look_at(adult, f0, C, dur=8)


def hold_face(adult, kid, f0, hold=40, dur=20):
    """both hands on the kid's cheeks (palms in, fingers up by the ears), the adult looks right at them"""
    _reg(adult, kid); sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    bones = _bones(adult, 'l') + _bones(adult, 'r'); before = _snap(adult, bones); PO.key(adult, bones, f0); _cut(adult, bones, f0)
    C, X, Y, Z, hr = _H(kid)
    fa, fb = f0 + dur, f0 + dur + hold
    for s in ('l', 'r'):
        fw, lf, up = _axes(adult); sd = lf if s == 'l' else -lf
        ks = X if X.dot(sd) < 0 else -X
        cheek = C + Z * hr * 0.35 + ks * hr * 1.0 - Y * hr * 0.2
        P = (C - cheek).normalized()
        for f in (fa, fb):
            _put(adult, s, f, sock=cheek + ks * 0.028, F=Y, P=P, pole=_pole(adult, s))
            PO.grip(adult, s, 'flat', frame=f)
    _put_back(adult, before, fb + dur)
    look_at(adult, f0, C, dur=8); sc.frame_set(f0); PO.upd()
    look_at(kid, f0 + 4, _H(adult)[0], dur=10)
    expr(adult, fa, 'soft'); expr(kid, fa, 'teary')


def brush_hair(adult, kid, f0, f1, brush, side='r', stroke=24):
    """the adult stands / sits behind the kid; brush strokes from the crown down the back of the head, lifting off
    between strokes; the other hand rests on the kid's shoulder; the kid's head gives a little with each pull"""
    _reg(adult, kid); sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    sc.frame_set(f0); PO.upd()
    bones = _bones(adult, side) + _bones(adult, o); before = _snap(adult, bones); PO.key(adult, bones, f0); _cut(adult, bones, f0)
    PO.key(adult, ['spine_01', 'spine_02', 'neck_01'], f0)            # lean in over the kid (standing tall = out of reach)
    for fr in (f0 + 14, f1 - 6):
        PO.setr(adult, 'spine_01', x=16, frame=fr); PO.setr(adult, 'spine_02', x=8, frame=fr); PO.setr(adult, 'neck_01', x=8, frame=fr)
    PO.setr(adult, 'spine_01', x=0, frame=f1 + 8); PO.setr(adult, 'spine_02', x=0, frame=f1 + 8); PO.setr(adult, 'neck_01', x=0, frame=f1 + 8)
    L = grab(adult, side, brush, f0, 'handle')
    lo, hi = MO._local_bbox(brush); pad = (0, lo.y, hi.z * 0.82)
    C, X, Y, Z, hr = _H(kid)

    def strokes(hair):
        path = lambda u: C + (Y * math.cos(u) - Z * math.sin(u)) * hair       # u: 0 crown -> ~2.3 nape, behind the head
        fw_, sd_, up_, S_, _ = _fr(adult, side); pole_ = S_ + sd_ * 0.45 - up_ * 0.25 - fw_ * 0.05   # elbow out to her side (one stroke flipped it)
        f = f0 + 20; keys = []
        while f + stroke + 6 < f1:
            a, b = 0.35, 2.05
            for i in range(4):
                u = a + (b - a) * i / 3; ff = f + stroke * i // 3
                pt = path(u); P = (C - pt).normalized()
                Tn = -(Y * 0.6 - Z).normalized()                                # handle up and back (Dec 11: sign flipped: the hand sat in the head)
                place(adult, side, brush, ff, L, pt, T=Tn, P=P, local_pt=pad, pole=pole_); keys.append(ff)
            pt = path(0.8) + (path(0.8) - C).normalized() * 0.07
            place(adult, side, brush, f + stroke + 9, L, pt, T=-(Y - Z).normalized(), P=(C - pt).normalized(), local_pt=pad, pole=pole_)
            PO.setr(kid, 'Head', x=-5, frame=f + stroke - 2); PO.setr(kid, 'Head', x=0, frame=f + stroke + 6)
            f += stroke + 18
        return keys
    # Dec 11: the handle pointed the wrong way (T sign): her hand sat 8.6 cm inside the kid's head, now ~2 cm.
    # (The move wants a SEATED kid: with a standing kid 0.4 m in front her upper arm still brushes the kid's head.)
    strokes(hr * 1.18)
    # Dec 12: the reach from the grab to the first stroke cut through her head (f15-17): nudge the in-between out of
    # the head along the line from its centre (the least change: a far-out waypoint made the hand pop)
    fw_, sd_, up_, S_, _ = _fr(adult, side); pole_ = S_ + sd_ * 0.45 - up_ * 0.25 - fw_ * 0.05
    for ff in (f0 + 13, f0 + 16):
        sc.frame_set(ff); PO.upd()
        bp = brush.matrix_world @ Vector(pad)
        if (bp - C).length < hr * 1.45:
            pt = C + (bp - C).normalized() * hr * 1.45
            place(adult, side, brush, ff, L, pt, T=-(Y * 0.6 - Z).normalized(), P=(C - pt).normalized(), local_pt=pad, pole=pole_)
    for lean in (1.0, 0.7, 0.45, 0.25):
        for fr in (f0 + 14, f1 - 6):
            PO.setr(adult, 'spine_01', x=16 * lean, frame=fr); PO.setr(adult, 'spine_02', x=8 * lean, frame=fr); PO.setr(adult, 'neck_01', x=8, frame=fr)
        if min(MO._head_gap(adult, kid, ff) for ff in (f0 + 19, f0 + 23, f0 + 20 + stroke // 2)) >= 0.018:
            break
    sh = _bw(kid, 'upperarm_' + ('l' if (_bw(kid, 'upperarm_l') - _bw(adult, 'upperarm_' + o)).length <
                                 (_bw(kid, 'upperarm_r') - _bw(adult, 'upperarm_' + o)).length else 'r'))
    for ff in (f0 + 10, f1 - 10):
        PO.hand_to(adult, o, sh + Vector((0, 0, 0.045)), frame=ff); PO.palm_to(adult, o, Vector((0, 0, -1)), frame=ff)
        PO.curl(adult, o, 0.3, frame=ff)
    _put_back(adult, before, f1 + 8)
    expr(kid, f0, 'soft'); expr(adult, f0, 'soft'); look_at(adult, f0, C, dur=8)


def tie_shoes(adult, kid, f0, f1, foot='r', kneel_dur=32, up=True):
    """the adult goes down on one knee in front of the kid, the kid puts that foot up on the adult's raised knee, both
    hands at the shoe making loops (hands circle round each other), a final pull apart, the foot goes back down; the kid
    looks down; the adult gets up again (up=True)"""
    _reg(adult, kid); sc = bpy.context.scene
    MO.kneel(adult, f0, dur=kneel_dur, down=True)
    MO.ground_lock(adult, f0, f0 + kneel_dur)                         # in-betweens of the kneel sink: lift the root, not the feet
    fa = f0 + kneel_dur + 4; fb = f1 - (kneel_dur + 6 if up else 4)
    # Dec 11: placed close (0.58 m) the raised knee went into the kid's legs (5 cm clips): measure the knee once he is
    # down; if it reaches past ~0.3 m in front of the kid, he steps back while kneeling (eased in, stays back after)
    sc.frame_set(fa); PO.upd()
    kr = kid.arm.matrix_world.translation; ar = adult.arm.matrix_world.translation
    dirv = Vector((kr.x - ar.x, kr.y - ar.y, 0)); dist = dirv.length; dirv = dirv / max(dist, 1e-6)
    kn = _bw(adult, 'calf_l'); reach = Vector((kn.x - ar.x, kn.y - ar.y, 0)).dot(dirv)
    back = max(0.0, reach - (dist - 0.36))
    if back > 0.005:
        ka = f0 + int(kneel_dur * 0.15); kb = f0 + int(kneel_dur * 0.7)
        for fc in [c for c in _fcurves(adult.arm) if c.data_path == 'location' and c.array_index < 2]:
            fc.keyframe_points.insert(ka, fc.evaluate(ka))
            for kp in fc.keyframe_points:
                w = MO.ss(ka, kb, kp.co.x)
                kp.co.y -= dirv[fc.array_index] * back * w; kp.handle_left.y -= dirv[fc.array_index] * back * w
                kp.handle_right.y -= dirv[fc.array_index] * back * w
            fc.update()
    sc.frame_set(f0); PO.upd()
    PO.key(adult, ARMS, f0)
    SP_ = ['spine_01', 'spine_02', 'neck_01']                          # slight bend over the knee
    PO.key(adult, SP_, f0 + 8)
    for fr in (fa, fb):
        PO.setr(adult, 'spine_01', x=10, frame=fr); PO.setr(adult, 'spine_02', x=4, frame=fr); PO.setr(adult, 'neck_01', x=22, frame=fr)
    for b in SP_:
        PO.setr(adult, b, x=0, frame=fb + 14)
    # the kid puts the foot up on the adult's raised (left) knee: on the floor a kneeling adult can't reach a shoe
    KL = ['thigh_' + foot, 'calf_' + foot, 'foot_' + foot]
    PO.key(kid, KL + ['spine_01'], fa - 5)                              # Dec 11: foot up only once his knee is down
    for s_f in (fa + 1, fb + 20):                                       # fold first: shin back + up, foot clear of his knee
        PO.setr(kid, 'thigh_' + foot, x=60, z=(25 if foot == 'l' else -25), frame=s_f); PO.setr(kid, 'calf_' + foot, x=100, frame=s_f)
        PO.setr(kid, 'foot_' + foot, x=-15, frame=s_f); PO.setr(kid, 'spine_01', x=-3, frame=s_f)
    for f in list(range(fa + 11, fb, 3)) + [fb - 1]:
        sc.frame_set(f); PO.upd()
        afw, alf, upv = _axes(adult)
        knee = _bw(adult, 'calf_l').lerp(_bw(adult, 'thigh_l'), 0.22) + upv * 0.13
        kfw, klf, kup = _axes(kid); khp = _bw(kid, 'thigh_' + foot); kout = klf * (1 if foot == 'l' else -1)
        # Dec 11: explicit knee pole up + forward: the default pole (straight ahead at hip height) sits in line with a
        # raised foot, the IK plane flipped and the shin bent 132 deg backwards
        PO.foot_to(kid, foot, knee, pole_world=khp + kfw * 0.35 + kup * 0.7 + kout * 0.45, frame=f); PO.setr(kid, 'foot_' + foot, x=-10, frame=f)
        PO.setr(kid, 'spine_01', x=-4, frame=f)                          # leans back a little for balance
    # Dec 11: the foot travelled in a straight line from the floor to the knee and back, through the adult's shin
    # (4-5 cm clips): an in-between with the knee lifted high and the foot above + in front of the adult's knee
    for f, fi in ((fa + 6, fa + 11), (fb + 8, fb - 1), (fb + 14, fb - 1)):
        sc.frame_set(fi); PO.upd()
        knee = _bw(adult, 'calf_l').lerp(_bw(adult, 'thigh_l'), 0.22) + Vector((0, 0, 0.13))
        sc.frame_set(f); PO.upd()
        kfw, klf, kup = _axes(kid); khp = _bw(kid, 'thigh_' + foot); kout = klf * (1 if foot == 'l' else -1)
        lift = khp.lerp(knee, 0.4 if f > fb + 12 else 0.7); lift.z = knee.z + (0.08 if f > fb + 12 else 0.18)
        PO.foot_to(kid, foot, lift, pole_world=khp + kfw * 0.35 + kup * 0.7 + kout * 0.45, frame=f); PO.setr(kid, 'foot_' + foot, x=-10, frame=f)
        PO.setr(kid, 'spine_01', x=-3, frame=f)
    MO.rest(kid, fb + 30, KL + ['spine_01'])
    for f in range(fa + 11, fb, 3):                                    # hands start when the foot is on the knee
        sc.frame_set(f); PO.upd()
        kf, kl, upv = _axes(kid)
        shoe = _bw(kid, 'foot_' + foot) + kf * 0.06 + upv * 0.045
        t = (f - fa) / 10.0
        pull = ss(0, 1, (f - (fb - 18)) / 16)
        for s, ph in (('l', 0.0), ('r', math.pi)):
            ea = ss(0, 1, (f - fa - 11) / 12.0)                              # loops ease in (no snap at the start)
            off = (kl * 0.035 * math.cos(t * 2 * math.pi + ph) + upv * 0.025 * math.sin(t * 2 * math.pi + ph)) * ea
            off += kl * (0.09 if s == 'l' else -0.09) * pull * (1 if kl.dot(_axes(adult)[1]) < 0 else -1)
            PO.hand_to(adult, s, shoe + off, frame=f); PO.grip(adult, s, 'pinch', frame=f)
    PO.key(adult, ARMS, fb)
    sc.frame_set(fa); PO.upd()
    look_at(kid, f0 + 4, _bw(adult, 'Head'), dur=10); look_at(adult, fa - 4, _bw(kid, 'foot_' + foot), dur=8)   # kid watches him (down at own foot = neck past its limit)
    if up:
        MO.rest(adult, fb + 14, ARMS)
        MO.kneel(adult, fb + 2, dur=kneel_dur, down=False)
        MO.ground_lock(adult, fb + 2, fb + 2 + kneel_dur)
    expr(kid, f0, 'smile'); expr(adult, f0, 'soft')


def read_bedtime_story(adult, kid, f0, f1, book, bed_top, kid_yaw=0.0, seat=None, seat_yaw=None, blanket='#9fc4a8', turn_at=None):
    """kid lies in bed under a blanket, awake, looking at the adult; the adult sits on the bed edge (seat, seat_yaw)
    holding the open book (motions.read_book), turning a page; the kid's eyes get sleepy near the end"""
    _reg(adult, kid); sc = bpy.context.scene
    import geo as G, mats as MT
    MO.lie_asleep(kid, f0 - 10, f1, bed_top, yaw=kid_yaw, breath=0.6)
    if seat is not None:
        MO.sit_chair(adult, f0 - 10, seat, yaw=seat_yaw, dur=2)
    sc.frame_set(f0); PO.upd()
    MO.read_book(adult, f0, f1, book, turn_at=turn_at)
    # blanket from the kid's real body: feet to chest (a guessed offset from bed_top put it on the wrong end)
    ft = (_bw(kid, 'foot_l') + _bw(kid, 'foot_r')) / 2; ch = _bw(kid, 'spine_03')
    along = ch - ft; along.z = 0; dirv = along.normalized(); ch = ch - dirv * 0.1          # stops at the chest: face clear
    along = ch - ft; along.z = 0; L_ = along.length + 0.08
    c = (ft + ch) / 2
    bm = MT.weave(blanket, 160.0, bump=0.15); rz = math.atan2(-dirv.x, dirv.y); zt = _bw(kid, 'pelvis').z + 0.07
    G.box(None, kid.name + '_blanket', (0.62, L_, 0.07), bm, (c.x, c.y, zt), rot=(0, 0, rz), bevel=0.03)
    side = Vector((dirv.y, -dirv.x, 0)); zb = Vector(bed_top).z                # drapes down both sides to the mattress
    for sx in (-1, 1):
        h = max(0.04, zt - zb)
        G.box(None, kid.name + '_blanket_side', (0.05, L_ - 0.04, h), bm, tuple(c + side * sx * 0.32 + Vector((0, 0, zb + h / 2 - c.z))),
              rot=(0, 0, rz), bevel=0.02)
    look_at(kid, f0 + 2, _H(adult)[0], dur=10)
    expr(kid, f0, 'soft'); expr(kid, f0 + (f1 - f0) * 2 // 3, 'sleepy'); expr(adult, f0, 'soft')


MOVES += ['carry_on_hip', 'kid_on_shoulders', 'spin_kid', 'sit_on_lap', 'lift_overhead', 'burp_on_shoulder', 'bottle_feed',
          'pick_up_crying_kid', 'tickle', 'wipe_tears', 'hold_face', 'brush_hair', 'tie_shoes', 'read_bedtime_story']


# ------------------------------------------------------------------------------------------------ seats (Dec 10)
def _is_body(ob):
    """a person's mesh (or anything hanging off a rig): skinned with an armature modifier or parented to one"""
    while ob is not None:
        if ob.type == 'ARMATURE' or any(m.type == 'ARMATURE' for m in getattr(ob, 'modifiers', ())):
            return True
        ob = ob.parent
    return False


def room_top(pt, above=0.3, below=0.6):
    """z of the first room surface (cushion, seat, floor) straight down from pt + above; people are looked through.
    None when nothing is hit within above + below."""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    o = Vector(pt) + Vector((0, 0, above)); d = Vector((0, 0, -1)); left = above + below
    while left > 0:
        hit, loc, _n, _i, ob, _M = sc.ray_cast(dg, o, d, distance=left)
        if not hit:
            return None
        if not _is_body(ob):
            return loc.z
        left -= (loc - o).length + 0.002; o = loc + d * 0.002
    return None


_SIT0 = getattr(MO.sit_chair, 'orig', MO.sit_chair)          # the motions.py one (safe if this module loads twice)
SINK = 0.015                     # a hip / thigh sinks this far into a cushion (scene_check allows up to 4.5 cm)


def sit_chair(per, f0, seat_world, yaw=None, dur=18):
    """motions.sit_chair, but the seat height comes from the real cushion: a ray down finds the cushion top under the
    anchor, then the body is measured (skin under the hips + thighs vs the cushion under them) and the sit is redone
    so the hips rest on the cushion with a small SINK, wherever the anchor's z was"""
    sc = bpy.context.scene; a = per.arm
    sc.frame_set(f0); PO.upd()
    yaw = math.degrees(a.rotation_euler.z) if yaw is None else yaw
    seat = Vector(seat_world)
    top = room_top(seat)
    if top is not None and abs(top - seat.z) < 0.25:
        seat.z = top
    _SIT0(per, f0, seat, yaw=yaw, dur=dur)
    f1 = f0 + dur
    sc.frame_set(f1); PO.upd()
    up = Vector((0, 0, 1)); worst = None
    for s in ('l', 'r'):
        hp = a.matrix_world @ PO.pb(per, 'thigh_' + s).head; kn = a.matrix_world @ PO.pb(per, 'calf_' + s).head
        for t in (0.15, 0.45, 0.7):                                  # hip, mid thigh, toward the knee
            p = hp.lerp(kn, t)
            skin = _skin(per, p, -up)                                 # underside of the body there
            rt = room_top(Vector((skin.x, skin.y, p.z)), above=0.0, below=0.4)
            if rt is None:
                continue
            sink = rt - skin.z
            if worst is None or sink > worst:
                worst = sink
    if worst is not None:
        dz = max(-0.15, min(0.15, worst - SINK))
        if abs(dz) > 0.005:
            seat.z += dz
            sc.frame_set(f0); PO.upd()
            _SIT0(per, f0, seat, yaw=yaw, dur=dur)
            sc.frame_set(f1); PO.upd()


sit_chair.orig = _SIT0
MO.sit_chair = sit_chair                                      # every sit (story beats and moves that sit people) lands on the cushion
MOVES += ['sit_chair']


# step 3 (Dec 9): riding, swings, strollers, driving live in riding.py; story beats find them here
from riding import *                                       # noqa: E402,F401,F403
from riding import MOVES_RIDING                            # noqa: E402
MOVES += MOVES_RIDING

# step 4 E (Dec 10): acting beats live in acting.py
from acting import *                                       # noqa: E402,F401,F403
from acting import MOVES_ACTING                            # noqa: E402
MOVES += MOVES_ACTING

# step 4 A (Dec 10): everyday handling lives in items.py
from items import *                                        # noqa: E402,F401,F403
from items import MOVES_ITEMS                              # noqa: E402
MOVES += MOVES_ITEMS

# bedtime pack (Dec 11, video 011): flashlight, sitting up in bed, looking under the bed
from bedtime import shine, sit_up_in_bed, look_under_bed, thumbs_up, flashlight_on   # noqa: E402,F401
from bedtime import MOVES_BEDTIME                          # noqa: E402
MOVES += MOVES_BEDTIME


def carry_kid(adult, child, f0, f1=None, **kw):
    """story beat name for motions.carry (adult carries a child in both arms). Plain 'carry' in a story resolves to
    items.carry (carrying an object), so beats that carry a kid use 'carry_kid'."""
    return MO.carry(adult, child, f0, f1=f1, **kw)


MOVES += ['carry_kid']
