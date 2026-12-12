"""Maybeville motion library: every motion is a function that writes KEYFRAMES on a library person (people.py),
so a video only calls functions. Faces (eyes / mouth / gaze / blinks) run on a per-person timeline that a
frame-change handler applies while rendering.
Batch A: idle, look_at, turn_to, walk, walk_hand_in_hand, talk
Batch B: reach_grab, sit_chair, sit_floor, stand_up, lean_over, carry, hug, lie_asleep
Batch C: kneel, wave, point, jump, turn_around, cry_shake, laugh_bounce
All frame numbers are scene frames (24 fps)."""
import math, random
import bpy
from mathutils import Vector, Euler, Matrix
import pose as PO
import faces as F

FPS = 24
LEG_BONES = ['thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']
ARM_BONES = ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r']
SPINE = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head']


def ss(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0) if b != a else 1.0
    return t * t * (3 - 2 * t)


# ============================================================ face timeline
TL = {}


def _tl(per):
    if per.name not in TL:
        TL[per.name] = dict(face=per.face, eyes=[(-10 ** 6, 'open')], mouth=[(-10 ** 6, 'soft')], blinks=[], gaze=[(-10 ** 6, 0.0, 0.0)])
    return TL[per.name]


def expr(per, f, name=None, eyes=None, mouth=None):
    """switch expression at frame f (name from faces.EXPR, or eyes/mouth states)"""
    t = _tl(per)
    if name:
        eyes, mouth = F.OLD_EXPR[name] if (F.LEGACY and name in F.OLD_EXPR) else F.EXPR[name]
    if eyes:
        t['eyes'].append((f, eyes)); t['eyes'].sort(key=lambda e: e[0])
    if mouth:
        t['mouth'].append((f, mouth)); t['mouth'].sort(key=lambda e: e[0])


def gaze(per, f, dx, dy=0.0):
    t = _tl(per); t['gaze'].append((f, dx, dy)); t['gaze'].sort(key=lambda e: e[0])


def blinks(per, f0, f1, seed=0, every=(48, 144)):
    """blinks at uneven gaps (Dec 9: 2-6 s, sometimes a quick double blink)"""
    rnd = random.Random(seed + sum(map(ord, per.name)) * 7); f = f0 + rnd.randint(8, 30)
    t = _tl(per)
    while f < f1:
        t['blinks'].append(f)
        if rnd.random() < 0.15:
            t['blinks'].append(f + 7)                     # double blink now and then
        f += rnd.randint(*every)


def _at(lst, f):
    cur = lst[0]
    for e in lst:
        if e[0] <= f:
            cur = e
        else:
            break
    return cur


BLINKABLE = ('open', 'glad', 'sad', 'worried', 'angry', 'teary', 'surprised', 'look', 'brave', 'thinking', 'confused',
             'determined', 'annoyed', 'scared')

# ---- Dec 9: hand-animated acting on the calm parametric faces (faces.EYE_P / MOUTH_P) -------------------------
# brows move first, the lids a couple of frames later, the mouth last; every change eases in/out and big changes
# overshoot a little and settle; then the face HOLDS still (only blinks / small eye darts). Blinks also fire on big
# emotion changes. Sad / thinking faces look away. Talk shapes (lip sync) still switch instantly.
TIMING = dict(brow=(0, 6), lid=(2, 7), mouth=(4, 7))          # (delay, duration) in frames
TALK = ('talk_a', 'talk_e', 'talk_o', 'talk_m')
BLINK_SHAPE = (0.55, 1.0, 0.8, 0.4, 0.12)                      # lid amount per frame: fast close, slower open
LOOK_AWAY = {'sad': (-5.0, -3.5), 'teary': (-4.0, -4.0), 'cry': (-2.0, -3.0), 'worried': (2.5, -1.0),
             'confused': (5.0, 3.5), 'thinking': (5.5, 4.0), 'annoyed': (-4.0, 0.0), 'sleepy': (0.0, -2.0),
             'brave': (-2.0, -1.0), 'pout': (-3.0, -2.0)}
DARTS = {'worried': (18, 40, 1.8), 'scared': (14, 32, 2.0), 'thinking': (30, 60, 1.6), 'confused': (30, 60, 1.4),
         'sad': (40, 90, 1.2), 'brave': (40, 80, 1.0), 'open': (60, 140, 1.0), 'look': (60, 140, 1.0)}


def _ease(t, over=0.0):
    t = min(max(t, 0.0), 1.0)
    if over <= 0:
        return t * t * (3 - 2 * t)
    t = t ** 1.35                                              # soft start, then ease-out with a small overshoot
    c1 = over; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def _pdist(a, b, keys):
    return max(abs(a[k] - b[k]) for k in keys)


def _track(entries, f, getp, keys, delay, dur, instant=()):
    """parameter values at frame f for a state timeline [(frame, state)], eased from whatever was showing"""
    idx = -1
    for i, e in enumerate(entries):
        if e[0] + delay <= f:
            idx = i
        else:
            break
    if idx < 0:
        return getp(entries[0][1])
    fi, si = entries[idx]
    target = getp(si)
    start = fi + delay
    if idx == 0 or f >= start + dur or si in instant or entries[idx - 1][1] in instant:
        return target
    prev = _track(entries[:idx], start, getp, keys, delay, dur, instant)
    big = _pdist(prev, target, keys) > (0.35 if 'lt_l' in keys else 6.0 if 'bt_l' in keys else 0.8)
    w = _ease((f - start) / float(dur), 1.1 if big else 0.0)
    return {k: prev[k] + (target[k] - prev[k]) * w for k in keys}


def _eye_p(state):
    return F.EYE_P.get(state) or F.EYE_P['open']


def _mouth_p(state):
    return F.mouth_params(state) or F.MOUTH_P['soft']


def _darts(name, state, f, since):
    """small held eye darts (saccades) while a state lasts"""
    d = DARTS.get(state)
    if not d:
        return 0.0, 0.0
    rnd = random.Random(sum(map(ord, name)) * 31 + since); g = since + rnd.randint(d[0], d[1])
    dx = dy = 0.0
    while g <= f:
        dx, dy = rnd.uniform(-d[2], d[2]), rnd.uniform(-d[2] * 0.5, d[2] * 0.5)
        g += rnd.randint(d[0], d[1])
    return dx, dy


def face_at(name, t, f):
    """eye numbers, mouth numbers (+blush), extra gaze for one person at frame f"""
    ev = t['eyes']
    brow = _track(ev, f, _eye_p, F.BROW_FIELDS, *TIMING['brow'])
    lidk = tuple(k for k in F.EYE_FIELDS if k not in F.BROW_FIELDS)
    lids = _track(ev, f, _eye_p, lidk, *TIMING['lid'])
    eye = dict(brow); eye.update(lids)
    mstate = _at(t['mouth'], f)[1]
    mouth = _track(t['mouth'], f, _mouth_p, F.MOUTH_FIELDS, *TIMING['mouth'], instant=TALK)
    blush = mstate.endswith('_blush')
    # blinks: scheduled ones + one on every big emotion change
    cur = _at(ev, f); state = cur[1]
    bl = [b for b in t['blinks'] if b <= f < b + len(BLINK_SHAPE)]
    i = ev.index(cur)
    if i > 0 and cur[0] > -10 ** 5 and _pdist(_eye_p(ev[i - 1][1]), _eye_p(state), lidk + F.BROW_FIELDS) > 0.3:
        if cur[0] + 1 <= f < cur[0] + 1 + len(BLINK_SHAPE):
            bl.append(cur[0] + 1)
    if bl and state in BLINKABLE:
        amt = BLINK_SHAPE[f - max(bl)]
        for s in ('l', 'r'):
            eye['lt_' + s] = eye['lt_' + s] + (1 - eye['lt_' + s]) * amt
    # look away (eased in after the lids) + small darts
    gx = gy = 0.0
    la = LOOK_AWAY.get(state)
    if la and cur[0] > -10 ** 5:
        w = _ease((f - cur[0] - 5) / 9.0)
        gx, gy = la[0] * w, la[1] * w
    dx, dy = _darts(name, state, f, max(cur[0], 0) + 12)
    return eye, mouth, blush, gx + dx, gy + dy


def _face_handler(scene, *a):
    f = scene.frame_current
    for name, t in TL.items():
        eyes = _at(t['eyes'], f)[1]; mouth = _at(t['mouth'], f)[1]
        gx = gy = 0.0
        if F._use_old_eyes(eyes) or F._use_old_mouth(mouth):            # legacy / emoji opt-in: old switching
            if eyes in BLINKABLE and any(b <= f < b + 3 for b in t['blinks']):
                eyes = 'blink'
            F.set_expr(t['face'], eyes=eyes, mouth=mouth)
        else:
            ep, mp, blush, gx, gy = face_at(name, t, f)
            t['face']['eyes'].image = F.eyes_img_p(ep)
            t['face']['mouth'].image = F.mouth_img_p(mp, blush)
        g = t['gaze']; i = max(k for k in range(len(g)) if g[k][0] <= f) if g[0][0] <= f else 0
        if i + 1 < len(g):
            u = ss(g[i][0], g[i + 1][0], f) if g[i + 1][0] - f < 8 else 0.0
            dx = g[i][1] + (g[i + 1][1] - g[i][1]) * u; dy = g[i][2] + (g[i + 1][2] - g[i][2]) * u
        else:
            dx, dy = g[i][1], g[i][2]
        F.set_gaze(t['face'], dx + gx, dy + gy)


# head acting that goes with a face (degrees: x = nod down, y = turn, z = tilt). Used by act().
HEAD_ACT = {
    'neutral': {}, 'soft': {},
    'sad': dict(neck_01=(6, 0, 0), Head=(7, -3, 6)), 'teary': dict(neck_01=(5, 0, 0), Head=(6, -2, 5)),
    'cry': dict(neck_01=(8, 0, 0), Head=(8, 0, 3)), 'worried': dict(Head=(2, 2, -4)),
    'brave_smile': dict(Head=(-2, 0, 4)), 'smile': dict(Head=(-2, 0, 3)), 'joy': dict(Head=(-4, 0, 4)),
    'thinking': dict(Head=(-4, 5, 7)), 'confused': dict(Head=(0, 4, 8)), 'angry': dict(neck_01=(4, 0, 0), Head=(3, 0, 0)),
    'determined': dict(neck_01=(2, 0, 0), Head=(5, 0, -2)),
    'surprised': dict(Head=(-6, 0, 0)), 'scared': dict(neck_01=(-3, 0, 0), Head=(-5, -6, -2)), 'scream': dict(neck_01=(-3, 0, 0), Head=(-8, 0, 3)),
    'proud': dict(Head=(-5, 0, 2)), 'shy': dict(Head=(5, -4, 6)), 'embarrassed': dict(Head=(6, -6, 5)),
    'annoyed': dict(Head=(0, -4, -3)), 'sleepy': dict(Head=(5, 0, 5)), 'pout': dict(Head=(3, -5, 4)),
}


def act(per, f, name, head=True, dur=12):
    """expr() + a small head tilt / nod that starts with the brows, overshoots a touch and settles.
    Head offsets are relative to the pose this person had at their first act() (no drifting)."""
    expr(per, f, name)
    if not head:
        return
    off = HEAD_ACT.get(name, {})
    sc = bpy.context.scene; f_keep = sc.frame_current
    if 'act_base' not in per.arm:
        sc.frame_set(f); PO.upd()
        per.arm['act_base'] = [v for b in ('neck_01', 'Head') for v in PO.pb(per, b).rotation_euler]
    base = list(per.arm['act_base'])
    sc.frame_set(f + 1); PO.upd()
    PO.key(per, ['neck_01', 'Head'], f + 1)
    for k, b in enumerate(('neck_01', 'Head')):
        o = off.get(b, (0, 0, 0)); bx, by, bz = base[k * 3:k * 3 + 3]
        for fr, s in ((f + 1 + int(dur * 0.7), 1.12), (f + 1 + dur, 1.0)):
            PO.pb(per, b).rotation_euler = (bx + math.radians(o[0] * s), by + math.radians(o[1] * s), bz + math.radians(o[2] * s))
            PO.pb(per, b).keyframe_insert('rotation_euler', frame=fr)
    sc.frame_set(f_keep); PO.upd()


def install_face_handler():
    hs = bpy.app.handlers.frame_change_pre
    for h in list(hs):
        if getattr(h, '__name__', '') == '_face_handler':
            hs.remove(h)
    hs.append(_face_handler)


# ============================================================ helpers
def _root_key(per, f, loc=None, yaw=None, rot=None):
    a = per.arm
    if loc is not None:
        a.location = loc; a.keyframe_insert('location', frame=f)
    if yaw is not None or rot is not None:
        e = a.rotation_euler
        a.rotation_euler = rot if rot is not None else (e.x, e.y, math.radians(yaw))
        a.keyframe_insert('rotation_euler', frame=f)


def leg_len(per):
    B = per.arm.data.bones
    return (B['calf_l'].head_local - B['thigh_l'].head_local).length + (B['foot_l'].head_local - B['calf_l'].head_local).length


def rest(per, f, bones=None):
    """key the relaxed standing pose on the given bones (default all body bones)"""
    PO.relax(per)
    for b in (bones or SPINE + LEG_BONES):
        if b not in ('upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r'):
            PO.setr(per, b, 0, 0, 0)
    PO.key(per, (bones or SPINE + LEG_BONES + ARM_BONES), f)


# ============================================================ BATCH A
def idle(per, f0, f1, seed=0, breath=1.0, sway=1.0, head=True, step=4):
    """standing idle: breathing chest, weight shift, small head drift, blinks.
    The body motion is NOT keyed here (it used to fight every other move on the spine and made it jerk):
    it is remembered on the armature and added on top of everything at the end by secondary() -> body_life()."""
    L = list(per.arm.get('idle_spans', []))
    L.append([f0, f1, seed, breath, sway, 1.0 if head else 0.0])
    per.arm['idle_spans'] = [x for s in L for x in s]
    blinks(per, f0, f1, seed)


def body_life(per, f0, f1):
    """bake the remembered idle spans as an additive layer: sampled final pose + breathing / weight shift / head drift"""
    raw = list(per.arm.get('idle_spans', []))
    if not raw:
        return
    spans = [raw[i:i + 6] for i in range(0, len(raw), 6)]
    sc = bpy.context.scene
    B = ['spine_01', 'spine_02', 'spine_03', 'pelvis', 'neck_01', 'Head']
    frames = list(range(f0, f1 + 1)); base = {}
    for f in frames:
        sc.frame_set(f)
        base[f] = {b: PO.pb(per, b).rotation_euler.copy() for b in B}
    for f in frames:
        add = {b: [0.0, 0.0, 0.0] for b in B}
        for (a0, a1, seed, breath, sway, head) in spans:
            if not (a0 <= f <= a1 + 12):
                continue
            w = ss(a0, a0 + 8, f) * (1 - ss(a1, a1 + 12, f))
            rnd = random.Random(int(seed)); ph = rnd.uniform(0, 6.28); ph2 = rnd.uniform(0, 6.28)
            t = f / FPS
            br = math.sin(2 * math.pi * t / 3.6 + ph) * breath * w
            ws = math.sin(2 * math.pi * t / 6.5 + ph2) * sway * w
            add['spine_02'][0] += -1.3 * br; add['spine_03'][0] += -1.0 * br
            add['pelvis'][1] += 1.6 * ws; add['spine_01'][1] += -1.2 * ws
            if head:
                add['neck_01'][0] += 1.5 * math.sin(2 * math.pi * t / 5.1 + ph) * w
                add['neck_01'][1] += 2.5 * math.sin(2 * math.pi * t / 7.3 + ph2) * w
                add['Head'][2] += 1.5 * math.sin(2 * math.pi * t / 6.1 + ph) * w
        for b in B:
            if any(abs(v) > 1e-6 for v in add[b]):
                e = base[f][b]; p = PO.pb(per, b)
                p.rotation_euler = (e.x + math.radians(add[b][0]), e.y + math.radians(add[b][1]), e.z + math.radians(add[b][2]))
                p.keyframe_insert('rotation_euler', frame=f)


def look_at(per, f, target_world, dur=10, hold=None, eyes_lead=4, amount=1.0):
    """turn neck + head (and eyes first) towards a world point"""
    sc_ = bpy.context.scene; fr_ = sc_.frame_current
    sc_.frame_set(f); PO.upd()                       # start from the pose AT f (keying a stale pose made the head pop)
    a = per.arm
    hw = a.matrix_world @ PO.pb(per, 'Head').head
    d = a.matrix_world.inverted().to_3x3() @ (Vector(target_world) - hw)
    yaw = math.degrees(math.atan2(d.x, -d.y)); pitch = math.degrees(math.atan2(d.z, Vector((d.x, d.y)).length))
    yaw = max(-75, min(75, yaw)) * amount; pitch = max(-40, min(30, pitch)) * amount
    body = math.copysign(max(0.0, abs(yaw) - 30) * 0.6, yaw)     # Dec 4: big turns use the chest too (no owl head)
    hy = yaw - body
    PO.key(per, ['neck_01', 'Head'] + (['spine_02', 'spine_03'] if body else []), f)
    if body:
        PO.setr(per, 'spine_02', y=body * 0.45, frame=f + dur + 2); PO.setr(per, 'spine_03', y=body * 0.55, frame=f + dur + 2)
    PO.setr(per, 'neck_01', x=-pitch * 0.4, y=hy * 0.45, frame=f + dur)
    PO.setr(per, 'Head', x=-pitch * 0.6, y=hy * 0.55, frame=f + dur)
    gaze(per, f, 0, 0); gaze(per, f + eyes_lead, max(-12, min(12, yaw * 0.25)), max(-6, min(6, pitch * 0.2)))
    gaze(per, f + dur + 6, 0, 0)
    if hold:
        PO.key(per, ['neck_01', 'Head'] + (['spine_02', 'spine_03'] if body else []), f + dur + hold)
    sc_.frame_set(fr_); PO.upd()


def turn_to(per, f, yaw_deg, dur=14, steps=True):
    """turn the whole body on the spot to face yaw_deg (0 = facing -Y), with two small steps"""
    a = per.arm
    y0 = math.degrees(a.rotation_euler.z)
    _root_key(per, f, yaw=y0)
    _root_key(per, f + dur, yaw=yaw_deg)
    if steps:
        for k, s in enumerate(('l', 'r')):
            fm = f + int(dur * (0.25 + 0.4 * k))
            PO.key(per, ['thigh_' + s, 'calf_' + s], fm - 3)
            PO.setr(per, 'thigh_' + s, x=18, frame=fm); PO.setr(per, 'calf_' + s, x=30, frame=fm)
            PO.setr(per, 'thigh_' + s, x=0, frame=fm + 4); PO.setr(per, 'calf_' + s, x=0, frame=fm + 4)
    look_at_dir = None


def _path_at(pts, s):
    """point + direction at arc length s along a polyline"""
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length
        if s <= L or b is pts[-1]:
            u = min(s / max(L, 1e-6), 1.0)
            return a.lerp(b, u), (b - a).normalized()
        s -= L
    return pts[-1], (pts[-1] - pts[-2]).normalized()


def _round_path(pts, r=0.45, n=24):
    """round every inner corner of a polyline with a curve (radius ~r, never more than 40% of the next/last segment),
    so a walker turns over ~half a second instead of snapping 90 deg in one frame (Dec 11 walk smoothness)"""
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for a, c, b in zip(pts, pts[1:], pts[2:]):
        din, dout = (c - a), (b - c)
        rr = min(r, din.length * 0.4, dout.length * 0.4)
        if rr < 1e-3 or din.normalized().dot(dout.normalized()) > 0.999:
            out.append(c); continue
        p0, p2 = c - din.normalized() * rr, c + dout.normalized() * rr
        for i in range(n + 1):
            u = i / n
            out.append(p0 * (1 - u) ** 2 + c * 2 * u * (1 - u) + p2 * u * u)
    out.append(pts[-1])
    return out


def _curve(keys, u):
    """piecewise smooth curve through (u, value) keys, u in [0,1) wraps"""
    u %= 1.0
    for (ua, va), (ub, vb) in zip(keys, keys[1:]):
        if ua <= u <= ub:
            return va + (vb - va) * ss(0, 1, (u - ua) / max(ub - ua, 1e-6))
    return keys[-1][1]


# one gait cycle per leg, u=0 heel strike (leg forward) ... 0.6 toe off ... 1.0 next heel strike
_KNEE = [(0.0, 9), (0.1, 21), (0.25, 13), (0.38, 11), (0.5, 22), (0.62, 40), (0.75, 60), (0.87, 30), (0.96, 10), (1.0, 9)]
_FOOT = [(0.0, 14), (0.09, 0), (0.3, 0), (0.48, -14), (0.6, -22), (0.68, -10), (0.8, 2), (0.92, 8), (1.0, 14)]


def _thigh(u, A):
    """forward +A at heel strike, glides back to -0.8A at toe off (stance, linear = no foot skate), swings forward"""
    u %= 1.0
    if u < 0.6:
        return A - 1.8 * A * (u / 0.6)
    return -0.8 * A + 1.8 * A * ss(0, 1, (u - 0.6) / 0.4)


def walk(per, f0, f1, path, speed=None, amp=15.0, arms=1.0, step=1, settle=8, face_dir=True, plant=True):
    """walk along path [(x,y), ...] from f0 to f1 (stops at the end of the path).
    Real gait cycle: heel strike -> loading (knee gives) -> flat stance -> heel-off toe push -> knee folds in swing.
    Pelvis drops at each contact and rises at passing, hips twist with the legs and the chest counter-twists,
    slight forward lean, arms swing opposite the legs with a soft elbow that bends more on the forward swing."""
    pts = _round_path([Vector((p[0], p[1], 0)) for p in path])
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    Lg = leg_len(per)
    reach = Lg * (math.sin(math.radians(amp)) + math.sin(math.radians(0.8 * amp)))   # foot travel during one stance
    speed = speed or 0.6 * (Lg / 0.85) ** 0.5 * (amp / 15.0) ** 0.6                  # calm reel pace, short quick steps
    T = reach / (0.6 * speed)                                                         # s per cycle (2 steps)
    T = max(0.75, min(T, 1.5))
    z0 = per.arm.location.z
    dur = (f1 - f0) / FPS
    k_bob = 0.028 * (Lg / 0.85); sink = 0.014 * (Lg / 0.85)          # hips ride a touch lower: knees never lock straight
    t_arrive = None                                                  # Dec 10: the stride eases out after arriving (was a 1-frame snap)
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / FPS
        ramp = ss(0, 0.4, t) * (1 - ss(dur - 0.6, dur, t))
        x = t - 0.1                                                  # Dec 10: eased start + eased arrival (no velocity jumps)
        raw = speed * (0.0 if x <= 0 else (x * x / 0.8 if x < 0.4 else x - 0.2))
        Ld = 0.25
        s = raw if raw <= total - Ld else total - Ld + Ld * (1.0 - math.exp(-(raw - (total - Ld)) / Ld))
        moving = raw < total + 3 * Ld
        if not moving and t_arrive is None:
            t_arrive = t
        g = ramp * (1.0 if t_arrive is None else 1.0 - ss(t_arrive, t_arrive + 0.6, t))   # gait weight 0..1 (Dec 11: 0.6 s fade, was 0.35: hand pop on stopping)
        A = amp * g
        p, d = _path_at(pts, s)
        dd = _path_at(pts, min(total, s + 0.12))[0] - _path_at(pts, max(0.0, s - 0.12))[0]   # facing = chord over 24 cm:
        if dd.length > 1e-4:                                                                # turns ease in/out, no 4-deg steps
            d = dd.normalized()
        yaw = math.degrees(math.atan2(d.x, -d.y))
        if f > f0:                                                   # unwrap: no 360 deg spin between keys
            yaw = prev_yaw + ((yaw - prev_yaw + 180) % 360 - 180)
        prev_yaw = yaw
        u_l = t / T; u_r = u_l + 0.5
        # pelvis: lowest just after each heel strike (u=0.08 / 0.58), highest at passing (0.33 / 0.83)
        bob = -k_bob * g * (0.5 + 0.5 * math.cos(4 * math.pi * (u_l - 0.08)))
        _root_key(per, f, loc=(p.x, p.y, z0 + bob - sink * g), yaw=yaw if face_dir else None)
        th_l = _thigh(u_l, A); th_r = _thigh(u_r, A)
        for side, u, th in (('l', u_l, th_l), ('r', u_r, th_r)):
            PO.setr(per, 'thigh_' + side, x=th, z=(5.0 if side == 'l' else -5.0) * g, frame=f)   # feet on two tracks, not one line
            PO.setr(per, 'calf_' + side, x=g * _curve(_KNEE, u) * (amp / 15.0) ** 0.5, frame=f)
            PO.setr(per, 'foot_' + side, x=g * _curve(_FOOT, u), frame=f)
            # arm swings opposite its own leg (left arm back when left leg forward), elbow bends on the forward swing
            # Dec 11: own smooth swing (a cosine), not a copy of the thigh curve: that is linear in stance then eased in
            # swing, so the hand's speed jumped twice a step (3-5 cm/frame hand pops in the bug scan)
            sw = -(0.1 + 0.9 * math.cos(2 * math.pi * u)) * A * 1.45 * arms
            r_ = sw / max(amp, 1e-6); fwd_ = 0.5 * (r_ + math.sqrt(r_ * r_ + 0.05))   # smooth max(0, r): no elbow kink
            PO.setr(per, 'upperarm_' + side, x=sw + 3, frame=f)          # side angle stays the natural rest one (no flaring)
            PO.setr(per, 'lowerarm_' + side, x=16 + g * arms * (8 + 22 * fwd_), frame=f)
        tw = math.cos(2 * math.pi * u_l)                                  # +1 when left leg is forward
        PO.setr(per, 'pelvis', z=-4 * g * tw, y=1.5 * g * math.sin(2 * math.pi * u_l), frame=f)
        PO.setr(per, 'spine_01', x=3.5 * g, frame=f)
        PO.setr(per, 'spine_02', x=1.5 * g, z=2.5 * g * tw, frame=f)
        PO.setr(per, 'spine_03', z=3.5 * g * tw, frame=f)
        PO.setr(per, 'neck_01', x=-2.5 * g, y=-1.2 * g * math.sin(2 * math.pi * u_l), frame=f)
    if plant:   # stance foot stays pinned where it touched down, blended in and out (no pop at heel strike / toe off)
        Bn = per.arm.data.bones; planted = {'l': None, 'r': None}
        for f in range(f0, f1 + 1, step):
            t = (f - f0) / FPS
            for side, off in (('l', 0.0), ('r', 0.5)):
                u = (t / T + off) % 1.0
                if 0.02 <= u <= 0.5:
                    w = ss(0.02, 0.09, u) * (1 - ss(0.38, 0.5, u))          # let go early so the back leg never over-stretches
                    bpy.context.scene.frame_set(f); PO.upd()
                    fk = per.arm.matrix_world @ PO.pb(per, 'foot_' + side).head
                    if planted[side] is None:
                        planted[side] = Vector((fk.x, fk.y, Bn['foot_' + side].head_local.z))
                    PO.foot_to(per, side, fk.lerp(planted[side], w), frame=f)
                else:
                    planted[side] = None
    rest(per, f1 + settle, LEG_BONES + ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01'])
    blinks(per, f0, f1, 3)
    return speed


def walk_hand_in_hand(adult, kid, f0, f1, path, side='r', step=1):
    """adult walks with the kid on his `side`, holding hands. The kid takes more, smaller steps."""
    sx = -1 if side == 'r' else 1
    pts = [Vector((p[0], p[1], 0)) for p in path]
    off = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        right = Vector((-d.y, d.x, 0)) * -1        # walker's right when facing d
        off.append(p + right * (0.5 * (-sx)))     # kid on the SAME side as the holding hand (Dec 11: 0.5 m, at 0.4 the kid's head rubbed her upper arm)
    sp = walk(adult, f0, f1, path, arms=0.4)
    walk(kid, f0, f1, [(q.x, q.y) for q in off], speed=sp, amp=30, arms=0.3)
    ah = 'hand_' + side; kh = 'hand_' + ('l' if side == 'r' else 'r')
    for f in range(f0, f1 + 1, step):
        bpy.context.scene.frame_set(f)
        sa = adult.arm.matrix_world @ PO.pb(adult, 'upperarm_' + side).head
        sk = kid.arm.matrix_world @ PO.pb(kid, 'upperarm_' + kh[-1]).head
        mid = sa.lerp(sk, 0.6); mid.z = sk.z - 0.07
        PO.hand_to(adult, side, mid + (sa - sk).normalized() * 0.03, frame=f)
        PO.hand_to(kid, kh[-1], mid - (sa - sk).normalized() * 0.03, frame=f)
        PO.curl(adult, side, 0.7, frame=f); PO.curl(kid, kh[-1], 0.7, frame=f)


TALK = ('talk_a', 'talk_e', 'talk_o', 'talk_a', 'talk_m', 'talk_e')


def talk_gestures(per, f0, f1, seed=0, main='r'):
    """hands talk too, steered every frame: a hand (sometimes both) comes forward to chest height, palm opening UP
    towards the listener, fingers pointing forward, makes small beats on the words, then drifts back down.
    Gestures follow each other with short rests, so the arms are never dead while someone speaks."""
    sc = bpy.context.scene; rnd = random.Random(seed + 7)
    other = 'l' if main == 'r' else 'r'
    gs = []; f = f0 + rnd.randint(1, 4)
    while f + 18 < f1:
        r = rnd.random(); sides = [main] if r < 0.5 else ([other] if r < 0.75 else [main, other])
        ln = rnd.randint(18, 28); gs.append((f, min(f + ln, f1 - 2), sides, rnd.uniform(0.85, 1.1), rnd.uniform(0, 6.28)))
        f += ln + rnd.randint(2, 8)
    sc.frame_set(f0); PO.upd()
    H0 = {s: per.arm.matrix_world @ PO.pb(per, 'hand_' + s).head for s in ('l', 'r')}
    E0 = {s: per.arm.matrix_world @ PO.pb(per, 'lowerarm_' + s).head for s in ('l', 'r')}
    S0 = {s: per.arm.matrix_world @ PO.pb(per, 'upperarm_' + s).head for s in ('l', 'r')}
    Prest = {s: E0[s] + (E0[s] - (S0[s] + H0[s]) * 0.5).normalized() * 0.5 for s in ('l', 'r')}   # keeps the rest elbow
    PO.key(per, ARM_BONES, f0)
    for f in range(f0 + 1, f1 + 1):
        sc.frame_set(f); PO.upd()
        for s in ('l', 'r'):
            fwd, sd, upv = _frame(per, s)
            w, beat, big = 0.0, 0.0, 1.0
            for (a, b, sides, sz, ph) in gs:
                if s in sides and a <= f <= b + 8:
                    w = max(w, ss(a, a + 7, f) * (1 - ss(b, b + 8, f)))
                    beat = 0.5 + 0.5 * math.sin(2 * math.pi * (f - a) / 9.0 + ph); big = sz
            S = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + s).head; L = _arm_len(per, s)
            G = S + fwd * (0.5 * big) * L - sd * 0.12 * L - upv * (0.25 - 0.05 * beat) * L + sd * 0.03 * L * beat
            PO.hand_to(per, s, H0[s].lerp(G, w), pole_world=Prest[s].lerp(S + sd * 0.35 - upv * 0.6, w), frame=f, shoulder=w > 0.01)
            if w > 0.02:
                PO.palm_to(per, s, upv * 0.75 - sd * 0.45 + fwd * 0.2, frame=f, amount=w)
                PO.hand_aim(per, s, fwd * 0.85 + sd * 0.25 - upv * 0.1 * beat, w=w * 0.9, frame=f)
    for (a, b, sides, sz, ph) in gs:
        for s in sides:
            PO.curl(per, s, 0.34, 0.25, frame=a); PO.curl(per, s, 0.12, 0.05, frame=a + 6)
            PO.curl(per, s, 0.18, 0.08, frame=b); PO.curl(per, s, 0.34, 0.25, frame=b + 8)


def talk(per, f0, f1, seed=0, end='soft', nod=True, rate=3.5, hands=False):
    """mouth flaps (talk_a/e/o/m) with pauses, small head nods; eyes keep their state"""
    if hands:
        talk_gestures(per, f0, f1, seed)
    rnd = random.Random(seed); f = f0
    while f < f1:
        word = rnd.randint(2, 5)
        for _ in range(word):
            if f >= f1:
                break
            expr(per, f, mouth=rnd.choice(TALK)); f += rnd.randint(3, 4)
        expr(per, f, mouth='talk_m'); f += rnd.randint(3, 8)
    expr(per, f1, mouth=F.EXPR[end][1] if end in F.EXPR else end)
    if nod:
        for k, fk in enumerate(range(f0, f1, int(FPS / rate * 2))):
            PO.setr(per, 'Head', x=(3 if k % 2 else -1.5), frame=fk)
        PO.setr(per, 'Head', x=0, frame=f1)


# ============================================================ BATCH B
def reach_grab(per, side, f0, target_world, dur=14, hold=12, release=False):
    """hand travels to the target with a slight arc, fingers open then close on it"""
    bpy.context.scene.frame_set(f0)
    PO.upd()
    hip = per.arm.matrix_world @ PO.pb(per, 'spine_01').head; T = Vector(target_world)
    far = (T.xy - hip.xy).length; low = max(0.0, hip.z + 0.1 - T.z)
    lean = max(0.0, min(28.0, (far - 0.2) * 70 + low * 25))      # far / low targets: the body leans in, the arm does not over-stretch
    PO.key(per, ['spine_01', 'spine_02'], f0)
    if lean > 1:
        PO.setr(per, 'spine_01', x=lean * 0.6, frame=f0 + dur); PO.setr(per, 'spine_02', x=lean * 0.4, frame=f0 + dur)
        bpy.context.scene.frame_set(f0 + dur); PO.upd(); bpy.context.scene.frame_set(f0); PO.upd()
    start = per.arm.matrix_world @ PO.pb(per, 'hand_' + side).head
    PO.key(per, ['upperarm_' + side, 'lowerarm_' + side], f0)
    PO.curl(per, side, 0.25, frame=f0)
    for k in range(1, 5):
        u = ss(0, 1, k / 4)
        p = start.lerp(Vector(target_world), u) + Vector((0, 0, 0.06 * math.sin(math.pi * u)))
        bpy.context.scene.frame_set(f0 + int(dur * k / 4))                # aim from the (leaning) body at that frame
        PO.hand_to(per, side, p, frame=f0 + int(dur * k / 4))
    PO.curl(per, side, 0.0, frame=f0 + int(dur * 0.7))
    PO.curl(per, side, 0.75, frame=f0 + dur + 3)
    if hold:
        PO.key(per, ['upperarm_' + side, 'lowerarm_' + side], f0 + dur + hold)
    if lean > 1:                                                         # straighten up again once it has it
        PO.key(per, ['spine_01', 'spine_02'], f0 + dur + max(hold, 6))
        PO.setr(per, 'spine_01', x=0, frame=f0 + dur + max(hold, 6) + 12); PO.setr(per, 'spine_02', x=0, frame=f0 + dur + max(hold, 6) + 12)
    look_at(per, f0 - 4, target_world, dur=8)


def sit_chair(per, f0, seat_world, yaw=None, dur=18):
    """sit down onto a seat (seat_world = point on the seat surface); feet stay in front"""
    a = per.arm; B = a.data.bones
    hip = (a.matrix_world @ B['thigh_l'].head_local).z - a.location.z
    thigh = (B['calf_l'].head_local - B['thigh_l'].head_local).length
    p0 = a.location.copy(); yaw = math.degrees(a.rotation_euler.z) if yaw is None else yaw
    fwd = Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
    seat = Vector(seat_world)
    end = seat - fwd * 0.02 + Vector((0, 0, -hip + 0.03))
    rest(per, f0, LEG_BONES + SPINE + ARM_BONES)
    _root_key(per, f0, loc=p0, yaw=yaw)
    mid = f0 + dur // 2
    _root_key(per, mid, loc=p0.lerp(end, 0.55) + Vector((0, 0, 0.04)))      # Dec 12: +4 cm (2: feet 1.9 cm into the ground mid-sit)
    PO.setr(per, 'spine_01', x=14, frame=mid); PO.setr(per, 'spine_02', x=10, frame=mid)
    for s in ('l', 'r'):
        PO.setr(per, 'thigh_' + s, x=45, frame=mid); PO.setr(per, 'calf_' + s, x=55, frame=mid)
    _root_key(per, f0 + dur, loc=end)
    # Dec 12: measured feet: a desk pedestal / table apron / bed frame in front of the seat took the feet (5 cm). Try a few
    # leg shapes (wider, narrower, tucked under, forward) and keep the first whose legs clear the room (scan's own test)
    best = None
    for tz, cx in ((4, 88), (12, 88), (-2, 88), (4, 100), (12, 100), (4, 72), (16, 76), (20, 100)):
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(per, 'thigh_' + s, x=88, z=sx * tz, frame=f0 + dur); PO.setr(per, 'calf_' + s, x=cx, frame=f0 + dur)
            PO.setr(per, 'foot_' + s, x=-4, frame=f0 + dur)
        d = _room_depth(per, f0 + dur, ('calf', 'foot'))[0] + (abs(tz - 4) + abs(cx - 88)) * 0.0002
        if best is None or d < best[0]:
            best = (d, tz, cx)
        if d < 0.012:
            break
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(per, 'thigh_' + s, x=88, z=sx * best[1], frame=f0 + dur); PO.setr(per, 'calf_' + s, x=best[2], frame=f0 + dur)
        PO.setr(per, 'foot_' + s, x=-4, frame=f0 + dur)
    PO.setr(per, 'spine_01', x=-3, frame=f0 + dur); PO.setr(per, 'spine_02', x=2, frame=f0 + dur)
    bpy.context.scene.frame_set(f0 + dur); PO.upd()                 # hands come to rest ON the thighs
    for along, hz in ((0.62, 0.07), (0.45, 0.07), (0.3, 0.07), (0.45, 0.035), (0.3, 0.03), (0.15, 0.03)):   # Dec 12: nearer the
        for s, sx in (('l', 1), ('r', -1)):                                                                # hips / lower if a
            kn = a.matrix_world @ PO.pb(per, 'calf_' + s).head; hp = a.matrix_world @ PO.pb(per, 'thigh_' + s).head   # table apron
            tgt = hp.lerp(kn, along) + Vector((0, 0, hz)) + (a.matrix_world.to_3x3() @ Vector((-sx * 0.02, 0, 0)))  # is over the knees
            PO.hand_to(per, s, tgt, frame=f0 + dur); PO.setr(per, 'hand_' + s, x=18, frame=f0 + dur); PO.curl(per, s, 0.4, frame=f0 + dur)
        if _room_depth(per, f0 + dur, ('hand', 'lowerarm'))[0] < 0.02:
            break


def sit_floor(per, f0, spot_world, yaw=0, dur=24, style='knees'):
    """sit down on the floor: style 'knees' (knees up, hugging posture) or 'legs' (legs out in front)"""
    a = per.arm; B = a.data.bones
    hip = (a.matrix_world @ B['thigh_l'].head_local).z - a.location.z
    p0 = a.location.copy()
    rest(per, f0, LEG_BONES + SPINE)
    _root_key(per, f0, loc=p0, yaw=yaw)
    _root_key(per, f0 + dur // 2, loc=p0.lerp(Vector(spot_world), 0.5) - Vector((0, 0, hip * 0.45)))
    for s in ('l', 'r'):
        PO.setr(per, 'thigh_' + s, x=60, frame=f0 + dur // 2); PO.setr(per, 'calf_' + s, x=95, frame=f0 + dur // 2)
    PO.setr(per, 'spine_01', x=20, frame=f0 + dur // 2)
    _root_key(per, f0 + dur, loc=Vector(spot_world) - Vector((0, 0, hip - 0.07)))
    for s, sx in (('l', 1), ('r', -1)):
        if style == 'knees':
            PO.setr(per, 'thigh_' + s, x=112, z=sx * 6, frame=f0 + dur); PO.setr(per, 'calf_' + s, x=115, frame=f0 + dur)
        else:
            PO.setr(per, 'thigh_' + s, x=88, z=sx * 6, frame=f0 + dur); PO.setr(per, 'calf_' + s, x=4, frame=f0 + dur)
    PO.setr(per, 'spine_01', x=-6, frame=f0 + dur); PO.setr(per, 'spine_02', x=6, frame=f0 + dur)
    ground_lock(per, f0, f0 + dur, both=True)


def stand_up(per, f0, stand_world, dur=18):
    p_end = Vector(stand_world); p_seat = per.arm.location.copy()
    PO.key(per, LEG_BONES + SPINE, f0); _root_key(per, f0, loc=p_seat)
    PO.setr(per, 'spine_01', x=22, frame=f0 + dur // 2)
    rest(per, f0 + dur, LEG_BONES + SPINE)
    # Dec 12: measured: the spot in front of a desk chair is inside the desk (legs 5 cm in the pedestal). Keep the
    # first end spot (asked, nearer the seat, either side) where the standing legs clear the room
    yaw = math.radians(math.degrees(per.arm.rotation_euler.z)); side = Vector((math.cos(yaw), math.sin(yaw), 0))
    to = Vector((p_end.x - p_seat.x, p_end.y - p_seat.y, 0))
    cands = [p_end, p_end - to * 0.4, p_end + side * 0.3, p_end - side * 0.3, p_end - to * 0.4 + side * 0.3, p_end - to * 0.4 - side * 0.3]
    best = None
    for c in cands:
        _root_key(per, f0 + dur, loc=c)
        d = _room_depth(per, f0 + dur, ('calf', 'foot', 'thigh'))[0]
        if best is None or d < best[0] - 1e-4:
            best = (d, c)
        if d < 0.012:
            break
    _root_key(per, f0 + dur, loc=best[1])


def lean_over(per, f0, amount=1.0, dur=16, hold=24, back=True, hands=True):
    """lean over a crib / table / bed: bend at the hips and spine, head looks down
    hands=True: arms come forward with soft elbows as if resting on the rail (no dead dangling arms)"""
    rest(per, f0, SPINE + LEG_BONES + (ARM_BONES if hands else []))
    k = amount
    f = f0 + dur
    PO.setr(per, 'pelvis', x=18 * k, frame=f)
    for s in ('l', 'r'):
        PO.setr(per, 'thigh_' + s, x=18 * k, frame=f); PO.setr(per, 'calf_' + s, x=4 * k, frame=f)   # legs stay under the body (pelvis tilt swings them back)
    PO.setr(per, 'spine_01', x=12 * k, frame=f); PO.setr(per, 'spine_02', x=12 * k, frame=f); PO.setr(per, 'spine_03', x=8 * k, frame=f)
    PO.setr(per, 'neck_01', x=2 * k, frame=f); PO.setr(per, 'Head', x=-4 * k, frame=f)   # Dec 4: head stays up (was hanging)
    if hands:
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(per, 'clavicle_' + s, x=4, z=-sx * 5, frame=f)
            PO.setr(per, 'upperarm_' + s, x=30 * k, z=-sx * 26, frame=f); PO.setr(per, 'lowerarm_' + s, x=42, frame=f)
            PO.setr(per, 'hand_' + s, x=-14, frame=f); PO.curl(per, s, 0.45, frame=f)
    if hold:
        PO.key(per, SPINE + LEG_BONES + (ARM_BONES if hands else []), f + hold)
        if back:
            rest(per, f + hold + dur, SPINE + LEG_BONES + (ARM_BONES if hands else []))


def carry(adult, child, f0, f1=None, cradle=True, step=1, look_down=True):
    """child held in the adult's arms like the tinyplanetlab hallway reel: lying across both forearms,
    head up on the adult's LEFT shoulder, knees draped over the RIGHT forearm, asleep.
    The child is parented to the adult's chest bone so it follows a walk. Call AFTER walk() so the
    arm pose here overrides the walk arm swing (same frame step)."""
    from mathutils import Matrix
    f1 = f1 or f0
    for f in range(f0, f1 + 1, step):
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(adult, 'upperarm_' + s, x=34, y=0, z=-sx * 22, frame=f)
            PO.setr(adult, 'lowerarm_' + s, x=96, y=sx * 6, z=0, frame=f)
            PO.setr(adult, 'hand_' + s, x=10, frame=f)
            PO.curl(adult, s, 0.45, frame=f)
        if look_down:
            PO.setr(adult, 'neck_01', x=8, frame=f); PO.setr(adult, 'Head', x=16, y=-6, frame=f)
    bpy.context.scene.frame_set(f0); PO.upd()
    A3 = adult.arm.matrix_world.to_3x3()
    chest = adult.arm.matrix_world @ PO.pb(adult, 'spine_02').tail
    fwd, right, up = A3 @ Vector((0, -1, 0)), A3 @ Vector((-1, 0, 0)), Vector((0, 0, 1))
    Bc = child.arm.data.bones
    hip_c = Bc['thigh_l'].head_local.z
    if cradle:
        zc = (-right * 0.93 + up * 0.37).normalized()                # child's head towards the adult's left shoulder
        front = (up * 0.85 - fwd * 0.45); front = (front - zc * front.dot(zc)).normalized()   # face up, turned to the adult
        yc = -front; xc = yc.cross(zc)
        R = Matrix((xc, yc, zc)).transposed()
        hips = chest + fwd * 0.17 + right * 0.02 - up * 0.17          # centred in the arms
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(child, 'thigh_' + s, x=75, z=sx * 6, frame=f0); PO.setr(child, 'calf_' + s, x=98, frame=f0)   # Dec 12: knees more bent: calves fold off his forearm
            PO.setr(child, 'upperarm_' + s, x=4, z=-sx * 4, frame=f0); PO.setr(child, 'lowerarm_' + s, x=75, y=sx * 10, frame=f0)   # asleep: hands on the belly (Dec 11: x=20 reached into his face)
            PO.curl(child, s, 0.45, frame=f0)
        PO.setr(child, 'Head', z=20, frame=f0)
    else:   # sitting on the forearm, facing the adult
        R = (A3 @ Matrix.Rotation(math.pi, 3, 'Z'))
        hips = chest + fwd * 0.17 + right * 0.1 - up * 0.3
        for s in ('l', 'r'):
            PO.setr(child, 'thigh_' + s, x=80, z=(18 if s == 'l' else -18), frame=f0); PO.setr(child, 'calf_' + s, x=70, frame=f0)
    M = Matrix.Translation(hips - R @ Vector((0, 0, hip_c))) @ R.to_4x4()
    child.arm.parent = adult.arm; child.arm.parent_type = 'BONE'; child.arm.parent_bone = 'spine_02'
    PO.upd(); child.arm.matrix_world = M
    if cradle:
        _settle_on_arms(adult, child, f0, fwd, up, arms=False)
    if cradle:          # Dec 11: the sleeping child's hands rest on its own tummy (a hanging arm went 10 cm into his belly)
        bpy.context.scene.frame_set(f0); PO.upd()
        C3 = child.arm.matrix_world.to_3x3(); cf = (C3 @ Vector((0, -1, 0))).normalized()
        for s, sx in (('l', 1), ('r', -1)):
            cs = (C3 @ Vector((sx, 0, 0))).normalized()
            belly = _skin_pt(child, child.arm.matrix_world @ PO.pb(child, 'spine_02').head + cs * 0.04, cf, gap=0.03)
            csh = child.arm.matrix_world @ PO.pb(child, 'upperarm_' + s).head
            PO.hand_to(child, s, belly, pole_world=csh + cs * 0.4 - cf * 0.05 - (C3 @ Vector((0, 0, 1))) * 0.2, frame=f0)
    if cradle:          # Dec 11: hands come to the child (IK onto its underside), not a fixed arm pose it sinks into
        for f in range(f0, f1 + 1, step):
            bpy.context.scene.frame_set(f); PO.upd()
            M = adult.arm.matrix_world.to_3x3(); upv = Vector((0, 0, 1))
            for s, sx, bone, along in (('l', 1, 'spine_03', 0.0), ('r', -1, 'calf_l', 0.0)):
                p = child.arm.matrix_world @ PO.pb(child, bone).head
                if bone == 'calf_l':
                    p = p.lerp(child.arm.matrix_world @ PO.pb(child, 'calf_r').head, 0.5)
                tgt = _skin_pt(child, p, -upv, gap=0.045 if bone == 'calf_l' else 0.035)   # palm just under the child
                sh = adult.arm.matrix_world @ PO.pb(adult, 'upperarm_' + s).head
                side = M @ Vector((sx, 0, 0))
                PO.hand_to(adult, s, tgt, pole_world=sh + side * 0.5 - upv * 0.6 - (M @ Vector((0, -1, 0))) * 0.1, frame=f)
                PO.curl(adult, s, 0.45, frame=f)
    expr(child, f0, 'asleep'); expr(adult, f0, 'soft')


def _settle_on_arms(adult, child, f, fwd, up, tol=0.03, push=None, arms=True):
    """Dec 11 bug guard: a carried child was placed by guessed offsets (thigh 11.7 cm in the adult's belly, his
    forearm 8.7 cm in the child). Measured like the scan: move the child out from the adult's body, then up until
    the adult's arms are UNDER it (resting, < tol squash), never further: the child still lies on the arms."""
    from mathutils import Matrix
    push = push or fwd; out = upw = 0.0
    for _ in range(24):
        dt = _part_depth(child, adult, f, b_parts=('pelvis', 'spine', 'neck', 'thigh', 'clavicle'))[0]
        da = _part_depth(adult, child, f, ('lowerarm', 'hand'))[0] if arms else 0.0   # forearms carry the child
        if dt > tol and out < 0.15:
            st = min(0.03, dt * 0.6, 0.15 - out); mv = push * st; out += st
        elif arms and da > tol and upw < 0.16:
            st = min(0.02, da * 0.5, 0.16 - upw); mv = up * st; upw += st
        else:
            break
        child.arm.matrix_world = Matrix.Translation(mv) @ child.arm.matrix_world; PO.upd()


def _skin_pt(per, pt, out, gap=0.0):
    """point on per's posed skin (body + head): a ray from outside along -out toward pt, then + out * gap
    (same as handling._skin; kept here so motions.py needs no import of handling)"""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    out = Vector(out).normalized(); best = None
    # Dec 11: every mesh of the person, as the bug scan sees them (skin, clothes, hair). Looking up '<name>_body/_head/
    # _hair' missed some characters' meshes and silently returned a point INSIDE them (pat_head hand 8 cm in the head)
    for ob in _sck().person_objs(per):
        ev = ob.evaluated_get(dg); mi = ev.matrix_world.inverted()
        t = BVHTree.FromObject(ev, dg)
        o = mi @ (pt + out * 0.6); d = (mi.to_3x3() @ -out).normalized()
        hit = t.ray_cast(o, d)[0]                         # Dec 11: no length limit (it is in the mesh's own, scaled units)
        if hit is not None:
            w = ev.matrix_world @ hit
            if best is None or (w - pt).dot(out) > (best - pt).dot(out):
                best = w
    return (best if best is not None else pt) + out * gap


def _hug_pose(a, b, f0, dur, f, spread=0.0):
    """one try of hug's arms at frame f; spread (m) moves the high arms up and the low arms down, elbows wider"""
    bpy.context.scene.frame_set(f0 + dur); PO.upd()
    for p, o in ((a, b), (b, a)):
        back = o.arm.matrix_world @ PO.pb(o, 'spine_03').head
        ofwd = o.arm.matrix_world.to_3x3() @ Vector((0, -1, 0)); oside = o.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))
        gap = (p.arm.location.xy - o.arm.location.xy).length
        if gap > 0.45:                                       # further apart: lean in so arms reach round, not through
            PO.setr(p, 'spine_01', x=min(18, (gap - 0.45) * 90), frame=f); PO.upd()
        psh = (p.arm.matrix_world @ PO.pb(p, 'upperarm_l').head).z; osh = (o.arm.matrix_world @ PO.pb(o, 'upperarm_l').head).z
        hi = (p is a) if abs(psh - osh) < 0.12 else psh < back.z + 0.05     # same height: one high, one low (arms don't cross)
        psd = p.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))
        for s, sx in (('l', 1), ('r', -1)):
            side = psd * sx                                  # p's own left / right
            sh = p.arm.matrix_world @ PO.pb(p, 'upperarm_' + s).head
            dz = Vector((0, 0, ((-0.12 if s == 'l' else 0.02) + spread) if hi else (-0.25 - spread)))
            palm = _skin_pt(o, back + side * 0.06 + dz, -ofwd, gap=0.04)     # palm centre on the back
            fing = -side                                     # fingers across the back, toward the spine
            if (palm - sh).length > _arm_len(p, s) * 0.95:   # short arms (a kid round an adult): hand on the ribs
                palm = _skin_pt(o, back + side * 0.08 + ofwd * 0.02 + Vector((0, 0, -0.1)), side, gap=0.04)
                fing = -ofwd
                pn = -side
            else:
                pn = ofwd
            tgt = palm - fing * 0.05                         # the wrist sits 5 cm back from the palm centre
            pole = sh + side * (1.0 + spread * 6) - ofwd * 0.15 - Vector((0, 0, 0.3))   # elbow well out, a bit back and down: round the ribs
            PO.hand_to(p, s, tgt, pole_world=pole, frame=f)
            PO.hand_orient(p, s, fing, pn, frame=f)
            PO.curl(p, s, 0.2, frame=f)
        PO.setr(p, 'spine_02', x=6, frame=f); PO.setr(p, 'Head', y=-20, z=8, x=6, frame=f)   # face turned aside: cheek by cheek, never head in head


def hug(a, b, f0, dur=14, hold=30, a_kneels=False):
    """two people hug: they face each other (call after placing them ~0.42 m apart, facing: closer and the heads touch), arms wrap around.
    Bug guard (Dec 10): the hands land ON the other's back (ray onto the posed skin, palm 3.5 cm out) and the
    elbows are pushed out and back, so forearms go round the ribs instead of through them."""
    bpy.context.scene.frame_set(f0)
    for p in (a, b):
        PO.key(p, ARM_BONES + ['spine_02', 'Head', 'neck_01'], f0)
    # Dec 11: measured: pose both, test arm-in-arm / arm-in-body depth like the bug scan, spread the high and the low
    # pair of arms further apart (and elbows wider) until nothing sinks in more than 3 cm
    for f in (f0 + dur, f0 + dur + hold):
        for k in range(6):
            _hug_pose(a, b, f0, dur, f, spread=0.035 * k)
            d = max(_part_depth(a, b, f, ('upperarm', 'lowerarm'))[0], _part_depth(b, a, f, ('upperarm', 'lowerarm'))[0])
            if d < 0.02:                                     # 2 cm: idle arm sway adds ~1 cm after the hold
                break
    # Dec 11: a real release: the arms open out wide first, then drop to rest (unwrapping straight back to the rest
    # pose crossed the two pairs of forearms, 4.2 cm, f57-79)
    fr_ = f0 + dur + hold
    for p, lag in ((a, 7), (b, 0)):
        PO.key(p, ARM_BONES, fr_ + lag)
    for p, o, lag in ((a, b, 7), (b, a, 0)):              # hands slide round to the partner's sides, out in front, down
        bpy.context.scene.frame_set(fr_ + lag); PO.upd()      # (the LOW arms let go first, then the high ones come down)
        P3 = p.arm.matrix_world.to_3x3(); pfw = P3 @ Vector((0, -1, 0))
        oc = o.arm.matrix_world @ PO.pb(o, 'spine_02').head
        for s, sx in (('l', 1), ('r', -1)):
            ps = P3 @ Vector((sx, 0, 0)); sh = p.arm.matrix_world @ PO.pb(p, 'upperarm_' + s).head
            flank = _skin_pt(o, oc + ps * 0.12, ps, gap=0.07)
            pole = sh + ps * (0.35 if lag == 0 else 0.8) - Vector((0, 0, 0.8 if lag == 0 else 0.3))   # low arms: elbows DOWN (out = through the high forearms)
            PO.hand_to(p, s, flank, pole_world=pole, frame=fr_ + lag + 6)
            PO.hand_to(p, s, sh + ps * 0.28 + pfw * 0.22 - Vector((0, 0, 0.32)), pole_world=pole, frame=fr_ + lag + 12)
    for p, lag in ((a, 7), (b, 0)):
        rest(p, fr_ + lag + 22, ARM_BONES)
        PO.setr(p, 'spine_02', x=0, frame=fr_ + 14); PO.setr(p, 'Head', x=0, y=0, z=0, frame=fr_ + 14)
    expr(a, f0 + dur, 'eyes_closed'); expr(b, f0 + dur, 'joy'); expr(a, fr_ + 8, 'smile')


def lie_asleep(per, f0, f1, bed_top_world, yaw=0, breath=1.0):
    """lie on the back on a bed / floor, eyes closed, slow breathing. Head towards +Y of the given yaw"""
    PO.rest_head(per)                                  # bug guard: a resting head may tilt 30 deg, not 15
    z = Vector(bed_top_world)
    _root_key(per, f0, loc=z + Vector((0, 0, 0.11)), rot=(math.radians(-90), 0, math.radians(yaw)))
    up = 0.0; PO.upd(); hd = per.arm.matrix_world @ PO.pb(per, 'Head').head                   # a real bed: the quilt + pillow carry the
    for ob in bpy.context.scene.objects:                                            # body 3 cm higher than the bare mattress
        if ob.type == 'MESH' and ob.name.startswith('pillow') and (ob.matrix_world.translation - hd).length < 0.45:
            _root_key(per, f0, loc=z + Vector((0, 0, 0.145))); up = 29.0; break      # and the back leans up onto the pillow
    PO.setr(per, 'spine_01', x=up * 0.5, frame=f0); PO.setr(per, 'neck_01', x=-up * 0.3, frame=f0)   # (audit: body was INSIDE it)
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(per, 'upperarm_' + s, x=4, z=-sx * 6, frame=f0); PO.setr(per, 'lowerarm_' + s, x=20, frame=f0); PO.curl(per, s, 0.35, frame=f0)
        PO.setr(per, 'thigh_' + s, x=4, frame=f0); PO.setr(per, 'calf_' + s, x=6, frame=f0); PO.setr(per, 'foot_' + s, x=-30, frame=f0)
    PO.setr(per, 'Head', z=14, frame=f0)
    for f in range(f0, f1 + 1, 6):
        br = math.sin(2 * math.pi * f / FPS / 4.5)
        PO.setr(per, 'spine_02', x=up * 0.3 - 2.0 * breath * br, frame=f); PO.setr(per, 'spine_03', x=up * 0.2 - 1.5 * breath * br, frame=f)
    if up:                                                                           # arms rest on the belly, not down into the pillow
        bpy.context.scene.frame_set(f0); PO.upd(); A = per.arm.matrix_world; k = per.arm.data.bones['thigh_l'].head_local.z
        A3 = A.to_3x3(); be = (A @ PO.pb(per, 'spine_01').head).lerp(A @ PO.pb(per, 'spine_02').head, 0.7); up_ = Vector((0, 0, 1))
        for s, sx in (('l', 1), ('r', -1)):
            sd = A3 @ Vector((sx, 0, 0)); ft = A3 @ Vector((0, 0, -1)); w = be + up_ * (0.06 + 0.09 * k) + ft * 0.03 + sd * 0.13 * k
            _put(per, s, f0, wrist=w, F=(ft * 0.45 - sd * 0.8 - up_ * 0.1).normalized(), P=-up_, pole=w + sd * 0.5 - up_ * 0.3)
            PO.curl(per, s, 0.25, frame=f0)
    expr(per, f0, 'asleep')


# ============================================================ BATCH C
def kneel(per, f0, dur=18, down=True):
    """go down on one knee (right knee on the floor, left foot planted in front) and come back up if down=False"""
    a = per.arm; B = a.data.bones
    Lt = (B['calf_l'].head_local - B['thigh_l'].head_local).length
    p0 = a.location.copy()
    if down:
        rest(per, f0, LEG_BONES + SPINE); _root_key(per, f0, loc=p0)
        _root_key(per, f0 + dur, loc=p0 - Vector((0, 0, Lt * 0.98)))
        PO.setr(per, 'thigh_l', x=88, frame=f0 + dur); PO.setr(per, 'calf_l', x=88, frame=f0 + dur); PO.setr(per, 'foot_l', x=-2, frame=f0 + dur)
        PO.setr(per, 'thigh_r', x=-8, frame=f0 + dur); PO.setr(per, 'calf_r', x=100, frame=f0 + dur); PO.setr(per, 'foot_r', x=30, frame=f0 + dur)
        PO.setr(per, 'spine_01', x=6, frame=f0 + dur)
    else:
        PO.key(per, LEG_BONES + SPINE, f0); _root_key(per, f0, loc=p0)
        _root_key(per, f0 + dur, loc=p0 + Vector((0, 0, Lt * 0.98)))
        rest(per, f0 + dur, LEG_BONES + SPINE)


def _arm_len(per, side):
    B = per.arm.data.bones
    return ((B['lowerarm_' + side].head_local - B['upperarm_' + side].head_local).length +
            (B['hand_' + side].head_local - B['lowerarm_' + side].head_local).length) * per.arm.matrix_world.to_scale().x


def _bez(p0, p1, p2, t):
    return p0 * (1 - t) ** 2 + p1 * 2 * (1 - t) * t + p2 * t * t


def wave(per, f0, dur=40, side='r', waves=3):
    """friendly wave, hand steered along a real path EVERY frame (no euler in-betweens):
    1 raise: elbow bends first, the hand comes up close in front of the body, then opens out beside the head
    2 wave: forearm rocks side to side from the elbow (~7 frames per swing), amplitude eases in/out, palm to the front
    3 lower: back down the same way, in front of the body (never a stiff T-arc)
    body: a little head tilt and a lean away from the waving arm, a small shoulder bounce on each swing"""
    sc = bpy.context.scene; sx = 1 if side == 'l' else -1
    up_f, down_f = 10, 11                       # raise / lower frames
    sw = 7.0                                    # frames per swing
    n = max(2, min(waves * 2, int((dur - up_f - down_f) / sw)))
    w0 = f0 + up_f; w1 = w0 + int(n * sw); f1 = w1 + down_f
    sc.frame_set(f0); PO.upd()
    M = per.arm.matrix_world.to_3x3()
    fwd, sd, upv = M @ Vector((0, -1, 0)), M @ Vector((sx, 0, 0)), Vector((0, 0, 1))
    S = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
    L = _arm_len(per, side)
    H0 = per.arm.matrix_world @ PO.pb(per, 'hand_' + side).head
    C = S + sd * 0.46 * L + fwd * 0.18 * L + upv * 0.40 * L            # wave spot: out beside the head (clear of it), a bit forward
    Mid = S + fwd * 0.42 * L + sd * 0.06 * L - upv * 0.12 * L           # raise / lower pass in front of the chest
    pole = lambda: per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head + sd * 0.7 - upv * 0.5 + fwd * 0.15
    bones = ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side]
    PO.key(per, bones + ['spine_02', 'Head'], f0)
    A = 0.17 * L                                                         # side-to-side swing of the hand
    for f in range(f0 + 1, f1 + 1):
        sc.frame_set(f); PO.upd()
        if f <= w0:                                                      # raise
            t = ss(0, 1, (f - f0) / up_f); P = _bez(H0, Mid, C, t)
        elif f <= w1:                                                    # wave
            u = (f - w0) / sw; env = ss(0, 0.6, u) * (1 - ss(n - 0.6, n, u))
            ph = math.sin(math.pi * u)                                   # one swing per sw frames
            P = C + sd * (A * env * ph) - upv * (0.035 * L * env * ph * ph)   # arc around the elbow (dips at the ends)
        else:                                                            # lower
            t = ss(0, 1, (f - w1) / down_f); P = _bez(C, Mid, H0, t)
        PO.hand_to(per, side, P, pole_world=pole(), frame=f)
        if w0 - 4 <= f <= w1 + 3:
            PO.palm_to(per, side, fwd * 0.9 - sd * 0.2, frame=f, amount=min(1.0, (f - (w0 - 4)) / 4.0, (w1 + 3 - f) / 3.0 + 0.0))
            ph = math.sin(math.pi * (f - w0) / sw) if w0 < f <= w1 else 0.0
            PO.setr(per, 'hand_' + side, x=-6, z=-sx * 12 * ph, frame=f)     # wrist flicks against the swing
    PO.curl(per, side, 0.34, 0.25, frame=f0); PO.curl(per, side, 0.06, 0.0, frame=w0 - 2)
    PO.curl(per, side, 0.06, 0.0, frame=w1); PO.curl(per, side, 0.34, 0.25, frame=f1 + 2)
    PO.setr(per, 'spine_02', z=-sx * 3.5, frame=w0); PO.setr(per, 'Head', z=sx * 5, frame=w0 + 2)  # lean away, head tilts in
    PO.setr(per, 'spine_02', z=-sx * 3.5, frame=w1); PO.setr(per, 'Head', z=sx * 5, frame=w1)
    PO.setr(per, 'spine_02', z=0, frame=f1 + 4); PO.setr(per, 'Head', z=0, frame=f1 + 6)
    rest(per, f1 + 6, ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side])
    expr(per, f0, 'smile'); expr(per, w0, 'grin'); expr(per, f1, 'smile')


def point(per, f0, target_world, side='r', dur=10, hold=24):
    """point at something, hand steered every frame:
    eyes + head find the target first, the arm comes up IN FRONT (elbow bent) and reaches out with a tiny overshoot,
    index out / other fingers curled, two small 'look, there!' pumps, a glance back to camera, then the arm lowers
    the same way it came. Body leans a touch towards the target."""
    sc = bpy.context.scene; sx = 1 if side == 'l' else -1
    T = Vector(target_world)
    look = f0; r0 = f0 + 5; r1 = r0 + max(8, dur); h1 = r1 + max(12, hold); l1 = h1 + 11
    sc.frame_set(f0); PO.upd()
    M = per.arm.matrix_world.to_3x3()
    fwd, sd, upv = M @ Vector((0, -1, 0)), M @ Vector((sx, 0, 0)), Vector((0, 0, 1))
    S = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
    L = _arm_len(per, side)
    H0 = per.arm.matrix_world @ PO.pb(per, 'hand_' + side).head
    d = (T - S).normalized()
    Pt = S + d * 0.93 * L                                                # held point position (elbow just soft)
    Po = S + d * 1.0 * L                                                 # overshoot
    Mid = S + fwd * 0.38 * L + sd * 0.05 * L - upv * 0.18 * L + d * 0.12 * L
    bones = ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side]
    PO.key(per, bones, r0)
    look_at(per, look, T, dur=7, hold=(h1 - 14) - look - 7)
    for f in range(r0 + 1, l1 + 1):
        sc.frame_set(f); PO.upd()
        sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
        pole = sh + sd * 0.55 - upv * 0.55 + fwd * 0.1
        if f <= r1:                                                      # raise in front, reach, overshoot
            t = ss(0, 1, (f - r0) / (r1 - r0)); P = _bez(H0, Mid, Po, t)
        elif f <= h1:                                                    # settle + two emphasis pumps
            u = (f - r1) / max(1, h1 - r1)
            pump = 0.04 * L * (math.sin(math.pi * min(1, u / 0.22)) + math.sin(math.pi * max(0, min(1, (u - 0.28) / 0.22))))
            P = Pt.lerp(Po, max(0.0, 1 - (f - r1) / 4.0)) + d * pump
        else:                                                            # lower back the same way
            t = ss(0, 1, (f - h1) / (l1 - h1)); P = _bez(Pt, Mid, H0, t)
        PO.hand_to(per, side, P, pole_world=pole, frame=f)
        wa = ss(r0 + 2, r1 - 1, f) * (1 - ss(h1 + 1, h1 + 7, f))            # wrist lines up with the arm while pointing
        if wa > 0.01:
            PO.palm_to(per, side, -upv * 0.75 - sd * 0.35, frame=f, amount=wa)    # palm turned down / in
            PO.hand_aim(per, side, (P - (per.arm.matrix_world @ PO.pb(per, 'lowerarm_' + side).head)) * 0.6 + d * 0.4, w=wa, frame=f)
    fi = r0 + 3                                                          # index straightens, others curl
    for fn in ('middle', 'ring', 'pinky'):
        PO.setr(per, f'{fn}_01_{side}', x=34, frame=r0); PO.setr(per, f'{fn}_02_{side}', x=40, frame=r0)
        PO.setr(per, f'{fn}_01_{side}', x=82, frame=fi); PO.setr(per, f'{fn}_02_{side}', x=92, frame=fi)
        PO.setr(per, f'{fn}_01_{side}', x=82, frame=h1); PO.setr(per, f'{fn}_02_{side}', x=92, frame=h1)
    PO.setr(per, f'index_01_{side}', x=30, frame=r0); PO.setr(per, f'index_02_{side}', x=30, frame=r0)
    PO.setr(per, f'index_01_{side}', x=0, frame=fi); PO.setr(per, f'index_02_{side}', x=0, frame=fi)
    PO.setr(per, f'index_01_{side}', x=0, frame=h1); PO.setr(per, f'index_02_{side}', x=0, frame=h1)
    PO.setr(per, f'thumb_01_{side}', x=40, frame=fi); PO.setr(per, f'thumb_01_{side}', x=40, frame=h1)
    PO.curl(per, side, 0.34, 0.25, frame=l1 + 2)
    PO.setr(per, 'spine_02', x=3, z=-sx * 3, frame=r1); PO.setr(per, 'spine_02', x=3, z=-sx * 3, frame=h1)   # lean in a touch
    PO.setr(per, 'spine_02', x=0, z=0, frame=l1)
    look_at(per, h1 - 12, per.arm.matrix_world @ PO.pb(per, 'Head').head + fwd * 3 + Vector((0, 0, 0.1)), dur=6, hold=5)  # glance back
    look_at(per, h1 + 2, per.arm.matrix_world @ PO.pb(per, 'Head').head + fwd * 3, dur=8)
    expr(per, look, 'surprised'); expr(per, h1 - 12, 'grin'); expr(per, l1, 'smile')


def _leg_bits(per):
    B = per.arm.data.bones
    return (B['calf_l'].head_local - B['thigh_l'].head_local).length, (B['foot_l'].head_local - B['calf_l'].head_local).length


def _crouch(per, f, base, thigh, calf, foot=None, lift=0.0):
    """bend both legs (thigh forward, knee back) and drop the root so the feet stay on the floor (+lift = airborne)"""
    L1, L2 = _leg_bits(per)
    h = L1 * math.cos(math.radians(thigh)) + L2 * math.cos(math.radians(calf - thigh))
    _root_key(per, f, loc=base - Vector((0, 0, (L1 + L2) - h - lift)))
    for s in ('l', 'r'):
        PO.setr(per, 'thigh_' + s, x=thigh, frame=f); PO.setr(per, 'calf_' + s, x=calf, frame=f)
        PO.setr(per, 'foot_' + s, x=(thigh - calf) if foot is None else foot, frame=f)


def ground_lock(per, f0, f1, floor=0.0, both=False, xy=False):
    """bake root z so the lower ankle never dips under its rest height (in-betweens of bent legs sink otherwise)"""
    sc = bpy.context.scene; a = per.arm; B = a.data.bones; fix = []; c0 = None
    for f in range(f0, f1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        dz = min((a.matrix_world @ a.pose.bones["foot_" + s].head).z - B["foot_" + s].head_local.z * a.matrix_world.to_scale().z for s in ("l", "r"))
        c = sum(((a.matrix_world @ a.pose.bones["foot_" + s].head) for s in ("l", "r")), Vector()) / 2
        c0 = c.copy() if c0 is None else c0
        fix.append((f, a.location.copy(), floor - dz, (c0 - c) if xy else Vector()))
    for f, loc, d, dxy in fix:
        if d > 0.002 or (both and d < -0.002) or dxy.xy.length > 0.002:
            a.location = loc + Vector((dxy.x, dxy.y, d if (d > 0 or both) else 0)); a.keyframe_insert("location", frame=f)


def _arms_to(per, f, fn, curl=None):
    """both wrists to fn(shoulder, up, fwd, side, armlen) with elbows pointing down/out"""
    bpy.context.scene.frame_set(f); PO.upd()
    M = per.arm.matrix_world.to_3x3(); up = M @ Vector((0, 0, 1)); fwd = M @ Vector((0, -1, 0))
    B = per.arm.data.bones
    for s, sx in (('l', 1), ('r', -1)):
        side = M @ Vector((sx, 0, 0))
        sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + s).head
        al = (B['lowerarm_' + s].head_local - B['upperarm_' + s].head_local).length + (B['hand_' + s].head_local - B['lowerarm_' + s].head_local).length
        tgt, pole = fn(sh, up, fwd, side, al)
        PO.hand_to(per, s, tgt, pole_world=pole, frame=f)
        if curl is not None:
            PO.curl(per, s, curl, frame=f)


def jump(per, f0, height=0.22):
    """happy kid jump (photo-moment style): dip with arms swung back, spring up with arms thrown up in a V,
    knees tuck at the top, land soft into a bend, bounce back to standing (~38 frames)"""
    base = per.arm.location.copy()
    bones = LEG_BONES + SPINE + ARM_BONES
    rest(per, f0, bones); _root_key(per, f0, loc=base)
    c = f0 + 9                                                         # anticipation dip (Dec 11: 9 f)
    _crouch(per, c, base, 50, 92)
    PO.setr(per, 'spine_01', x=22, frame=c); PO.setr(per, 'spine_02', x=8, frame=c); PO.setr(per, 'Head', x=-10, frame=c)
    _arms_to(per, c, lambda sh, up, fw, sd, al: (sh - up * al * 0.72 - fw * al * 0.55 + sd * 0.06, sh + sd * 0.25 - fw * 0.1), 0.4)
    t = c + 11                                                         # take-off (Dec 11: 10 f, 8 popped the hands)
    _crouch(per, t, base, 4, 6, foot=30, lift=0.06)
    PO.setr(per, 'spine_01', x=2, frame=t); PO.setr(per, 'spine_02', x=-4, frame=t)
    _arms_to(per, t, lambda sh, up, fw, sd, al: (sh + up * al * 0.55 + fw * al * 0.55 + sd * al * 0.15, sh + sd * 0.4 - up * 0.1), 0.1)
    top = t + 6                                                        # apex: knees tucked, arms up in a V
    _crouch(per, top, base, 48, 85, foot=15, lift=height)
    PO.setr(per, 'spine_01', x=-4, frame=top); PO.setr(per, 'spine_02', x=-6, frame=top); PO.setr(per, 'Head', x=-8, frame=top)
    _arms_to(per, top, lambda sh, up, fw, sd, al: (sh + up * al * 0.82 + sd * al * 0.45 + fw * al * 0.12, sh + sd * 0.5 - fw * 0.05), 0.0)
    dn = top + 5                                                       # coming down: legs reach for the floor
    _crouch(per, dn, base, 12, 20, foot=10, lift=0.05)
    _arms_to(per, dn, lambda sh, up, fw, sd, al: (sh + up * al * 0.3 + sd * al * 0.6 + fw * al * 0.2, sh + sd * 0.5 - up * 0.2), 0.1)
    ld = dn + 9                                                        # land soft (Dec 11: 7 f, 5 stopped the fall in 2 frames)
    _crouch(per, ld, base, 46, 84)
    PO.setr(per, 'spine_01', x=18, frame=ld); PO.setr(per, 'spine_02', x=6, frame=ld); PO.setr(per, 'Head', x=-6, frame=ld)
    _arms_to(per, ld, lambda sh, up, fw, sd, al: (sh - up * al * 0.4 + fw * al * 0.55 + sd * al * 0.3, sh + sd * 0.4 - up * 0.3), 0.3)
    _crouch(per, ld + 6, base, 8, 12)                                   # little bounce up
    PO.setr(per, 'spine_01', x=2, frame=ld + 6)
    rest(per, ld + 13, bones); _root_key(per, ld + 13, loc=base)
    ground_lock(per, f0, ld + 13)
    expr(per, f0, 'smile'); expr(per, c, 'grin'); expr(per, top, 'laugh'); expr(per, ld + 13, 'grin')


def cry_shake(per, f0, f1, hands_to_face=True):
    """crying: shoulders drop, head bows, fists come up to rub the eyes (elbows down), small sobbing shakes"""
    expr(per, f0, 'teary'); expr(per, f0 + 10, 'cry')
    PO.key(per, ['neck_01', 'Head', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r'] + ARM_BONES, f0)
    PO.setr(per, 'spine_02', x=8, frame=f0 + 12); PO.setr(per, 'neck_01', x=10, frame=f0 + 12); PO.setr(per, 'Head', x=12, frame=f0 + 12)
    if hands_to_face:
        bpy.context.scene.frame_set(f0 + 12); PO.upd()
        hb = PO.pb(per, 'Head'); mw = per.arm.matrix_world
        hc = mw @ ((hb.head + hb.tail) * 0.5)
        hfw = (mw.to_3x3() @ (hb.matrix.to_3x3() @ Vector((0, 0, -1)))).normalized()   # Head bone -Z = face forward
        if hfw.dot(mw.to_3x3() @ Vector((0, -1, 0))) < 0:
            hfw = -hfw
        r = per.head_r
        def eyes(dz):
            def fn(sh, up, fw, sd, al):
                return (hc + hfw * r * 1.12 + sd * r * 0.42 - up * r * (0.12 + dz), sh - up * 0.35 + fw * 0.12 + sd * 0.12)
            return fn
        _arms_to(per, f0 + 16, eyes(0.0), 0.65)
        for k, f in enumerate(range(f0 + 22, f1 - 2, 8)):                # rub the eyes a little
            _arms_to(per, f, eyes(0.08 if k % 2 else -0.04), 0.65)
    for k, f in enumerate(range(f0 + 16, f1, 4)):                        # sobs: quick shoulder lift + chest jerk
        a = 4.0 if k % 2 else -1.0
        for s in ('l', 'r'):
            PO.setr(per, 'clavicle_' + s, x=a, frame=f)
        PO.setr(per, 'spine_03', x=a * 0.7, frame=f)


def turn_around(per, f0, dur=18):
    yaw = math.degrees(per.arm.rotation_euler.z)
    turn_to(per, f0, yaw + 180, dur)


def laugh_bounce(per, f0, f1):
    """big laugh: leans back on the burst, shoulders and chest bounce on a ~5-frame rhythm that dies down,
    head tips back and tilts, one hand comes to the belly and the other to the chest and they ride the bounce,
    then it settles with a last chuckle and the hands drop."""
    sc = bpy.context.scene
    b0 = f0 + 6; b1 = f1 - 10
    sc.frame_set(f0); PO.upd()
    H0 = {s: per.arm.matrix_world @ PO.pb(per, 'hand_' + s).head for s in ('l', 'r')}
    PO.key(per, ['spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head', 'clavicle_l', 'clavicle_r'] + ARM_BONES, f0)
    PO.setr(per, 'spine_02', x=-2, frame=f0 + 3)                          # anticipation: small intake
    for k, f in enumerate(range(b0, b1, 5)):                              # bounces, dying down
        g = max(0.35, 1 - k / 10.0)
        PO.setr(per, 'spine_02', x=-7 * g, frame=f); PO.setr(per, 'spine_03', x=-3 * g, frame=f)
        PO.setr(per, 'Head', x=-12 * g, z=5 * g, frame=f)
        PO.setr(per, 'spine_02', x=-3 * g, frame=f + 2); PO.setr(per, 'Head', x=-6 * g, z=4 * g, frame=f + 2)
        for s in ('l', 'r'):
            PO.setr(per, 'clavicle_' + s, x=6 * g, frame=f + 1); PO.setr(per, 'clavicle_' + s, x=1, frame=f + 3)
    for b in ('spine_02', 'spine_03', 'Head'):
        PO.setr(per, b, x=0, z=0, frame=f1)
    for s in ('l', 'r'):
        PO.setr(per, 'clavicle_' + s, x=0, frame=f1)
    for f in range(f0 + 1, f1 + 1):                                       # hands: belly + chest, riding the body
        sc.frame_set(f); PO.upd()
        w = ss(f0 + 2, b0 + 2, f) * (1 - ss(b1, f1, f))
        mw = per.arm.matrix_world; M = mw.to_3x3(); fwd = M @ Vector((0, -1, 0))
        belly = mw @ PO.pb(per, 'spine_01').head + fwd * 0.16 + M @ Vector((-0.05, 0, 0.02))     # right hand, own side
        chest = mw @ PO.pb(per, 'spine_03').head + fwd * 0.17 + M @ Vector((0.06, 0, -0.03))      # left hand, own side
        for s, tgt in (('r', belly), ('l', chest)):
            sh = mw @ PO.pb(per, 'upperarm_' + s).head; sd = M @ Vector((1 if s == 'l' else -1, 0, 0))
            PO.hand_to(per, s, H0[s].lerp(tgt, w), pole_world=sh + sd * 0.4 - Vector((0, 0, 0.5)), frame=f)
            if w > 0.02:
                PO.palm_to(per, s, -fwd, frame=f, amount=w)
    for s in ('l', 'r'):
        PO.curl(per, s, 0.34, 0.25, frame=f0); PO.curl(per, s, 0.2, 0.1, frame=b0); PO.curl(per, s, 0.34, 0.25, frame=f1)
    expr(per, f0, 'smile'); expr(per, f0 + 4, 'laugh_closed'); expr(per, b1, 'laugh'); expr(per, f1, 'smile')


MOTIONS = dict(A=['idle', 'look_at', 'turn_to', 'walk', 'walk_hand_in_hand', 'talk'],
               B=['reach_grab', 'sit_chair', 'sit_floor', 'stand_up', 'lean_over', 'carry', 'hug', 'lie_asleep'],
               C=['kneel', 'wave', 'point', 'jump', 'turn_around', 'cry_shake', 'laugh_bounce'])


# ============================================================ BATCH D (Dec 4)
def _hold(obj, per, bone, f_on, f_off=None):
    """attach a prop to a hand bone from f_on (keyed Child Of influence) and let go at f_off"""
    PO.upd()
    con = obj.constraints.new('CHILD_OF'); con.target = per.arm; con.subtarget = bone
    bpy.context.scene.frame_set(f_on); PO.upd()
    pbm = per.arm.matrix_world @ PO.pb(per, bone).matrix
    con.inverse_matrix = pbm.inverted()
    con.influence = 0.0; con.keyframe_insert('influence', frame=f_on - 1)
    con.influence = 1.0; con.keyframe_insert('influence', frame=f_on)
    if f_off:
        con.influence = 1.0; con.keyframe_insert('influence', frame=f_off - 1)
        con.influence = 0.0; con.keyframe_insert('influence', frame=f_off)
    return con


def _local_bbox(obj):
    """bounding box of obj + all its mesh children, in obj's own space"""
    inv = obj.matrix_world.inverted(); pts = []
    for o in [obj] + list(obj.children_recursive):
        if o.type == 'MESH':
            M = inv @ o.matrix_world
            pts += [M @ Vector(c) for c in o.bound_box]
    if not pts:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


# how a prop sits in the hand_prop socket, in HAND terms: F = along the fingers, T = toward the thumb (the handle axis
# through a closed fist), P = out of the palm. map = where the prop's own X, Y, Z axes go ('-' = reversed).
# The two hands are mirror images, so on one side a symmetric prop axis ('free') is turned the other way to keep a
# proper rotation (never a mirrored prop). at = grip point along the prop's 'along' axis (0 = min end, 1 = max end).
# palm: slide the prop until it touches the palm (mugs / bottles / phones never sink into the hand or float off it).
HOLD_STYLES = {
    'upright': dict(map=('F', '-P', 'T'), free='Y', along='Z', at=0.45, grip='cup', palm=True),     # mug / glass / jar
    'bottle':  dict(map=('F', '-P', 'T'), free='Y', along='Z', at=0.35, grip='power', palm=True),   # bottle, can, torch
    'handle':  dict(map=('F', '-P', 'T'), free='Y', along='Z', at=0.12, grip='power', palm=True),   # broom, bat, stick
    'phone':   dict(map=('-T', '-P', 'F'), free='X', along='Z', at=0.42, grip='phone', palm=True),  # screen away from palm
    'bag':     dict(map=('T', '-P', '-F'), free='Y', along='Z', at=1.0, grip='hook', palm=False),   # by the top handle, hanging
    'flat':    dict(map=('F', 'T', 'P'), free='Y', along='Z', at=0.0, grip='flat', palm=True),      # plate / tray / book on palm
    'stir':    dict(map=('F', 'P', '-T'), free='Y', along='Z', at=0.15, grip='power', palm=False),  # Dec 8: spoon / brush out of the PINKY side (thumb up)
}


def _hold_matrix(per, side, obj, style, offset=(0, 0, 0), spin=0.0, lean=0.0):
    """prop matrix in socket space: grip point on the socket, prop turned per style, resting on the palm.
    socket bone axes: X = fingers on the left hand / -fingers on the right, Y = thumb side, Z = palm (people.py)."""
    st = HOLD_STYLES[style]
    lo, hi = _local_bbox(obj)
    gp = (lo + hi) * 0.5; ax = 'XYZ'.index(st['along'])
    gp[ax] = lo[ax] + (hi[ax] - lo[ax]) * st['at']
    H = {'F': Vector((1 if side == 'l' else -1, 0, 0)), 'T': Vector((0, 1, 0)), 'P': Vector((0, 0, 1))}
    cols = [(-H[m[1]] if m[0] == '-' else H[m]) for m in st['map']]
    R3 = Matrix((cols[0], cols[1], cols[2])).transposed()
    if R3.determinant() < 0:                                     # mirrored hand: flip the prop's symmetric axis
        i = 'XYZ'.index(st['free']); cols[i] = -cols[i]
        R3 = Matrix((cols[0], cols[1], cols[2])).transposed()
    R = Matrix.Rotation(math.radians(spin), 4, 'Y') @ R3.to_4x4()
    if lean:                                                     # Dec 8: tip the item from the thumb axis toward the fingers (pencil grip)
        R = Matrix.Rotation(math.radians(lean if side == 'r' else -lean), 4, 'Z') @ R
    L = R @ Matrix.Translation(-gp)
    if st['palm']:
        hs = per.arm.data.bones['hand_' + side].length / 0.075       # hand scale (people.py: palm length 0.075 * hs)
        palm_z = -0.036 * hs + 0.0175 * hs                            # palm surface in socket space
        corners = [L @ Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
        L = Matrix.Translation((0, 0, palm_z - min(c.z for c in corners))) @ L
    return Matrix.Translation(Vector(offset)) @ L


def hold_item(per, side, obj, style='upright', f_on=None, f_off=None, grip=None, offset=(0, 0, 0), spin=0.0, lean=0.0):
    """put a prop IN the hand: snapped to the hand_prop socket (no guessing offsets), fingers closed in the right grip.
    f_on None: held the whole clip (bone parent - the FBX export keeps this too). With f_on / f_off: keyed Child Of
    (grab at f_on, let go at f_off; before / after it stays where it was). spin: turn the prop around the handle (deg)."""
    PO.upd()
    bone = 'hand_prop_' + side
    L = _hold_matrix(per, side, obj, style, offset, spin, lean)
    gshape = grip or HOLD_STYLES[style]['grip']
    if f_on is None:
        from people import bone_child
        for c in list(obj.constraints):
            if c.type == 'CHILD_OF':
                obj.constraints.remove(c)
        sock = per.arm.matrix_world @ PO.pb(per, bone).matrix
        bone_child(obj, per.arm, bone, sock @ L)
        PO.grip(per, side, gshape)
        return obj
    con = obj.constraints.new('CHILD_OF'); con.target = per.arm; con.subtarget = bone
    con.set_inverse_pending = False
    con.inverse_matrix = L @ obj.matrix_world.inverted()        # at the grab: world = socket @ L
    con.influence = 0.0; con.keyframe_insert('influence', frame=f_on - 1)
    con.influence = 1.0; con.keyframe_insert('influence', frame=f_on)
    PO.grip(per, side, 'open', frame=f_on - 6); PO.grip(per, side, gshape, frame=f_on)
    if f_off:
        con.influence = 1.0; con.keyframe_insert('influence', frame=f_off - 1)
        con.influence = 0.0; con.keyframe_insert('influence', frame=f_off)
        PO.grip(per, side, gshape, frame=f_off - 1); PO.grip(per, side, 'open', frame=f_off + 4)
    return con



def pick_up(per, side, obj, f0, to_world, dur=14, carry=16, release=True):
    """reach the object, grab it, move it to to_world, (release). obj = Empty/root of a prop"""
    bpy.context.view_layer.update()                       # fresh prop matrix (it may have just been made)
    target = obj.matrix_world.translation.copy() + Vector((0, 0, 0.05))
    reach_grab(per, side, f0, target, dur=dur, hold=0)
    _hold(obj, per, 'hand_' + side, f0 + dur + 2, (f0 + dur + carry + 10) if release else None)
    bpy.context.scene.frame_set(f0 + dur + 8)              # aim from the pose AT that frame (body may be standing up)
    PO.hand_to(per, side, target + Vector((0, 0, 0.12)), frame=f0 + dur + 8)
    for f in (f0 + dur + carry, f0 + dur + carry + 6):
        bpy.context.scene.frame_set(f); PO.hand_to(per, side, Vector(to_world) + Vector((0, 0, 0.05)), frame=f)
    if release:
        PO.curl(per, side, 0.1, frame=f0 + dur + carry + 10)
        rest(per, f0 + dur + carry + 24, ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side])


def eat_drink(per, side, cup, f0, sips=1, put_down=True, rim=0.085, after=None, tilt=30.0):
    """pick up a cup the way people do (Dec 9 v3): hand comes in from the outside, palm on the cup's side, thumb up,
    fingers wrapped (kit 'upright' grip); lift, tip the RIM to the lips, lower, set it down exactly where it was, let go,
    arm back to the pose it had before (lap when seated). rim = lip height above the cup root, tilt = drinking tip (deg),
    after = expression once the sip ends (None = eyes open again)."""
    sc_ = bpy.context.scene
    bpy.context.view_layer.update()                       # cup matrix is stale right after it is made
    M_rest = cup.matrix_world.copy(); base = M_rest.translation.copy()
    arm_b = ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side] + \
            ['%s_%s_%s' % (d, i, side) for d in ('thumb', 'index', 'middle', 'ring', 'pinky') for i in ('01', '02')]
    arm_b = [b for b in arm_b if b in per.arm.pose.bones]

    def snap():
        return {b: (PO.pb(per, b).rotation_quaternion.copy() if PO.pb(per, b).rotation_mode == 'QUATERNION'
                    else PO.pb(per, b).rotation_euler.copy()) for b in arm_b}

    def put_back(pose, f):
        for b, v in pose.items():
            pb_ = PO.pb(per, b)
            if pb_.rotation_mode == 'QUATERNION':
                pb_.rotation_quaternion = v; pb_.keyframe_insert('rotation_quaternion', frame=f)
            else:
                pb_.rotation_euler = v; pb_.keyframe_insert('rotation_euler', frame=f)

    sc_.frame_set(f0); PO.upd()
    before = snap()
    fw, sd, up, S, _ = _fr(per, side)
    P_hold = -sd                                          # palm faces the midline: the hand wraps the cup from its outer side
    elbow = S + fw * 0.3 + sd * 0.22 - up * 0.5           # elbow low and in front
    PO.key(per, arm_b, f0)

    def sockM():
        bpy.context.view_layer.update()
        return per.arm.matrix_world @ PO.pb(per, 'hand_prop_' + side).matrix

    Lh = [_hold_matrix(per, side, cup, 'upright')]

    def place(f, local_pt, tgt, T, P):
        """socket steered (5 passes) until the held cup's local_pt lands on tgt, hand turned to thumb T / palm P"""
        sc_.frame_set(f); PO.upd()
        sp = Vector(tgt)
        for _ in range(5):
            _put(per, side, f, sock=sp, T=T, P=P, pole=elbow)
            sp = sp + (Vector(tgt) - sockM() @ Lh[0] @ Vector(local_pt))

    grip_pt = (0, 0, 0.04)
    f_grab = f0 + 16; f_sip0 = f0 + 36                # Dec 9: slower reach + lift (scan found pops at the old speed)
    place(f_grab, grip_pt, base + Vector(grip_pt), up, P_hold)
    pred = (sockM() @ Lh[0]).to_3x3().col[0]; want = M_rest.to_3x3().col[0]     # turn the cup in the grip so it does not spin
    ang = math.degrees(math.atan2(pred.x * want.y - pred.y * want.x, pred.x * want.x + pred.y * want.y))
    best = None
    for sgn in (1, -1):
        L2 = _hold_matrix(per, side, cup, 'upright', spin=sgn * ang)
        err = ((sockM() @ L2).to_3x3().col[0] - want).length
        if best is None or err < best[0]:
            best = (err, L2, sgn * ang)
    Lh[0] = best[1]; spin_ = best[2]
    place(f_grab, grip_pt, base + Vector(grip_pt), up, P_hold)
    grab_pose = snap()
    place(f0 + 9, grip_pt, base + Vector(grip_pt) + sd * 0.07 + up * 0.04, up, P_hold)    # comes in from the outside
    hold_item(per, side, cup, 'upright', f_on=f_grab, f_off=(f_sip0 + 22 * sips + 10 + 2) if put_down else None, spin=spin_)
    look_at(per, f0 - 4, base, dur=8)
    place(f_grab + 6, grip_pt, base + Vector(grip_pt) + up * 0.08, up, P_hold)          # lift off the table
    lift_pose = snap()

    f = f_sip0
    for k in range(sips):
        sc_.frame_set(f); PO.upd()
        hw = per.arm.matrix_world @ PO.pb(per, 'Head').head
        lips = hw + fw * per.head_r * 1.0 - up * per.head_r * 0.24 + fw * 0.012
        t = math.radians(tilt); T_sip = (up * math.cos(t) - fw * math.sin(t)).normalized()   # cup top tips toward the face
        place(f, (0, 0, rim), lips, T_sip, P_hold)
        place(f + 12, (0, 0, rim), lips - up * 0.01, T_sip, P_hold)                 # hold it there while she sips
        PO.setr(per, 'Head', x=-10, frame=f + 8); expr(per, f, eyes='blink')
        PO.setr(per, 'Head', x=0, frame=f + 18)
        expr(per, f + 18, after) if after else expr(per, f + 18, eyes='open')
        f += 22
    put_back(lift_pose, f + 2)
    f_end = f + 10
    put_back(grab_pose, f_end)                             # identical to the grab = cup lands exactly where it was
    if put_down:
        put_back(before, f_end + 22)


def hold_controller(per, f0, f1, ctrl, lap=True):
    """both hands on a game controller in front of the lap/chest, thumbs pressing, small body leans with the game"""
    bpy.context.scene.frame_set(f0); PO.upd()
    A3 = per.arm.matrix_world.to_3x3()
    base = per.arm.matrix_world @ PO.pb(per, 'spine_01').head
    fwd, side = A3 @ Vector((0, -1, 0)), A3 @ Vector((1, 0, 0))
    centre = base + fwd * 0.26 + Vector((0, 0, 0.12 if lap else 0.3))
    ctrl.matrix_world = Matrix.Translation(centre)
    for f in range(f0, f1 + 1, 6):
        lean = 3 * math.sin(f * 0.21)
        PO.hand_to(per, 'l', centre + side * 0.07 + fwd * 0.01, frame=f); PO.hand_to(per, 'r', centre - side * 0.07 + fwd * 0.01, frame=f)
        PO.curl(per, 'l', 0.55, thumb=0.2 + 0.25 * (f // 6 % 2), frame=f); PO.curl(per, 'r', 0.55, thumb=0.45 - 0.25 * (f // 6 % 2), frame=f)
        PO.setr(per, 'spine_02', x=8, z=lean, frame=f); PO.setr(per, 'Head', x=12, frame=f)
    _hold(ctrl, per, 'hand_r', f0)
    blinks(per, f0, f1, 5)


def take_photo(per, f0, phone, dur=16, hold=30, shots=3):
    """raise a phone to chest/face height with both hands, screen to the face, tap a few times"""
    bpy.context.scene.frame_set(f0); PO.upd()
    A3 = per.arm.matrix_world.to_3x3()
    hw = per.arm.matrix_world @ PO.pb(per, 'Head').head
    fwd, side = A3 @ Vector((0, -1, 0)), A3 @ Vector((1, 0, 0))
    p = hw + fwd * 0.32 - Vector((0, 0, 0.08))
    PO.key(per, ARM_BONES, f0)
    hr = per.arm.matrix_world @ PO.pb(per, 'hand_r').head          # phone starts IN the hand (never floating)
    phone.matrix_world = Matrix.Translation(hr + fwd * 0.04 - Vector((0, 0, 0.05))) @ (A3 @ Matrix.Rotation(math.pi, 3, 'Z')).to_4x4()
    _hold(phone, per, 'hand_r', max(1, f0 - 6))
    PO.hand_to(per, 'r', p - side * 0.05, frame=f0 + dur); PO.hand_to(per, 'l', p + side * 0.05, frame=f0 + dur)
    for k in range(shots):
        fk = f0 + dur + 8 + k * 9
        PO.setr(per, 'thumb_02_r', x=50, frame=fk); PO.setr(per, 'thumb_02_r', x=15, frame=fk + 4)
    PO.key(per, ARM_BONES, f0 + dur + hold)
    expr(per, f0, 'smile')


def pat_head(adult, kid, f0, side='r', pats=3):
    """adult's hand comes down onto the kid's head and pats it"""
    bpy.context.scene.frame_set(f0); PO.upd()
    hc = kid.arm.matrix_world @ PO.pb(kid, 'Head').head + Vector((0, 0, kid.head_r))
    top = _skin_pt(kid, hc, Vector((0, 0, 1)), gap=0.035)                  # Dec 11: ON the hair, not a guessed height
    sa = adult.arm.matrix_world @ PO.pb(adult, 'upperarm_' + side).head
    aside = adult.arm.matrix_world.to_3x3() @ Vector((1 if side == 'l' else -1, 0, 0))
    pole = None
    PO.key(adult, ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side], f0)
    PO.hand_to(adult, side, top + Vector((0, 0, 0.06)), pole_world=pole, frame=f0 + 12); PO.setr(adult, 'hand_' + side, x=35, frame=f0 + 12)
    f = f0 + 14
    for k in range(pats):
        PO.hand_to(adult, side, top, pole_world=pole, frame=f + 3); PO.hand_to(adult, side, top + Vector((0, 0, 0.05)), pole_world=pole, frame=f + 7)
        PO.setr(kid, 'neck_01', x=4, frame=f + 3); PO.setr(kid, 'neck_01', x=0, frame=f + 7); f += 8
    rest(adult, f + 12, ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side])
    look_at(adult, f0 - 4, top, dur=8); expr(kid, f0 + 14, 'joy'); expr(adult, f0 + 10, 'soft')


def _clear_loc_keys(per, fa, fb):
    """drop the root location keys between frames fa..fb (so a re-posed move doesn't keep stale ground_lock keys)"""
    for fc in [c for c in PO._fcs(per.arm) if c.data_path == 'location']:
        for kp in [k for k in fc.keyframe_points if fa <= k.co.x <= fb][::-1]:
            fc.keyframe_points.remove(kp)


def _sck():
    """the bug scanner module (kit/library/checks/scene_check.py), so a move can measure itself the way the scan does"""
    import os, sys
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'checks')
    if d not in sys.path:
        sys.path.append(d)
    import scene_check as SCK
    return SCK


def _part_depth(a, b, f, parts=None, other=None, b_parts=None):
    """how deep (m) a's skin is inside b's body at frame f, as the bug scan measures it. parts = bone name prefixes of a
    to test (e.g. ('lowerarm', 'hand')); None = all. other = list of b's objects (default b's whole body).
    Returns (depth, worst bone name)."""
    SCK = _sck()
    sc = bpy.context.scene
    if f is not None:
        sc.frame_set(f)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    va = SCK._mesh(SCK.person_objs(a), dg)[0]; tb = SCK._mesh(other or SCK.person_objs(b), dg)[1]
    if tb is None:
        return 0.0, None
    bc = SCK._bone_cache(a); bcb = SCK._bone_cache(b) if b_parts else None; worst = (0.0, None)
    for v in va[::2]:
        bn = SCK._part(a, v, bc)
        if parts and not bn.startswith(tuple(parts)):
            continue
        r = SCK._inside(tb, v, 0.0)
        if r and r[1] > worst[0] and (not b_parts or SCK._part(b, v, bcb).startswith(tuple(b_parts))):
            worst = (r[1], bn)
    return worst


def _push_clear(mover, other, frames, dirv, tol=0.03, b_parts=None, parts=None, step=0.02, maxd=0.3, smooth=5, both=False):
    """Dec 11 bug guard: per frame, how far must `mover` (its root location keys) slide along dirv so its skin is
    out of `other` (< tol, the scan's own test)? The offsets are widened + smoothed over +-smooth frames (no pop) and
    added to the root location keys (which must exist on those frames). Returns the max offset used."""
    sc = bpy.context.scene; a = mover.arm; dirv = Vector(dirv).normalized(); frames = list(frames); need = {}
    for f in frames:
        sc.frame_set(f); base = a.location.copy(); d = 0.0
        while d < maxd and max(_part_depth(mover, other, None, parts=parts, b_parts=b_parts)[0],
                               _part_depth(other, mover, None, b_parts=parts)[0] if both else 0.0) > tol:   # both: small limb inside a big one
            d += step; a.location = base + dirv * d
        need[f] = d; a.location = base
    if not any(need.values()):
        return 0.0
    wide = {f: max(need.get(g, 0.0) for g in range(f - smooth, f + smooth + 1)) for f in frames}
    off = {f: sum(wide.get(g, 0.0) for g in range(f - smooth, f + smooth + 1)) / (2 * smooth + 1) for f in frames}
    for fc in [c for c in PO._fcs(a) if c.data_path == 'location' and c.array_index < 3]:
        for kp in fc.keyframe_points:
            o = off.get(int(round(kp.co.x)))
            if o:
                dv = dirv[fc.array_index] * o; kp.co.y += dv; kp.handle_left.y += dv; kp.handle_right.y += dv
        fc.update()
    sc.frame_set(frames[0])
    return max(off.values())


def _room_depth(per, f, parts):
    """Dec 12: deepest skin point of per's `parts` inside room furniture at frame f (the scan's own test, static room
    meshes only, people / held props skipped). -> (depth, room object name)"""
    SCK = _sck()
    sc = bpy.context.scene
    if f is not None:
        sc.frame_set(f)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    people = set()
    for o in bpy.data.objects:
        if o.type == 'ARMATURE':
            people |= {x.name for x in o.children_recursive}
    obs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.name not in people and o.visible_get()
           and not o.name.startswith(SCK.SOFT)]
    _, tree, owner = SCK._mesh(obs, dg)
    vs, _, _ = SCK._mesh(SCK.person_objs(per), dg)
    bc = SCK._bone_cache(per); best = (0.0, '')
    for v in vs[::2]:
        bn = SCK._part(per, v, bc)
        if bn.startswith(parts):
            r = SCK._inside(tree, v, 0.0)
            if r and r[1] > best[0]:
                best = (r[1], owner[r[0]])
    return best


def _head_gap(a, b, f):
    """mesh gap (m) between two people's heads at frame f, hair and ears included, measured the way the bug scan does
    (scene_check.head_gap). 9.0 = far apart."""
    SCK = _sck()
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    data = {p.name: SCK._mesh(SCK.person_objs(p), dg) for p in (a, b)}
    bc = {p.name: SCK._bone_cache(p) for p in (a, b)}
    old = SCK.HEAD_GAP; SCK.HEAD_GAP = 9.0
    try:
        g = [x[0] for x in (SCK.head_gap(a, b, data, bc, sc), SCK.head_gap(b, a, data, bc, sc)) if x]
    finally:
        SCK.HEAD_GAP = old
    return min(g) if g else 9.0


def _head_dist(a, b, f):
    """distance between two people's head centres (middle of the Head bone) at frame f"""
    bpy.context.scene.frame_set(f); PO.upd()
    ca = a.arm.matrix_world @ ((PO.pb(a, 'Head').head + PO.pb(a, 'Head').tail) * 0.5)
    cb = b.arm.matrix_world @ ((PO.pb(b, 'Head').head + PO.pb(b, 'Head').tail) * 0.5)
    return (ca - cb).length


def kiss_forehead(adult, kid, f0, dur=16, hold=20):
    """adult leans down and kisses the kid's forehead (both close their eyes)"""
    bpy.context.scene.frame_set(f0); PO.upd()
    kh = kid.arm.matrix_world @ PO.pb(kid, 'Head').head + Vector((0, 0, kid.head_r * 1.6))
    ah = adult.arm.matrix_world @ PO.pb(adult, 'Head').head
    drop = max(0.0, ah.z - kh.z)
    # Dec 4: bend the knees for most of the height (no stiff plank lean), hips + spine do the rest
    L1, L2 = _leg_bits(adult); base = adult.arm.location.copy()
    knee = min(drop * 0.3, (L1 + L2) * 0.2)
    th = math.degrees(math.acos(1 - knee / (L1 + L2)))
    amt = min(1.3, 0.5 + (drop - knee) * 2.5)
    # Dec 11 bug guard: the lean was a guess and pushed the kid's head 9 cm into the adult's face.
    # Now: pose, ground-lock, look, THEN measure the head-to-head mesh gap (hair counts) over the whole hold (ground_lock xy slides
    # the root forward when the hips tilt, so measuring before it said 19.6 cm while the heads overlapped 9 cm);
    # ease the lean off until the heads are ~2 cm apart (lips at the forehead, keeps the 1.5 cm head gap).
    f_end = f0 + dur * 2 + hold
    for _ in range(14):
        _clear_loc_keys(adult, f0 + 1, f_end - 1)
        lean_over(adult, f0, amount=amt, dur=dur, hold=hold)
        rest(adult, f0, LEG_BONES); _root_key(adult, f0, loc=base)
        for f in (f0 + dur, f0 + dur + hold):
            _crouch(adult, f, base, th, th * 1.6)
        rest(adult, f_end, LEG_BONES); _root_key(adult, f_end, loc=base)
        for s in ('l', 'r'):
            PO.setr(adult, "thigh_" + s, x=th + 18 * amt, frame=f0 + dur)
            PO.key(adult, ['thigh_' + s], f0 + dur + hold)
        ground_lock(adult, f0, f_end, both=True, xy=True)
        look_at(adult, f0, kh, dur=dur)
        hd = min(_head_gap(adult, kid, f) for f in range(f0 + dur // 2, f0 + dur + hold + 1, 3))
        hc = min(_head_dist(adult, kid, f) for f in range(f0 + dur // 2, f0 + dur + hold + 1, 3))
        if (hd >= 0.016 and hc >= adult.head_r + kid.head_r) or amt <= 0.1:   # unsigned gap: centres rule out a deep overlap
            break
        amt -= 0.06 if hd > -0.03 else 0.14
    expr(adult, f0 + dur - 2, 'eyes_closed'); expr(kid, f0 + dur, 'eyes_closed')
    expr(adult, f0 + dur + hold, 'soft'); expr(kid, f0 + dur + hold, 'joy')


def tuck_blanket(per, f0, blanket, bed_top_world, dur=40, pull=(0, 1, 0)):
    """lean over the bed, both hands pull the blanket up towards the pillow and smooth it"""
    rest(per, f0, ARM_BONES)                                    # arms start relaxed, not stuck out
    lean_over(per, f0, amount=1.3, dur=12, hold=dur - 10, back=True, hands=False)
    bpy.context.scene.frame_set(f0 + 12); PO.upd()
    A3 = per.arm.matrix_world.to_3x3()
    fwd, side = A3 @ Vector((0, -1, 0)), A3 @ Vector((1, 0, 0))
    b = Vector(bed_top_world)
    for k, f in enumerate(range(f0 + 12, f0 + dur, 8)):
        u = k / max(1, (dur - 12) // 8)
        p = b + Vector(pull) * (0.3 * u) + Vector((0, 0, 0.05))          # work along the near edge towards the pillow
        PO.hand_to(per, 'l', p + side * 0.12, frame=f); PO.hand_to(per, 'r', p - side * 0.12, frame=f)
        PO.curl(per, 'l', 0.5 if k % 2 == 0 else 0.15, frame=f); PO.curl(per, 'r', 0.5 if k % 2 == 0 else 0.15, frame=f)
    if blanket is not None:
        blanket.location = blanket.location.copy(); blanket.keyframe_insert('location', frame=f0 + 12)
        blanket.location = blanket.location + Vector((0, 0.18, 0)); blanket.keyframe_insert('location', frame=f0 + dur)
    expr(per, f0 + 12, 'soft')


MOTIONS['D'] = ['tuck_blanket', 'pat_head', 'kiss_forehead', 'take_photo', 'pick_up', 'hold_controller', 'eat_drink']


# ============================================================ BATCH E (Dec 4: more movements)
def crouch(per, f0, dur=14, hold=24, up=True):
    """squat down on both feet (look at something on the floor), then stand up"""
    a = per.arm; B = a.data.bones; p0 = a.location.copy()
    Lt = (B['calf_l'].head_local - B['thigh_l'].head_local).length
    rest(per, f0, LEG_BONES + SPINE); _root_key(per, f0, loc=p0)
    f = f0 + dur
    _root_key(per, f, loc=p0 - Vector((0, 0, Lt * 0.75)))
    for s in ('l', 'r'):
        PO.setr(per, 'thigh_' + s, x=95, z=(8 if s == 'l' else -8), frame=f); PO.setr(per, 'calf_' + s, x=125, frame=f); PO.setr(per, 'foot_' + s, x=-28, frame=f)
        PO.setr(per, 'upperarm_' + s, x=35, frame=f); PO.setr(per, 'lowerarm_' + s, x=60, frame=f)
    PO.setr(per, 'spine_01', x=24, frame=f); PO.setr(per, 'neck_01', x=10, frame=f)
    if up:
        PO.key(per, LEG_BONES + SPINE + ARM_BONES, f + hold); _root_key(per, f + hold, loc=p0 - Vector((0, 0, Lt * 0.75)))
        _root_key(per, f + hold + dur, loc=p0); rest(per, f + hold + dur, LEG_BONES + SPINE + ARM_BONES)
    ground_lock(per, f0, f0 + dur + (hold + dur if up else 0), both=True, xy=True)


def crawl(per, f0, f1, path, speed=0.25):
    """hands-and-knees crawl (baby / toddler) along a path (Dec 4 rebuild: body pitched FORWARD, knees + hands on the
    floor, thighs and arms vertical, opposite hand/knee move together, head up looking ahead)"""
    from mathutils import Matrix
    a = per.arm; B = a.data.bones
    hip = B['thigh_l'].head_local.z
    Lt = (B['calf_l'].head_local - B['thigh_l'].head_local).length
    S = B['upperarm_l'].head_local.z - hip
    La = (B['lowerarm_l'].head_local - B['upperarm_l'].head_local).length + (B['hand_l'].head_local - B['lowerarm_l'].head_local).length
    hipH = Lt + 0.03
    al = math.degrees(math.acos(max(-0.2, min(0.6, (La + 0.03 - hipH) / S))))      # torso pitch from vertical
    pts = [Vector((p[0], p[1], 0)) for p in path]
    total = sum((b - c).length for c, b in zip(pts, pts[1:]))
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / FPS; s = min(speed * t, total); moving = s < total - 1e-3
        p, d = _path_at(pts, s); yaw = math.degrees(math.atan2(d.x, -d.y))
        ph = 2 * math.pi * t / 1.1; amp = 1.0 if moving else 0.0
        bob = 0.012 * math.sin(2 * ph) * amp
        R = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(al), 3, 'X')
        H = Vector((p.x, p.y, hipH + bob))
        _root_key(per, f, loc=H - R @ Vector((0, 0, hip)), rot=(math.radians(al), 0, math.radians(yaw)))
        for sd, off in (('l', 0), ('r', math.pi)):
            q = ph + off
            sw = 14 * math.sin(q) * amp; lift = max(0.0, math.cos(q)) * amp
            PO.setr(per, 'thigh_' + sd, x=al + sw, z=(4 if sd == 'l' else -4), frame=f)
            PO.setr(per, 'calf_' + sd, x=92 - 10 * lift, frame=f); PO.setr(per, 'foot_' + sd, x=-40, frame=f)
            PO.setr(per, 'upperarm_' + sd, x=al - sw, z=(-6 if sd == 'l' else 6), frame=f)
            PO.setr(per, 'lowerarm_' + sd, x=4 + 18 * max(0.0, -math.cos(q)) * amp, frame=f)
            PO.setr(per, 'hand_' + sd, x=-(al - 6), frame=f)
        hk = min(1.0, 34.0 / max(1e-6, 0.8 * abs(al)))      # Dec 11: head-up stays inside the neck's 35 deg back-nod limit
        PO.setr(per, 'spine_01', x=0, frame=f); PO.setr(per, 'neck_01', x=-al * 0.45 * hk, frame=f); PO.setr(per, 'Head', x=-al * 0.35 * hk, frame=f)
    blinks(per, f0, f1, 7)

def run(per, f0, f1, path, speed=None):
    """a run: bigger stride, arms bent and pumping, body leaning forward, both feet off the ground"""
    sp = walk(per, f0, f1, path, speed=speed, amp=34.0, arms=1.6, step=2)
    for f in range(f0, f1 + 1, 2):
        e = ss(0, 1, (f - f0) / 14.0)                    # Dec 12: lean + pumping elbows ease in (snapped on at the first frame:
        PO.setr(per, 'spine_01', x=10 * e, frame=f)       #  walk -> run popped the arms, head and pelvis)
        for s in ('l', 'r'):
            PO.setr(per, 'lowerarm_' + s, x=20 + 60 * e, frame=f)
    return sp


def sit_cross_legged(per, f0, spot_world, yaw=0, dur=24):
    """sit on the floor with crossed legs (playing / listening)"""
    sit_floor(per, f0, spot_world, yaw=yaw, dur=dur, style='legs')
    f = f0 + dur
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(per, 'thigh_' + s, x=75, y=sx * 10, z=sx * 48, frame=f); PO.setr(per, 'calf_' + s, x=125, frame=f); PO.setr(per, 'foot_' + s, x=-10, z=-sx * 30, frame=f)
        PO.setr(per, 'upperarm_' + s, x=30, frame=f); PO.setr(per, 'lowerarm_' + s, x=45, frame=f)


def rock_baby(adult, baby, f0, f1, cradle=True):
    """hold a baby in the arms and rock gently side to side, looking down at it"""
    carry(adult, baby, f0, f1, cradle=cradle)
    for f in range(f0, f1 + 1, 4):
        a = math.sin(2 * math.pi * (f - f0) / (FPS * 2.4))
        PO.setr(adult, 'spine_01', z=5 * a, frame=f); PO.setr(adult, 'pelvis', y=3 * a, frame=f)
        PO.setr(adult, 'Head', x=18, z=-6 + 4 * a, frame=f)
    blinks(adult, f0, f1, 8, every=(60, 110)); expr(adult, f0, 'soft')


def give_object(giver, taker, obj, f0, gside='r', tside='l'):
    """giver holds the object out, taker reaches, takes it (it switches hands) - e.g. brother hands sister a controller"""
    bpy.context.scene.frame_set(f0); PO.upd()
    a = giver.arm.matrix_world @ PO.pb(giver, 'spine_03').head; b = taker.arm.matrix_world @ PO.pb(taker, 'spine_03').head
    mid = a.lerp(b, 0.5); mid.z = min(a.z, b.z) - 0.05
    obj.matrix_world = Matrix.Translation(giver.arm.matrix_world @ PO.pb(giver, 'hand_' + gside).head)
    _hold(obj, giver, 'hand_' + gside, f0, f0 + 30)
    PO.key(giver, ['upperarm_' + gside, 'lowerarm_' + gside], f0); PO.key(taker, ['upperarm_' + tside, 'lowerarm_' + tside], f0 + 10)
    PO.hand_to(giver, gside, mid + (a - b).normalized() * 0.03, frame=f0 + 16); PO.curl(giver, gside, 0.6, frame=f0 + 16)
    PO.hand_to(taker, tside, mid - (a - b).normalized() * 0.03, frame=f0 + 28); PO.curl(taker, tside, 0.1, frame=f0 + 22); PO.curl(taker, tside, 0.7, frame=f0 + 30)
    _hold(obj, taker, 'hand_' + tside, f0 + 30)
    rest(giver, f0 + 44, ['upperarm_' + gside, 'lowerarm_' + gside, 'hand_' + gside])
    look_at(giver, f0, b, dur=8); look_at(taker, f0 + 4, mid, dur=8); expr(taker, f0 + 30, 'grin')


def high_five(a, b, f0, aside='r', bside='l'):
    """high five, both hands steered every frame: look at each other, hands come up in front and COCK BACK
    (elbow bent, palm facing the other), quick accelerating swing into the hit, palms meet (no overlap), bounce
    off, little lean in on the hit, then both arms drop down in front. ~32 frames."""
    sc = bpy.context.scene
    up1, hit, reb, hold = f0 + 9, f0 + 14, f0 + 19, f0 + 22             # Dec 11: a touch slower (1-frame snaps)
    end = hold + 11
    sc.frame_set(f0); PO.upd()
    pa = a.arm.matrix_world @ PO.pb(a, 'Head').head; pb_ = b.arm.matrix_world @ PO.pb(b, 'Head').head
    meet = pa.lerp(pb_, 0.5); meet.z = min(pa.z, pb_.z) + 0.18
    ppl = ((a, aside, (pb_ - pa)), (b, bside, (pa - pb_)))
    H0, W, I, R, Mid = {}, {}, {}, {}, {}
    for p, s, to in ppl:
        to = Vector((to.x, to.y, 0)).normalized()
        H0[p.name] = p.arm.matrix_world @ PO.pb(p, 'hand_' + s).head
        I[p.name] = meet - to * 0.018                                       # palms touch, not through each other
        W[p.name] = meet - to * 0.16 + Vector((0, 0, 0.07))                  # wind-up: cocked back and up
        R[p.name] = meet - to * 0.08 + Vector((0, 0, 0.04))                  # rebound
        S = p.arm.matrix_world @ PO.pb(p, 'upperarm_' + s).head
        Mid[p.name] = S + to * 0.22 - Vector((0, 0, 0.18))
        PO.key(p, ARM_BONES + ['spine_01', 'spine_02'], f0)
        look_at(p, f0, (pb_ if p is a else pa) + Vector((0, 0, 0.05)), dur=6, hold=end - f0 - 6)
    for f in range(f0 + 1, end + 1):
        sc.frame_set(f); PO.upd()
        for p, s, to in ppl:
            to = Vector((to.x, to.y, 0)).normalized(); n = p.name
            if f <= up1:
                t = ss(f0, up1, f); P = _bez(H0[n], Mid[n], W[n], t)
            elif f <= hit:
                t = ((f - up1) / (hit - up1)) ** 2; P = W[n].lerp(I[n], t)          # accelerate into the hit
            elif f <= reb:
                t = ss(hit, reb, f); P = I[n].lerp(R[n], t)                           # bounce off
            elif f <= hold:
                P = R[n]
            else:
                t = ss(hold, end, f); P = _bez(R[n], Mid[n], H0[n], t)
            sh = p.arm.matrix_world @ PO.pb(p, 'upperarm_' + s).head
            sd = p.arm.matrix_world.to_3x3() @ Vector((1 if s == 'l' else -1, 0, 0))
            PO.hand_to(p, s, P, pole_world=sh + sd * 0.5 - Vector((0, 0, 0.55)), frame=f)
            w = ss(f0 + 2, up1, f) * (1 - ss(hold, hold + 6, f))
            if w > 0.02:
                PO.palm_to(p, s, to, frame=f, amount=w)
                PO.hand_aim(p, s, Vector((0, 0, 1)) + to * 0.25, w=w, frame=f)
    for p, s, to in ppl:
        PO.curl(p, s, 0.34, 0.25, frame=f0); PO.curl(p, s, 0.02, 0.0, frame=up1); PO.curl(p, s, 0.05, 0.0, frame=hold)
        PO.curl(p, s, 0.34, 0.25, frame=end)
        PO.setr(p, 'spine_01', x=5, frame=hit); PO.setr(p, 'spine_01', x=0, frame=reb + 5)    # lean in on the hit
        expr(p, f0, 'grin'); expr(p, hit, 'laugh_closed'); expr(p, end, 'smile')


def _frame(per, side):
    M = per.arm.matrix_world.to_3x3(); sx = 1 if side == 'l' else -1
    return M @ Vector((0, -1, 0)), M @ Vector((sx, 0, 0)), Vector((0, 0, 1))


def shrug(per, f0, dur=8, hold=14):
    """'I dunno': shoulders pop up, elbows stay tucked at the sides, forearms swing out with the palms turned UP,
    head tilts, brows up. Hands steered every frame; shoulders drop with a little overshoot."""
    sc = bpy.context.scene; up_ = f0 + dur; h1 = up_ + hold; e1 = h1 + 10
    sc.frame_set(f0); PO.upd()
    H0 = {s: per.arm.matrix_world @ PO.pb(per, 'hand_' + s).head for s in ('l', 'r')}
    PO.key(per, ['clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r', 'Head', 'neck_01'], f0)
    for f in range(f0 + 1, e1 + 1):
        sc.frame_set(f); PO.upd()
        a = ss(f0, up_, f) * (1 - ss(h1, e1 - 2, f))                       # 0..1 shrug amount
        lift = a + 0.12 * math.sin(math.pi * ss(e1 - 4, e1, f)) * (f > h1)  # small settle bump at the end
        for s in ('l', 'r'):
            fwd, sd, upv = _frame(per, s)
            PO.setr(per, 'clavicle_' + s, x=15 * lift, frame=f); PO.upd()
            S = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + s).head; L = _arm_len(per, s)
            Pshrug = S + sd * 0.33 * L + fwd * 0.3 * L - upv * 0.42 * L      # elbows tucked, bent ~90, forearms out
            P = H0[s].lerp(Pshrug, a)
            PO.hand_to(per, s, P, pole_world=S - upv * 0.6 + sd * 0.15 - fwd * 0.25, frame=f, shoulder=False)
            if a > 0.02:
                PO.palm_to(per, s, upv * 0.85 + sd * 0.3, frame=f, amount=a)
                PO.hand_aim(per, s, sd * 0.6 + fwd * 0.7, w=a * 0.8, frame=f)
    for s in ('l', 'r'):
        PO.curl(per, s, 0.34, 0.25, frame=f0); PO.curl(per, s, 0.08, 0.0, frame=up_); PO.curl(per, s, 0.1, 0.0, frame=h1)
        PO.curl(per, s, 0.34, 0.25, frame=e1)
    PO.setr(per, 'Head', z=9, x=-3, frame=up_ + 2); PO.setr(per, 'Head', z=9, x=-3, frame=h1); PO.setr(per, 'Head', z=0, x=0, frame=e1 + 2)
    PO.setr(per, 'neck_01', z=4, frame=up_ + 2); PO.setr(per, 'neck_01', z=4, frame=h1); PO.setr(per, 'neck_01', z=0, frame=e1 + 2)
    expr(per, f0 + 2, eyes='worried', mouth='flat'); expr(per, e1, 'soft')


def nod(per, f0, times=2, deg=12):
    """yes-nod: head dips then comes back up past level a touch; neck helps; each nod a bit smaller (eased, no snaps)"""
    PO.key(per, ['Head', 'neck_01'], f0)
    f = f0
    for k in range(times):
        g = deg * (1 - 0.25 * k)
        PO.setr(per, 'Head', x=g, frame=f + 4); PO.setr(per, 'neck_01', x=g * 0.35, frame=f + 4)
        PO.setr(per, 'Head', x=-g * 0.18, frame=f + 9); PO.setr(per, 'neck_01', x=-g * 0.05, frame=f + 9)
        f += 9
    PO.setr(per, 'Head', x=0, frame=f + 5); PO.setr(per, 'neck_01', x=0, frame=f + 5)


def shake_head(per, f0, times=3, deg=16):
    """no-shake: head turns side to side (~8 frames a cycle), amplitude dies down, neck follows, slight tilt"""
    PO.key(per, ['Head', 'neck_01'], f0)
    for k in range(times * 2):
        g = deg * (1 - 0.18 * k) * (1 if k % 2 == 0 else -1)
        f = f0 + 4 + k * 4
        PO.setr(per, 'Head', y=g, z=g * 0.12, frame=f); PO.setr(per, 'neck_01', y=g * 0.35, frame=f)
    f = f0 + 4 + times * 2 * 4
    PO.setr(per, 'Head', y=0, z=0, frame=f + 2); PO.setr(per, 'neck_01', y=0, frame=f + 2)


def clap(per, f0, claps=4):
    """happy claps, hands steered every frame: hands come up in front of the chest, palms facing each other,
    fingers up-forward. Each clap: quick close (2 frames) and a softer open (4 frames); a small body/head bounce on
    every hit; hands hold together a beat at the end, then drop."""
    sc = bpy.context.scene; cyc = 6; r1 = f0 + 7; c1 = r1 + claps * cyc; e1 = c1 + 10
    sc.frame_set(f0); PO.upd()
    H0 = {s: per.arm.matrix_world @ PO.pb(per, 'hand_' + s).head for s in ('l', 'r')}
    PO.key(per, ARM_BONES + ['spine_02', 'Head'], f0)
    for f in range(f0 + 1, e1 + 1):
        sc.frame_set(f); PO.upd()
        M = per.arm.matrix_world.to_3x3(); fwd = M @ Vector((0, -1, 0)); upv = Vector((0, 0, 1))
        ch = per.arm.matrix_world @ PO.pb(per, 'spine_03').head
        L = _arm_len(per, 'l')
        C = ch + fwd * 0.55 * L + upv * 0.05 * L
        if f <= r1:
            gap = 0.16 * L; w = ss(f0, r1, f)
        elif f <= c1:
            u = ((f - r1) % cyc)                                          # 0 = contact
            gap = 0.03 * L if u == 0 else 0.03 * L + 0.2 * L * ss(0, 1, min(1.0, u / 2.5)) * (1 - ss(3.2, cyc, u) * 0.9)
            w = 1.0
        else:
            gap = 0.03 * L; w = 1 - ss(c1 + 3, e1, f)
        for s in ('l', 'r'):
            fw_, sd, _ = _frame(per, s)
            P = H0[s].lerp(C + sd * gap, w)
            sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + s).head
            PO.hand_to(per, s, P, pole_world=sh + sd * 0.18 - upv * 0.6 + fwd * 0.1, frame=f)    # elbows down, not flared
            if w > 0.02:
                PO.palm_to(per, s, -sd, frame=f, amount=w)
                PO.hand_aim(per, s, fwd * 0.7 + upv * 0.6, w=w, frame=f)
        if r1 < f <= c1:
            hit = (f - r1) % cyc == 0
            PO.setr(per, 'Head', x=4 if hit else 0, frame=f) if (f - r1) % cyc in (0, 3) else None
    for s in ('l', 'r'):
        PO.curl(per, s, 0.34, 0.25, frame=f0); PO.curl(per, s, 0.04, 0.1, frame=r1); PO.curl(per, s, 0.04, 0.1, frame=c1)
        PO.curl(per, s, 0.34, 0.25, frame=e1)
    expr(per, f0, 'grin'); expr(per, r1, 'laugh_closed'); expr(per, e1, 'grin')


def stretch_yawn(per, f0, dur=40):
    """big morning stretch: arms come up IN FRONT with bent elbows (no T-pose), push overhead, shoulders lift,
    back arches, hold with a yawn, then the arms float down wide and settle"""
    PO.key(per, ARM_BONES + SPINE, f0)
    m = f0 + dur // 2
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(per, 'clavicle_' + s, x=5, frame=f0 + 12)
        PO.setr(per, 'upperarm_' + s, x=95, z=-sx * 8, frame=f0 + 12); PO.setr(per, 'lowerarm_' + s, x=75, frame=f0 + 12)
        PO.curl(per, s, 0.55, frame=f0 + 12)
        PO.setr(per, 'clavicle_' + s, x=6, frame=m + 24)
        PO.setr(per, 'upperarm_' + s, x=35, z=sx * 48, frame=m + 24); PO.setr(per, 'lowerarm_' + s, x=34, frame=m + 24)
        PO.setr(per, 'hand_' + s, x=10, frame=m + 24); PO.curl(per, s, 0.2, frame=m + 24)
    PO.setr(per, 'spine_02', x=-4, frame=f0 + 12); PO.setr(per, 'spine_02', x=-11, frame=m); PO.setr(per, 'spine_03', x=-5, frame=m)
    PO.setr(per, 'Head', x=-18, frame=m); PO.setr(per, 'spine_02', x=-12, frame=m + 7)
    PO.setr(per, 'spine_02', x=0, frame=m + 24); PO.setr(per, 'spine_03', x=0, frame=m + 24); PO.setr(per, 'Head', x=0, frame=m + 24)
    for fk, hi, wide in ((m, 0.5, 0.16), (m + 7, 0.56, 0.2)):          # overhead by aiming the hands (euler mixes go sideways)
        bpy.context.scene.frame_set(fk); PO.upd()
        A3 = per.arm.matrix_world.to_3x3()
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(per, 'clavicle_' + s, x=16, frame=fk); PO.upd()
            sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + s).head
            tgt = sh + A3 @ Vector((sx * wide, 0.06, hi))
            PO.hand_to(per, s, tgt, pole_world=sh + A3 @ Vector((sx * 0.6, 0.1, 0.1)), frame=fk, shoulder=False)
            PO.setr(per, 'hand_' + s, x=-20, frame=fk); PO.curl(per, s, 0.45, frame=fk)
    expr(per, f0 + 6, eyes='blink', mouth='O'); expr(per, m + 10, 'sleepy')
    rest(per, f0 + dur + 14, ARM_BONES + SPINE)   # Dec 11: arms float down over 17 f (8 f = hand pops)


def peek(per, f0, side='l', dur=12, hold=20):
    """peek around a door / corner: hips shift the other way, the spine curves into the lean, head tilts and leans
    further, the leading hand comes up as if holding the door edge, the other arm hangs soft away from the body.
    Small overshoot going in, curious head bob while holding, quick pull back."""
    sc = bpy.context.scene; sx = 1 if side == 'l' else -1
    i1 = f0 + dur; h1 = i1 + hold; o1 = h1 + 9
    sc.frame_set(f0); PO.upd()
    fwd, sd, upv = _frame(per, side)
    base = per.arm.location.copy()
    H0 = per.arm.matrix_world @ PO.pb(per, 'hand_' + side).head
    PO.key(per, SPINE + ARM_BONES, f0); _root_key(per, f0, loc=base)
    def lean(f, k):
        PO.setr(per, 'pelvis', z=sx * 4 * k, frame=f)
        PO.setr(per, 'spine_01', z=-sx * 9 * k, frame=f); PO.setr(per, 'spine_02', z=-sx * 11 * k, frame=f)
        PO.setr(per, 'spine_03', z=-sx * 6 * k, frame=f); PO.setr(per, 'neck_01', z=-sx * 7 * k, frame=f)
        PO.setr(per, 'Head', z=-sx * 9 * k, frame=f)
        _root_key(per, f, loc=base - sd * 0.035 * k)                      # hips shift the other way
    lean(i1 - 2, 1.12); lean(i1 + 2, 1.0); lean(h1, 1.0); lean(o1, 0.0)
    for k, f in enumerate(range(i1 + 4, h1 - 2, 6)):                      # curious little head bobs
        PO.setr(per, 'Head', z=-sx * 9, x=(3 if k % 2 == 0 else -2), frame=f)
    for f in range(f0 + 1, o1 + 1):                                       # leading hand on the 'door edge'
        sc.frame_set(f); PO.upd()
        w = ss(f0, i1 - 2, f) * (1 - ss(h1, o1, f))
        S = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
        L = _arm_len(per, side)
        edge = S + sd * 0.32 * L + fwd * 0.34 * L - upv * 0.05 * L
        PO.hand_to(per, side, H0.lerp(edge, w), pole_world=S + sd * 0.3 - upv * 0.6, frame=f)
        if w > 0.02:
            PO.palm_to(per, side, sd * 0.8 + fwd * 0.3, frame=f, amount=w)
    o = 'r' if side == 'l' else 'l'
    PO.setr(per, 'upperarm_' + o, x=8, z=(-1 if o == 'l' else 1) * 20, frame=i1); PO.setr(per, 'lowerarm_' + o, x=28, frame=i1)
    PO.setr(per, 'upperarm_' + o, x=8, z=(-1 if o == 'l' else 1) * 20, frame=h1)
    PO.setr(per, 'lowerarm_' + o, x=28, frame=h1)
    rest(per, o1 + 4, ['upperarm_' + o, 'lowerarm_' + o])
    PO.curl(per, side, 0.34, 0.25, frame=f0); PO.curl(per, side, 0.55, 0.3, frame=i1); PO.curl(per, side, 0.55, 0.3, frame=h1)
    PO.curl(per, side, 0.34, 0.25, frame=o1)
    expr(per, f0 + 4, 'curious' if 'curious' in F.EXPR else 'soft'); expr(per, i1, 'surprised'); expr(per, i1 + 10, 'grin')
    gaze(per, i1 - 3, sx * 8, 0); gaze(per, o1, 0, 0)


MOTIONS['E'] = ['crouch', 'crawl', 'run', 'sit_cross_legged', 'rock_baby', 'give_object', 'high_five', 'shrug', 'nod', 'shake_head', 'clap', 'stretch_yawn', 'peek']


# ============================================================ GENERAL TOGETHER-MOVES (Dec 4)
def hold_hands(a, b, f0, f1, aside='r', bside='l', swing=True):
    """two people standing side by side holding hands (small arm swing, they look at each other now and then)"""
    for f in range(f0, f1 + 1, 4):
        bpy.context.scene.frame_set(f); PO.upd()
        sa = a.arm.matrix_world @ PO.pb(a, 'upperarm_' + aside).head; sb = b.arm.matrix_world @ PO.pb(b, 'upperarm_' + bside).head
        mid = sa.lerp(sb, 0.5); mid.z = min(sa.z, sb.z) - 0.32 * (1.0 if b.kind not in ('kid', 'toddler') else 0.6)
        mid += (a.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))) * (0.04 * math.sin(f * 0.15) if swing else 0)
        d = (sb - sa).normalized()
        PO.hand_to(a, aside, mid - d * 0.025, frame=f); PO.hand_to(b, bside, mid + d * 0.025, frame=f)
        PO.curl(a, aside, 0.65, frame=f); PO.curl(b, bside, 0.65, frame=f)
    look_at(b, f0 + 10, a.arm.matrix_world @ PO.pb(a, 'Head').head + Vector((0, 0, 0.15)), dur=10, hold=20)
    expr(a, f0, 'soft'); expr(b, f0 + 14, 'smile')


def kneel_hug(adult, kid, f0):
    """adult goes down on one knee to the kid's height, then they hug"""
    kneel(adult, f0, dur=16, down=True)
    # Dec 11: his raised knee / shin went 4.1 cm into her thigh: key his root every frame, then slide him back (measured,
    # smoothed) only as far as his legs need to clear her
    sc_ = bpy.context.scene; fr = list(range(f0, f0 + 18 + 12 + 30 + 40 + 1))      # through the release + stand-up
    for f in fr:
        sc_.frame_set(f); adult.arm.keyframe_insert('location', frame=f)
    sc_.frame_set(f0); PO.upd()
    ar, kr = adult.arm.matrix_world.translation, kid.arm.matrix_world.translation
    _push_clear(adult, kid, fr, (ar.x - kr.x, ar.y - kr.y, 0), parts=('thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r'))
    hug(adult, kid, f0 + 18, dur=12, hold=30)


def hand_on_shoulder(a, b, f0, side='r', hold=30):
    """a puts a comforting hand on b's shoulder (near shoulder of b)"""
    bpy.context.scene.frame_set(f0); PO.upd()
    sa = a.arm.matrix_world @ PO.pb(a, 'upperarm_' + side).head
    cands = [b.arm.matrix_world @ PO.pb(b, 'upperarm_' + s).head for s in ('l', 'r')]
    bback = b.arm.matrix_world.to_3x3() @ Vector((0, 1, 0))
    # Dec 11: ON the shoulder skin, a little toward the back: the forearm passes behind b's head, not past the cheek
    shb = min(cands, key=lambda c: (c - sa).length); bc = b.arm.matrix_world @ PO.pb(b, 'spine_03').tail
    outw = Vector((shb.x - bc.x, shb.y - bc.y, 0)).normalized()          # toward his side: the target stays ON the shoulder top
    tgt = _skin_pt(b, shb + bback * 0.04 - outw * 0.02, Vector((0, 0, 1)), gap=0.03)
    A3 = a.arm.matrix_world.to_3x3(); aside = A3 @ Vector((1 if side == 'l' else -1, 0, 0))
    PO.key(a, ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side], f0)
    pole_ = sa + A3 @ Vector((0, 0.45, 0)) - Vector((0, 0, 0.35)) + aside * 0.1          # elbow back + down
    h0 = a.arm.matrix_world @ PO.pb(a, 'hand_' + side).head; afwd = A3 @ Vector((0, -1, 0))
    PO.hand_to(a, side, h0 + afwd * 0.14 + outw * 0.06 + Vector((0, 0, 0.12)), frame=f0 + 4)        # up in front of herself
    PO.hand_to(a, side, tgt + Vector((0, 0, 0.09)) + outw * 0.06, pole_world=pole_, frame=f0 + 8)   # over, then down onto it
    PO.hand_to(a, side, tgt, pole_world=pole_, frame=f0 + 12)
    PO.setr(a, 'hand_' + side, x=30, frame=f0 + 12); PO.curl(a, side, 0.35, frame=f0 + 12)
    PO.key(a, ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side], f0 + 12 + hold)
    look_at(b, f0 + 10, sa + Vector((0, 0, 0.3)), dur=10)
    expr(b, f0 + 16, 'soft'); expr(a, f0 + 4, 'soft')


def hug_from_behind(a, b, f0, dur=14, hold=30):
    """a steps in behind b and wraps both arms around b's chest; b's hands come up to a's forearms.
    Dec 11 bug guard: hands were aimed 13 cm in front of b's spine (inside the ribs), forearms went 7 cm through
    b's chest. Now the palms land ON b's front skin (ray cast), the elbows go out round b's sides, and b's hands
    land on a's forearms."""
    bpy.context.scene.frame_set(f0); PO.upd()
    chest = b.arm.matrix_world @ PO.pb(b, 'spine_03').head
    B3 = b.arm.matrix_world.to_3x3()
    bfwd = (B3 @ Vector((0, -1, 0))).normalized(); bside = (B3 @ Vector((1, 0, 0))).normalized()
    PO.key(a, ARM_BONES + ['spine_02', 'Head'], f0); PO.key(b, ARM_BONES, f0)
    for s_, sx_ in (('l', 1), ('r', -1)):                # Dec 12: her arms lift a little out mid-wrap: his forearms go UNDER them
        PO.setr(b, 'upperarm_' + s_, x=15, z=sx_ * 30, frame=f0 + dur // 2); PO.setr(b, 'lowerarm_' + s_, x=25, frame=f0 + dur // 2)
    # Dec 11: measured, not guessed: the forearm chord cut b's rib corner 4.6 cm. Pose, measure a's arms inside b
    # (same test as the bug scan), move the palms out + wider until the arms rest ON b (< 2.5 cm skin squash).
    for f in (f0 + dur, f0 + dur + hold):
        for k in range(8):
            out, wide, el = 0.015 + 0.02 * k, 0.11 + 0.012 * k, 0.35 + 0.08 * k
            bpy.context.scene.frame_set(f); PO.upd()
            for s_, sg in (('l', 1), ('r', -1)):
                palm = _skin_pt(b, chest + bside * sg * wide + Vector((0, 0, 0.02)), bfwd, gap=out)   # palm on b's front, wide apart
                sh = a.arm.matrix_world @ PO.pb(a, 'upperarm_' + s_).head
                pole = sh + bside * sg * 0.9 + bfwd * 0.45 - Vector((0, 0, 0.15))                 # elbow forward round b's flank
                PO.hand_to(a, s_, palm, pole_world=pole, frame=f)
                PO.curl(a, s_, 0.25, frame=f)
            PO.setr(a, 'spine_02', x=5, frame=f); PO.setr(a, 'Head', x=4, y=-24, z=12, frame=f)   # cheek beside b's head, not on it
            bpy.context.scene.frame_set(f); PO.upd()
            for s_, sg in (('l', 1), ('r', -1)):                                                     # b holds a's forearms;
                fa = a.arm.matrix_world @ PO.pb(a, 'lowerarm_' + s_).tail                             # her elbows lift out so
                tgt = _skin_pt(a, fa + bside * sg * 0.03, bfwd, gap=0.035)                            # his arms pass between
                bsh = b.arm.matrix_world @ PO.pb(b, 'upperarm_' + s_).head                            # her arms and her ribs
                PO.hand_to(b, s_, tgt, pole_world=bsh + bside * sg * el - bfwd * 0.15 - Vector((0, 0, 0.25)), frame=f)
                PO.curl(b, s_, 0.35, frame=f)
            if max(_part_depth(a, b, f, ('upperarm', 'lowerarm', 'hand'))[0],
                   _part_depth(b, a, f, ('upperarm', 'lowerarm', 'hand'))[0]) < 0.025:
                break
    expr(a, f0 + dur, 'eyes_closed'); expr(b, f0 + dur, 'joy')


def group_hug(people, f0, dur=14, hold=34):
    """3+ people hug in a circle: everyone wraps arms round the two next to them"""
    bpy.context.scene.frame_set(f0); PO.upd()
    centre = sum((p.arm.matrix_world.translation for p in people), Vector()) / len(people)
    for i, p in enumerate(people):
        nl = people[(i + 1) % len(people)]; nr = people[(i - 1) % len(people)]
        PO.key(p, ARM_BONES + ['spine_02', 'Head'], f0)
        for f in (f0 + dur, f0 + dur + hold):
            for s, other in (('l', nl), ('r', nr)):
                back = other.arm.matrix_world @ PO.pb(other, 'spine_03').head
                PO.hand_to(p, s, back.lerp(centre, -0.15) + Vector((0, 0, -0.05)), frame=f)
                PO.curl(p, s, 0.3, frame=f)
            PO.setr(p, 'spine_02', x=10, frame=f); PO.setr(p, 'Head', x=8, frame=f)
        expr(p, f0 + dur, 'laugh_closed' if i % 2 else 'eyes_closed'); expr(p, f0 + dur + hold, 'smile')


def sit_side_by_side(people, f0, seat_pts, yaw=0):
    """everyone sits down on the given seat points (couch / bench), small time offsets so it looks natural"""
    for i, (p, s) in enumerate(zip(people, seat_pts)):
        sit_chair(p, f0 + i * 5, s, yaw=yaw, dur=18)
        blinks(p, f0, f0 + 200, 11 + i)


def lean_on_shoulder(leaner, other, f0, dur=16, hold=40):
    """leaner tips the head onto the other's shoulder (sitting or standing side by side, ~0.52 m apart), eyes close;
    the near arm goes round the other's back"""
    PO.rest_head(leaner)                                  # bug guard: a resting head may tilt 30 deg, not 15
    bpy.context.scene.frame_set(f0); PO.upd()
    side = (other.arm.matrix_world.translation - leaner.arm.matrix_world.translation)
    loc = leaner.arm.matrix_world.inverted().to_3x3() @ side
    s = 1 if loc.x > 0 else -1
    PO.key(leaner, ['spine_02', 'spine_03', 'neck_01', 'Head'], f0)
    # Dec 11 bug guard: rest ON the shoulder, not in it. Her near arm goes round his back (their upper arms overlapped
    # 5 cm side by side), then the tilt eases off until her head sinks < 1.2 cm into his shoulder and stays >= 1.7 cm
    # from his head (the scan's head-gap rule).
    near = 'l' if s > 0 else 'r'
    PO.key(leaner, ['upperarm_' + near, 'lowerarm_' + near, 'hand_' + near], f0)
    bpy.context.scene.frame_set(f0); PO.upd()
    L3 = leaner.arm.matrix_world.to_3x3(); h0 = leaner.arm.matrix_world @ PO.pb(leaner, 'hand_' + near).head
    PO.hand_to(leaner, near, h0 + L3 @ Vector((0, 0.16, 0)) + Vector((0, 0, 0.08)), frame=f0 + dur // 2)   # behind her first
    fm = f0 + dur + hold // 2
    for amt in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4):
        for f in (f0 + dur, f0 + dur + hold):
            PO.setr(leaner, 'spine_02', z=-s * 8 * amt, frame=f); PO.setr(leaner, 'spine_03', z=-s * 6 * amt, frame=f)
            PO.setr(leaner, 'neck_01', z=-s * 14 * amt, frame=f); PO.setr(leaner, 'Head', z=-s * 18 * amt, x=6, frame=f)
            bpy.context.scene.frame_set(f); PO.upd()
            O3 = other.arm.matrix_world.to_3x3(); oback = O3 @ Vector((0, 1, 0))
            waist = _skin_pt(other, other.arm.matrix_world @ PO.pb(other, 'spine_01').head + oback * 0.02, oback, gap=0.035)
            lsh = leaner.arm.matrix_world @ PO.pb(leaner, 'upperarm_' + near).head
            PO.hand_to(leaner, near, waist, pole_world=lsh + oback * 0.4 - Vector((0, 0, 0.3)), frame=f)
            PO.curl(leaner, near, 0.3, frame=f)
        dh = _part_depth(leaner, other, fm, ('Head', 'neck_01'))[0]
        if dh <= 0.012 and _head_gap(leaner, other, fm) >= 0.017:
            break
    expr(leaner, f0 + dur, 'eyes_closed'); expr(other, f0 + dur + 4, 'soft')


MOTIONS['F'] = ['hold_hands', 'kneel_hug', 'hand_on_shoulder', 'hug_from_behind', 'group_hug', 'sit_side_by_side', 'lean_on_shoulder']


# ============================================================ BATCH G (Dec 4): the last everyday moves
def _fwd(yaw):
    return Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))


def push_cart(per, f0, f1, path, cart, handle_back=0.475, handle_z=1.03, gap=0.36, step=2):
    """walk behind a shopping cart / stroller and push it: hands stay on the handle, slight forward lean.
    cart = root Empty whose +X is its front and whose handle sits handle_back behind its origin (props.shopping_cart)"""
    walk(per, f0, f1, path, arms=0.0, step=step, amp=15)
    for f in range(f0, f1 + 9, step):
        bpy.context.scene.frame_set(f); PO.upd()
        a = per.arm; yaw = math.degrees(a.rotation_euler.z); fw = _fwd(yaw)
        side = Vector((-fw.y, fw.x, 0))
        cart.location = Vector((a.location.x, a.location.y, 0)) + fw * (gap + handle_back)
        cart.rotation_euler = (0, 0, math.atan2(fw.y, fw.x))
        cart.keyframe_insert('location', frame=f); cart.keyframe_insert('rotation_euler', frame=f)
        hz = min(handle_z, (a.matrix_world @ PO.pb(per, 'upperarm_l').head).z - 0.12)
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(per, 'spine_01', x=7, frame=f)
            PO.hand_to(per, s, cart.location - fw * handle_back + Vector((0, 0, hz)) + side * sx * 0.19, frame=f)
            PO.curl(per, s, 0.7, frame=f)
    expr(per, f0, 'soft')


def open_door(per, f0, hinge, knob_local=(0.8, -0.06, 1.0), side='r', swing=-80, dur=26, let_go=True, reach_len=0.5, through=0.0):
    """reach for the knob and PUSH the door open (it swings away from the person), hand rides the knob and the person
    walks forward with it (never reaches backwards), then lets go and optionally walks on `through` metres.
    hinge = the door's hinge Empty (props.door). swing sign must move the knob AWAY from the person."""
    sc = bpy.context.scene
    reach = f0 + 10
    a = per.arm; p0 = a.location.copy(); yaw = math.degrees(a.rotation_euler.z); fw = _fwd(yaw)
    z0 = hinge.rotation_euler.z
    hinge.keyframe_insert('rotation_euler', frame=reach)
    hinge.rotation_euler.z = z0 + math.radians(swing); hinge.keyframe_insert('rotation_euler', frame=reach + dur)
    sc.frame_set(reach); PO.upd()
    # sanity: the knob must travel away from the person, else flip the swing
    k0 = hinge.matrix_world @ Vector(knob_local)
    sc.frame_set(reach + dur); PO.upd()
    k1 = hinge.matrix_world @ Vector(knob_local)
    if (k1 - k0).dot(fw) < 0:
        hinge.keyframe_delete('rotation_euler', frame=reach + dur)
        hinge.rotation_euler.z = z0 - math.radians(swing); hinge.keyframe_insert('rotation_euler', frame=reach + dur)
    # how far the body must follow the knob so the arm never stretches behind the shoulder
    sc.frame_set(reach + dur); PO.upd()
    kend = hinge.matrix_world @ Vector(knob_local)
    move = max(0.0, (kend - p0).dot(fw) - reach_len)
    end = p0 + fw * (move + through)
    walk(per, reach + 2, reach + dur + (14 if through else 4), [(p0.x, p0.y), (end.x, end.y)], arms=0.0, settle=6)
    PO.key(per, ARM_BONES + SPINE, f0)
    last = reach + dur
    for f in [reach] + list(range(reach + 1, last + 1)):          # every frame: walk keys arms every frame too
        sc.frame_set(f); PO.upd()
        k = ss(0, 1, min(1.0, (f - reach) / dur))       # Dec 11: eased: a linear lean that reverses at the open = upper-body pop
        PO.setr(per, 'spine_01', x=4 + 5 * k, frame=f); PO.setr(per, 'spine_02', z=(-6 if side == 'r' else 6) * k, frame=f)
        PO.hand_to(per, side, hinge.matrix_world @ Vector(knob_local) + Vector((0, 0, -0.02)), frame=f)
        PO.curl(per, side, 0.75, frame=f)
    look_at(per, f0, hinge.matrix_world @ Vector(knob_local), dur=8, hold=reach + dur - f0 - 8)   # Dec 11: hold ENDS at the open
    # (it ran to f0+8+hold, past the look-ahead below, which pulled the head back to the knob for a frame: 3.9x pop)
    if let_go:                                   # let go: clear the walk's arm keys so the arm EASES down (no snap)
        for f in range(last + 1, last + 14):     # Dec 11: from the open (the door stops at `last`); the spine too: the walk's
            for b in ARM_BONES + ['spine_01', 'spine_02']:   # own 3 deg lean took over in one frame from the 9 deg push (head pop)
                try:
                    PO.pb(per, b).keyframe_delete('rotation_euler', frame=f)
                except RuntimeError:
                    pass
        rest(per, last + 14, ARM_BONES + ['spine_01', 'spine_02'])
        look_at(per, last, a.matrix_world.translation + fw * 3 + Vector((0, 0, 1.5)), dur=10)
    expr(per, last, 'smile')


def climb_couch(per, f0, seat_front_world, yaw_couch=0.0, seat_h=0.44, dur=34):
    """kid climbs onto a couch: faces it, hands on the seat, one knee up, kneels on the cushion, turns round and sits.
    seat_front_world = front edge of the seat (floor level x,y); yaw_couch = the couch's facing yaw (kid ends facing it)"""
    a = per.arm; B = a.data.bones
    L1, L2 = _leg_bits(per)
    hip = B['thigh_l'].head_local.z
    face = yaw_couch + 180; fw = _fwd(face)                    # towards the couch back
    p0 = Vector(seat_front_world) - fw * 0.16; p0.z = 0
    rest(per, f0, LEG_BONES + SPINE + ARM_BONES); _root_key(per, f0, loc=p0, yaw=face)
    f1 = f0 + 8                                                 # hands on the cushion, right knee lifts
    PO.setr(per, 'spine_01', x=24, frame=f1); PO.setr(per, 'spine_02', x=10, frame=f1)
    PO.setr(per, 'thigh_r', x=95, frame=f1); PO.setr(per, 'calf_r', x=110, frame=f1); PO.setr(per, 'foot_r', x=10, frame=f1)
    PO.key(per, ['thigh_l', 'calf_l', 'foot_l'], f1)
    bpy.context.scene.frame_set(f1); PO.upd()
    sd = Vector((-fw.y, fw.x, 0))
    for s, sx in (('l', 1), ('r', -1)):
        PO.hand_to(per, s, Vector(seat_front_world) + fw * 0.12 + sd * sx * 0.14 + Vector((0, 0, seat_h + 0.03)), frame=f1)
    f2 = f0 + 18                                                # up: kneeling on the seat
    kz = seat_h + 0.04 + L1 * math.cos(math.radians(14)) - hip
    _root_key(per, f2, loc=p0 + fw * 0.3 + Vector((0, 0, kz)))
    for s in ('l', 'r'):
        PO.setr(per, 'thigh_' + s, x=14, frame=f2); PO.setr(per, 'calf_' + s, x=125, frame=f2); PO.setr(per, 'foot_' + s, x=-30, frame=f2)
    PO.setr(per, 'spine_01', x=12, frame=f2); PO.setr(per, 'spine_02', x=4, frame=f2)
    bpy.context.scene.frame_set(f2); PO.upd()
    for s, sx in (('l', 1), ('r', -1)):
        PO.hand_to(per, s, Vector(seat_front_world) + fw * 0.5 + sd * sx * 0.16 + Vector((0, 0, seat_h + 0.2)), frame=f2)
    f3 = f0 + 24                                                # turn round on the knees
    _root_key(per, f3, loc=p0 + fw * 0.34 + Vector((0, 0, kz)), yaw=yaw_couch)
    rest(per, f3, ARM_BONES + ['spine_01', 'spine_02'])
    seat = Vector(seat_front_world) + fw * 0.36; seat.z = seat_h
    sit_chair(per, f3, seat, yaw=yaw_couch, dur=dur - 24)
    PO.relax(per, frame=f0 + dur + 2)
    expr(per, f0, 'soft'); expr(per, f0 + dur, 'grin')




def lie_floor(per, f0, spot_world, yaw=0, dur=44, arms='out'):
    """sit down on the floor (legs out) then lie back flat; arms 'out' (snow-angel / star gazing) or 'head' (hands behind head)"""
    from mathutils import Matrix
    sit_floor(per, f0, spot_world, yaw=yaw, dur=22, style='legs')
    a = per.arm; hip = a.data.bones['thigh_l'].head_local.z
    H0 = Vector(spot_world) + Vector((0, 0, 0.07))
    fs = f0 + 22
    for i, f in enumerate(range(fs, f0 + dur + 1, 2)):
        k = ss(0, 1, (f - fs) / max(1, f0 + dur - fs))
        ang = -90 * k
        R = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(ang), 3, 'X')
        H = H0 + Vector((0, 0, 0.04 * k))
        _root_key(per, f, loc=H - R @ Vector((0, 0, hip)), rot=(math.radians(ang), 0, math.radians(yaw)))
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(per, 'thigh_' + s, x=88 * (1 - k) + 2, z=sx * 6, frame=f); PO.setr(per, 'calf_' + s, x=4, frame=f)
            PO.setr(per, 'foot_' + s, x=-25 * k, frame=f)
        PO.setr(per, 'spine_01', x=-6 * (1 - k), frame=f); PO.setr(per, 'spine_02', x=6 * (1 - k), frame=f)
    ground_lock(per, fs, f0 + dur)
    fe = f0 + dur
    for s, sx in (('l', 1), ('r', -1)):
        if arms == 'out':
            PO.setr(per, 'upperarm_' + s, x=0, z=sx * 0 - sx * 70, frame=fe + 8); PO.setr(per, 'lowerarm_' + s, x=10, frame=fe + 8)
        else:
            PO.setr(per, 'upperarm_' + s, x=-150, z=-sx * 40, frame=fe + 8); PO.setr(per, 'lowerarm_' + s, x=140, frame=fe + 8)
    PO.setr(per, 'Head', x=-6, frame=fe + 8)
    expr(per, fe, 'soft'); expr(per, fe + 10, 'smile')


def sleep_toss(per, f0, f1, bed_top_world, yaw=0, tosses=1, first=-1):
    """asleep on the back, then rolls onto the side (knees up, hands under the cheek) - restless sleeper"""
    PO.rest_head(per)                                  # bug guard: a resting head may tilt 30 deg, not 15
    lie_asleep(per, f0, f1, bed_top_world, yaw=yaw)
    z = Vector(bed_top_world) + Vector((0, 0, 0.11))
    seg = (f1 - f0) // (tosses + 1)
    side = first
    for t in range(tosses):
        fa = f0 + seg * (t + 1) - 8; fb = fa + 16
        _root_key(per, fa, loc=z, rot=(math.radians(-90), 0, math.radians(yaw)))
        PO.key(per, LEG_BONES + ARM_BONES + ['Head'], fa)
        roll = side * 75
        _root_key(per, fa + 7, loc=z + Vector((0, 0, 0.03)), rot=(math.radians(-90), math.radians(roll * 0.6), math.radians(yaw)))
        _root_key(per, fb, loc=z + Vector((0, 0, 0.05)), rot=(math.radians(-90), math.radians(roll), math.radians(yaw)))
        for s in ('l', 'r'):
            PO.setr(per, 'thigh_' + s, x=45, frame=fb); PO.setr(per, 'calf_' + s, x=70, frame=fb)
            PO.setr(per, 'upperarm_' + s, x=60, z=0, frame=fb); PO.setr(per, 'lowerarm_' + s, x=100, frame=fb)
        PO.setr(per, 'Head', z=0, x=10, frame=fb)
        expr(per, fa, 'eyes_closed'); expr(per, fb + 4, 'asleep')
        side = -side


def piggyback(adult, kid, f0, f1=None, step=2):
    """kid rides on the adult's back: kid's arms round the neck, legs round the waist, adult holds the knees.
    Kid is parented to the adult's spine_02, so call AFTER a walk (arm keys here override the walk swing)."""
    from mathutils import Matrix
    f1 = f1 or f0
    bpy.context.scene.frame_set(f0); PO.upd()
    A = adult.arm; A3 = A.matrix_world.to_3x3()
    fw, rt, up = A3 @ Vector((0, -1, 0)), A3 @ Vector((-1, 0, 0)), Vector((0, 0, 1))
    PO.setr(adult, 'spine_01', x=14, frame=f0); PO.setr(adult, 'spine_02', x=4, frame=f0); PO.setr(adult, 'Head', x=-10, frame=f0)
    PO.upd()
    back = A.matrix_world @ PO.pb(adult, 'spine_02').head
    Bk = kid.arm.data.bones; hip_k = Bk['thigh_l'].head_local.z
    kid.arm.parent = A; kid.arm.parent_type = 'BONE'; kid.arm.parent_bone = 'spine_02'
    # Dec 11: measured. Her hands went to a point IN FRONT of his neck (arms 7 cm through his chest + shoulders) and his
    # hands to her calf BONES. Now: her hands clasp on his chest skin, elbows over his shoulders; his hands cup under
    # her knees; she sits further back off his spine until her arms clear him.
    best_ = None
    for bd in (0.2, 0.22, 0.24, 0.26, None):                # close on his back (0.35 floated her behind him)
        if bd is None:
            bd = best_[1]
        hips = back - fw * bd - up * 0.02
        M = Matrix.Translation(hips - A3 @ Vector((0, 0, hip_k))) @ A3.to_4x4()
        PO.upd(); kid.arm.matrix_world = M; PO.upd()
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'thigh_' + s, x=30, z=sx * 52, frame=f0); PO.setr(kid, 'calf_' + s, x=95, frame=f0)   # knees round the waist, not through it
        PO.setr(kid, 'spine_01', x=0, frame=f0); PO.setr(kid, 'Head', y=-20, x=-4, frame=f0)   # upright, looks over his right shoulder (y = turn)
        bpy.context.scene.frame_set(f0); PO.upd()
        for s, sx in (('l', 1), ('r', -1)):                          # her hands hold the tops of his shoulders
            ks = kid.arm.matrix_world @ PO.pb(kid, 'upperarm_' + s).head
            sa = A.matrix_world @ PO.pb(adult, 'upperarm_' + s).head
            tgt = _skin_pt(adult, sa + up * 0.02 - fw * 0.02 + rt * sx * 0.03, up, gap=0.04)
            PO.hand_to(kid, s, tgt, pole_world=ks + rt * -sx * 0.3 - up * 0.4 - fw * 0.1, frame=f0); PO.curl(kid, s, 0.6, frame=f0)
        bpy.context.scene.frame_set(f0); PO.upd()
        d = max(_part_depth(kid, adult, f0, ('upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r'))[0],
                _part_depth(adult, kid, f0, ('upperarm_l', 'upperarm_r'))[0])
        d += max(0.0, 0.02 - _head_gap(kid, adult, f0)) * 2         # heads keep 2 cm
        if best_ is not None and bd == best_[1] and d >= best_[0]:
            break                                                    # (the re-pose of the best try)
        if best_ is None or d < best_[0]:
            best_ = (d, bd)
        if d < 0.035:
            break
    for s in ('l', 'r'):
        kn = kid.arm.matrix_world @ PO.pb(kid, 'calf_' + s).head
        sh = A.matrix_world @ PO.pb(adult, 'upperarm_' + s).head
        sx = 1 if s == 'l' else -1
        side_ = rt * -sx                                             # his hands hold the OUTSIDE of her knees
        PO.hand_to(adult, s, _skin_pt(kid, kn + side_ * 0.03, (side_ - up * 0.4).normalized(), gap=0.045),
                   pole_world=sh + side_ * 0.5 - up * 0.5 - fw * 0.35, frame=f0)
        PO.curl(adult, s, 0.6, frame=f0)
    for f in range(f0, f1 + 1, step):
        PO.key(adult, ARM_BONES + ['spine_01', 'spine_02', 'Head'], f)
    expr(kid, f0, 'laugh'); expr(adult, f0, 'grin')


def swing_round(adult, kid, f0, turns=1.0, spin=52, step=2):
    """adult holds the kid under the arms and spins round; the kid's legs fly out, both laugh, then a soft set-down.
    kid must start standing ~0.3 m in front of the adult, facing them."""
    from mathutils import Matrix
    A = adult.arm; yaw0 = math.degrees(A.rotation_euler.z)
    Bk = kid.arm.data.bones; chest = Bk['spine_03'].head_local.z
    sh = A.data.bones['upperarm_l'].head_local.z
    kid.arm.parent = A; kid.arm.matrix_parent_inverse = Matrix.Identity(4)
    def place(f, lift, tilt):
        hold = Vector((0, -0.3, chest + (sh - 0.18 - chest) * lift))
        R = Matrix.Rotation(math.pi, 3, 'Z') @ Matrix.Rotation(math.radians(tilt), 3, 'X')
        kid.arm.location = hold - R @ Vector((0, 0, chest)); kid.arm.rotation_euler = (math.radians(tilt), 0, math.pi)
        kid.arm.keyframe_insert('location', frame=f); kid.arm.keyframe_insert('rotation_euler', frame=f)
    up_f, s0, s1 = f0 + 12, f0 + 22, f0 + 22 + spin               # Dec 11: 1 turn, 10 f between lift and spin (pops)
    place(f0, 0, 0); place(up_f, 1, 8)
    for f in range(s0, s1 + 1, step):
        k = (f - s0) / spin; e = ss(0, 1, k)
        _root_key(adult, f, yaw=yaw0 + 360 * turns * e)
        place(f, 1, 8 + 52 * math.sin(math.pi * k))
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'thigh_' + s, x=-6 + 10 * math.sin(math.pi * k), z=sx * (6 + 12 * math.sin(math.pi * k)), frame=f)
            PO.setr(kid, 'calf_' + s, x=12, frame=f)
    _root_key(adult, f0, yaw=yaw0); _root_key(adult, up_f, yaw=yaw0)
    place(s1 + 12, 0, 0)
    for s, sx in (('l', 1), ('r', -1)):
        for f in (up_f, s1):
            PO.setr(kid, 'upperarm_' + s, x=-10, z=sx * 0 - sx * 55, frame=f); PO.setr(kid, 'lowerarm_' + s, x=30, frame=f)
    rest(kid, s1 + 14, ARM_BONES + LEG_BONES)
    # Dec 11: tilting back (legs out) tipped the kid's head 10 cm into his chest: slide the kid out in front of him
    # (kid is parented to his rig: location keys are in his space, -Y = his front)
    _push_clear(kid, adult, range(f0, s1 + 13), (0, -1, 0), b_parts=('pelvis', 'spine', 'neck', 'Head', 'clavicle', 'thigh'))
    for f in [f0, up_f] + list(range(s0, s1 + 1, 4)) + [s1 + 12]:
        bpy.context.scene.frame_set(f); PO.upd()
        lean = 6 if f <= up_f and f > f0 else -8 if s0 <= f <= s1 else 0          # Dec 11: 6 (14 bumped heads)
        PO.setr(adult, 'spine_01', x=lean, frame=f)
        bpy.context.scene.frame_set(f); PO.upd()
        K3 = kid.arm.matrix_world.to_3x3()
        for s, sx in (('l', 1), ('r', -1)):
            ap = kid.arm.matrix_world @ PO.pb(kid, 'upperarm_' + s).head + K3 @ Vector((0, 0, -0.08))
            ks = (K3 @ Vector((sx, 0, 0))).normalized()                      # Dec 11: hands ON the kid's sides under the
            tgt = _skin_pt(kid, ap, ks, gap=0.035)                           # arms, elbows out wide (forearms went
            ash = adult.arm.matrix_world @ PO.pb(adult, 'upperarm_' + ('l' if ks.dot(adult.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))) > 0 else 'r')).head
            hs = 'l' if ks.dot(adult.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))) > 0 else 'r'   # 6 cm through her chest)
            PO.hand_to(adult, hs, tgt, pole_world=ash + ks * 0.5 - Vector((0, 0, 0.3)), frame=f); PO.curl(adult, hs, 0.5, frame=f)
    rest(adult, s1 + 22, ARM_BONES + ['spine_01'])
    expr(kid, f0, 'grin'); expr(kid, up_f, 'laugh'); expr(adult, s0, 'laugh'); expr(kid, s1 + 14, 'joy')


MOTIONS['G'] = ['push_cart', 'open_door', 'climb_couch', 'lie_floor', 'sleep_toss', 'piggyback', 'swing_round']


# ============================================================ secondary motion (Dec 4): hair bounce + head lag
class _P:
    def __init__(self, arm):
        self.arm = arm; self.name = arm.name


def arm_life(per, f0, f1, gain=1.0, seed=0):
    """bake (call LAST, via secondary): arms are never dead still and never move as rigid sticks.
    - breathing sway: upper arm and elbow drift a degree or two, left/right out of phase
    - overlap: the hand trails behind the forearm's acceleration (wrist breaks, then settles with a tiny overshoot)
      - only the hand bone rotates, the wrist stays put, so hand contacts / held props stay where they are"""
    from mathutils import Matrix
    sc = bpy.context.scene; dt = 1.0 / FPS; arm = per.arm
    frames = list(range(f0, f1 + 1)); n = len(frames)
    rnd = random.Random(seed + len(arm.name))
    ph = {s: rnd.uniform(0, 6.28) for s in ('l', 'r')}
    Lh = {s: arm.data.bones['hand_' + s].length * arm.matrix_world.to_scale().x for s in ('l', 'r')}
    S = []
    for f in frames:
        sc.frame_set(f); bpy.context.view_layer.update()
        rec = {}
        for s in ('l', 'r'):
            hb = PO.pb(per, 'hand_' + s)
            rec[s] = dict(ua=tuple(PO.pb(per, 'upperarm_' + s).rotation_euler), la=tuple(PO.pb(per, 'lowerarm_' + s).rotation_euler),
                          ha=hb.rotation_euler.copy(), w=(arm.matrix_world @ hb.head).copy(),
                          M=(arm.matrix_world @ hb.matrix).to_3x3().normalized())
        S.append(rec)
    sub = 4; h = dt / sub; K, C, MS = 140.0, 13.0, 0.38
    st = {s: [Vector(), Vector()] for s in ('l', 'r')}
    for i, f in enumerate(frames):
        t = f / FPS
        for s in ('l', 'r'):
            r = S[i][s]
            if 0 < i < n - 1:
                acc = (S[i + 1][s]['w'] - 2 * r['w'] + S[i - 1][s]['w']) / (dt * dt)
                if acc.length > 60: acc *= 60 / acc.length          # teleports / parenting jumps are not motion
                d, v = st[s]
                for _ in range(sub):
                    v += (-K * d - C * v - acc * MS * gain) * h; d += v * h
                st[s] = [d, v]
            d = st[s][0]
            ub, lb = PO.pb(per, 'upperarm_' + s), PO.pb(per, 'lowerarm_' + s)
            br = math.sin(2 * math.pi * t / 3.7 + ph[s]); br2 = math.sin(2 * math.pi * t / 4.6 + ph[s] * 1.7)
            ub.rotation_euler = (r['ua'][0] + math.radians(1.1 * br * gain), r['ua'][1], r['ua'][2])
            lb.rotation_euler = (r['la'][0] + math.radians(1.8 * br2 * gain), r['la'][1], r['la'][2])
            ub.keyframe_insert('rotation_euler', frame=f); lb.keyframe_insert('rotation_euler', frame=f)
            hb = PO.pb(per, 'hand_' + s)
            dl = r['M'].inverted() @ d; dl.y = 0.0
            ang = min(dl.length / max(Lh[s], 1e-4), 0.33)
            if ang > 1e-4:
                ax = Vector((0, 1, 0)).cross(dl).normalized()
                R = r['ha'].to_matrix() @ Matrix.Rotation(ang, 3, ax)
                hb.rotation_euler = R.to_euler(hb.rotation_mode, r['ha'])
            else:
                hb.rotation_euler = r['ha']
            hb.keyframe_insert('rotation_euler', frame=f)


def secondary(f0, f1, people=None, hair=True, head=True, hk=90.0, hc=9.0, gain=1.0, arms_life=True):
    """bake springy follow-through for everyone in the scene (call LAST, after all moves are keyed):
    - pigtails / ponytail / bun swing from the real acceleration of the head (walks, jumps, swings, carries)
    - the head lags a beat behind fast chest turns and bobs, then settles (no snapping)"""
    sc = bpy.context.scene; dt = 1.0 / FPS
    arms = [p.arm for p in people] if people else [o for o in sc.objects if o.type == 'ARMATURE']
    frames = list(range(f0, f1 + 1))
    for arm in arms:                                   # idle breathing / sway as a layer on top of every move
        if arm.get('idle_spans'):
            body_life(_P(arm), f0, f1)
    for arm in arms:
        per = _P(arm)
        hd = sc.objects.get(arm.name + '_head')
        tails = [o for o in sc.objects if o.name.startswith(arm.name + '_') and ('_tail' in o.name or '_bun' in o.name) and o.type == 'MESH'] if hair else []
        rest_loc = {t.name: t.location.copy() for t in tails}
        hb = PO.pb(per, 'Head') if head else None
        # pass 1: sample (never read back while writing - keys would bias the in-betweens)
        S = []
        for f in frames:
            sc.frame_set(f); bpy.context.view_layer.update()
            M = hd.matrix_world.copy() if hd else None
            ch = arm.matrix_world @ PO.pb(per, 'spine_03').matrix
            S.append(dict(M=M, tails={t.name: (M @ rest_loc[t.name]) for t in tails} if hd else {},
                          yaw=ch.to_euler('XYZ').z, z=ch.translation.z, base=tuple(hb.rotation_euler) if hb else None))
        # pass 2: springs
        sub = 4; h = dt / sub
        st = {t.name: [Vector(), Vector()] for t in tails}
        th, thv, ph, phv = 0.0, 0.0, 0.0, 0.0
        for i, f in enumerate(frames):
            if 0 < i < len(frames) - 1:
                for t in tails:
                    P = [S[j]['tails'][t.name] for j in (i - 1, i, i + 1)]
                    acc = (P[2] - 2 * P[1] + P[0]) / (dt * dt)
                    d, v = st[t.name]
                    for _ in range(sub):
                        v += (-55.0 * d - 6.0 * v - acc * gain - Vector((0, 0, 0))) * h; d += v * h
                    if d.length > 0.028:                       # was 0.06: a ponytail came off the head (011 f66)
                        d *= 0.028 / d.length
                    st[t.name] = [d, v]
                yw = [S[j]['yaw'] for j in (i - 1, i, i + 1)]
                dy1 = (yw[2] - yw[1] + math.pi) % (2 * math.pi) - math.pi; dy0 = (yw[1] - yw[0] + math.pi) % (2 * math.pi) - math.pi
                alpha = (dy1 - dy0) / (dt * dt)
                az = (S[i + 1]['z'] - 2 * S[i]['z'] + S[i - 1]['z']) / (dt * dt)
                for _ in range(sub):
                    thv += (-hk * th - hc * thv - alpha * gain) * h; th += thv * h
                    phv += (-hk * ph - hc * phv + az * 0.9 * gain) * h; ph += phv * h
                th = max(-0.2, min(0.2, th)); ph = max(-0.15, min(0.15, ph))
            for t in tails:
                M = S[i]['M']; d = st[t.name][0]
                if M is not None:
                    dl = M.inverted().to_3x3() @ d
                    t.location = rest_loc[t.name] + dl; t.keyframe_insert('location', frame=f)
            if hb is not None:
                bx, by, bz = S[i]['base']
                hb.rotation_mode = 'XYZ'; hb.rotation_euler = (bx + ph, by + th, bz)
                hb.keyframe_insert('rotation_euler', frame=f)
    if arms_life:
        for arm in arms:
            if arm.data.bones.get("hand_l") and arm.data.bones.get("upperarm_l"):
                arm_life(_P(arm), f0, f1, gain)


def feet_on_floor(f0, f1, people=None, passes=2, floor=0.0):
    """safety pass (call after all moves, before secondary): any upright, unparented person whose ankle dips under
    its rest height gets that leg re-solved with IK (knee keeps its bend direction) - hips are not moved."""
    sc = bpy.context.scene
    arms = [p.arm for p in people] if people else [o for o in sc.objects if o.type == 'ARMATURE']
    for _ in range(passes):
        for f in range(f0, f1 + 1):
            sc.frame_set(f); bpy.context.view_layer.update()
            for arm in arms:
                if arm.parent or abs(arm.rotation_euler.x) > 0.3 or abs(arm.rotation_euler.y) > 0.3:
                    continue
                per = _P(arm)
                for s in ('l', 'r'):
                    rz = floor + arm.data.bones['foot_' + s].head_local.z * arm.matrix_world.to_scale().z
                    w = arm.matrix_world @ PO.pb(per, 'foot_' + s).head
                    if w.z < rz - 0.004:
                        hip = arm.matrix_world @ PO.pb(per, 'thigh_' + s).head
                        knee = arm.matrix_world @ PO.pb(per, 'calf_' + s).head
                        out = knee - (hip + w) / 2
                        pole = knee + (out.normalized() if out.length > 1e-4 else arm.matrix_world.to_3x3() @ Vector((0, -1, 0))) * 0.5
                        PO.foot_to(per, s, Vector((w.x, w.y, rz)), pole_world=pole, frame=f)
                        bpy.context.view_layer.update()


# ============================================================ save to a standalone .blend (kit file)
KIT_FACES_SCRIPT = '''# Maybeville kit: plays the face timelines (expressions, blinks, eye gaze) stored on each face material.
# Runs on file open when Python auto-run is allowed (Blender asks: "Allow Execution").
import bpy, json
_cache = {}
def _at(lst, f):
    cur = lst[0]
    for e in lst:
        if e[0] <= f: cur = e
        else: break
    return cur
def _ss(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0) if b != a else 1.0
    return t * t * (3 - 2 * t)
BLINKABLE = ('open', 'sad', 'worried', 'angry', 'teary', 'surprised', 'look', 'brave', 'thinking', 'confused', 'determined', 'annoyed', 'scared')
def kit_face_handler(scene, *a):
    f = scene.frame_current
    for m in bpy.data.materials:
        raw = m.get('face_tl')
        if not raw or not m.node_tree: continue
        t = _cache.get(m.name)
        if t is None or t[0] != raw: t = _cache[m.name] = (raw, json.loads(raw))
        t = t[1]; nt = m.node_tree.nodes
        eyes = _at(t['eyes'], f)[1]; mouth = _at(t['mouth'], f)[1]
        if eyes in BLINKABLE and any(b <= f < b + 3 for b in t['blinks']): eyes = 'blink'
        ie = bpy.data.images.get('face_eyes_v2_' + eyes) or bpy.data.images.get('face_eyes_' + eyes)
        im = bpy.data.images.get('face_mouth_v2_' + mouth) or bpy.data.images.get('face_mouth_' + mouth)
        if ie and t['n_eyes'] in nt: nt[t['n_eyes']].image = ie
        if im and t['n_mouth'] in nt: nt[t['n_mouth']].image = im
        g = t['gaze']; i = max([k for k in range(len(g)) if g[k][0] <= f] or [0])
        if i + 1 < len(g):
            u = _ss(g[i][0], g[i + 1][0], f) if g[i + 1][0] - f < 8 else 0.0
            dx = g[i][1] + (g[i + 1][1] - g[i][1]) * u; dy = g[i][2] + (g[i + 1][2] - g[i][2]) * u
        else:
            dx, dy = g[i][1], g[i][2]
        if t['n_gaze'] in nt: nt[t['n_gaze']].inputs['Location'].default_value = (-dx / 360.0, -dy / 180.0, 0)
hs = bpy.app.handlers.frame_change_pre
for h in list(hs):
    if getattr(h, '__name__', '') == 'kit_face_handler': hs.remove(h)
hs.append(kit_face_handler)
'''


def bake_faces_for_save():
    """store every face timeline on its material + make all face images it needs + embed the playback script"""
    import json
    for name, t in TL.items():
        fc = t['face']; mat = fc['eyes'].id_data
        mats = [m for m in bpy.data.materials if m.node_tree == mat] or [m for m in bpy.data.materials if m.node_tree and fc['eyes'].name in m.node_tree.nodes and m.node_tree.nodes[fc['eyes'].name] == fc['eyes']]
        eyes = sorted({e[1] for e in t['eyes']} | ({'blink'} if t['blinks'] else set()))
        for s in eyes: F.eyes_img(s)
        for s in {e[1] for e in t['mouth']}: F.mouth_img(s)
        data = dict(eyes=[list(e) for e in t['eyes']], mouth=[list(e) for e in t['mouth']], blinks=list(t['blinks']),
                    gaze=[list(g) for g in t['gaze']], n_eyes=fc['eyes'].name, n_mouth=fc['mouth'].name, n_gaze=fc['gaze'].name)
        for m in mats:
            m['face_tl'] = json.dumps(data)
    tx = bpy.data.texts.get('kit_faces.py') or bpy.data.texts.new('kit_faces.py')
    tx.from_string(KIT_FACES_SCRIPT); tx.use_module = True; tx.use_fake_user = True


# ============================================================ BATCH H (Dec 8): everyday moves with items
# Every hand is steered EVERY frame (no euler in-betweens), the item sits in the hand_prop socket (hold_item),
# and the hand is turned by naming where the fingers (F), the thumb (T) or the palm (P) point.
def _fr(per, side):
    """world helpers at the current frame: forward, out-to-this-side, up, shoulder point, arm length"""
    M = per.arm.matrix_world.to_3x3(); sx = 1 if side == 'l' else -1
    return ((M @ Vector((0, -1, 0))).normalized(), (M @ Vector((sx, 0, 0))).normalized(), Vector((0, 0, 1)),
            per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head, _arm_len(per, side))


def _hd(per):
    return per.arm.matrix_world @ PO.pb(per, 'Head').head, per.head_r


def _hsc(per, side):
    return per.arm.data.bones['hand_' + side].length / 0.075 * per.arm.matrix_world.to_scale().x


def _basis(side, F=None, T=None, P=None):
    """complete the hand frame from two of fingers F / thumb T / palm P (left: T = P x F, right: T = F x P)"""
    if F is not None and P is not None:
        F = Vector(F).normalized(); P = Vector(P); P = (P - F * P.dot(F)).normalized()
        T = P.cross(F) if side == 'l' else F.cross(P)
    elif T is not None and P is not None:
        T = Vector(T).normalized(); P = Vector(P); P = (P - T * P.dot(T)).normalized()
        F = T.cross(P) if side == 'l' else P.cross(T)
    else:
        F = Vector(F).normalized(); T = Vector(T); T = (T - F * T.dot(F)).normalized()
        P = F.cross(T) if side == 'l' else T.cross(F)
    return F, T, P


def _turn(side, F1, P1, F2, P2, k):
    """blend two hand orientations by ROTATION (slerp), not by mixing vectors (that can collapse and flip)"""
    A = _basis(side, F=F1, P=P1); B = _basis(side, F=F2, P=P2)
    qa = Matrix((A[0], A[1], A[2])).transposed().to_quaternion()
    qb = Matrix((B[0], B[1], B[2])).transposed().to_quaternion()
    if qa.dot(qb) < 0:
        qb = -qb
    M = qa.slerp(qb, k).to_matrix()
    return M.col[0].copy(), M.col[2].copy()


def _wrist_for(per, side, sock, F=None, T=None, P=None):
    F, T, P = _basis(side, F, T, P); hs = _hsc(per, side)
    return sock - F * 0.045 * hs - P * 0.036 * hs


_LASTF = {}


def _put(per, side, f, wrist=None, sock=None, F=None, T=None, P=None, pole=None, w=1.0, shoulder=True):
    """one frame: wrist (or the hand_prop socket) to a world point, the hand turned to F/T/P (blend w)"""
    given = sum(x is not None for x in (F, T, P))
    if given == 1:                                                   # only the item axis is set: fingers follow the forearm
        bpy.context.view_layer.update()
        el = per.arm.matrix_world @ PO.pb(per, 'lowerarm_' + side).head
        wr = per.arm.matrix_world @ PO.pb(per, 'hand_' + side).head
        fa = (wr - el).normalized()
        ax = Vector(T if T is not None else P).normalized()
        F = (fa - ax * fa.dot(ax)).normalized()                     # keep the item axis exact, bend the wrist least
    if given == 0:
        PO.hand_to(per, side, wrist, pole_world=pole, frame=f, shoulder=shoulder)
        PO.pb(per, 'hand_' + side).keyframe_insert('rotation_euler', frame=f)
        return wrist
    given_t = given == 1 and T is not None
    F, T, P = _basis(side, F, T, P)
    if sock is not None:
        hs = _hsc(per, side); wrist = sock - F * 0.045 * hs - P * 0.036 * hs
    PO.hand_to(per, side, wrist, pole_world=pole, frame=f, shoulder=shoulder)
    if given == 1:                                                   # re-aim with the solved forearm
        el = per.arm.matrix_world @ PO.pb(per, 'lowerarm_' + side).head
        fa = (wrist - el).normalized(); ax = T if T is not None else P
        F = fa - ax * fa.dot(ax)
        lk = (per.arm.name, side); last = _LASTF.get(lk)
        if last is not None and last[0] == f - 1:                    # stay continuous when the item axis runs along the forearm
            F = F + (last[1] - ax * last[1].dot(ax)) * 0.6
        F = F.normalized(); _LASTF[lk] = (f, F.copy())
        F, T, P = _basis(side, F=F, T=T) if given_t else _basis(side, F=F, P=P)
    if w > 0.001:
        PO.palm_to(per, side, P, frame=f, amount=min(1.0, w))           # the FOREARM takes the roll (no wrung wrist)
        PO.hand_orient(per, side, F, P, frame=f, w=min(1.0, w))
    else:
        PO.pb(per, 'hand_' + side).keyframe_insert('rotation_euler', frame=f)
    return wrist


def _arm_keys(per, side, f):
    PO.key(per, ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side], f)


def _hands0(per):
    return {s: per.arm.matrix_world @ PO.pb(per, 'hand_' + s).head for s in ('l', 'r')}


def phone_call(per, f0, phone, side='r', talk_frames=56, seed=4):
    """phone call: the phone is in the hand, it comes up IN FRONT of the chest to the ear (screen to the cheek),
    the head tilts into it, talking with small nods and a laugh, then the phone comes back down the same way"""
    sc = bpy.context.scene; sx = 1 if side == 'l' else -1
    r1 = f0 + 13; t1 = r1 + talk_frames; e1 = t1 + 13
    hold_item(per, side, phone, 'phone')
    sc.frame_set(f0); PO.upd()
    H0 = _hands0(per)[side]
    _arm_keys(per, side, f0); PO.key(per, ['Head', 'neck_01'], f0)
    for f in range(f0 + 1, e1 + 1):
        sc.frame_set(f); PO.upd()
        fwd, sd, up, S, L = _fr(per, side); hc, hr = _hd(per)
        F = up * 0.82 + fwd * 0.5; P = -sd
        sock = hc + sd * hr * 1.22 + fwd * hr * 0.3 - up * hr * 0.2       # phone middle against the cheek / ear
        Pend = _wrist_for(per, side, sock, F=F, P=P)
        Mid = S + fwd * 0.42 * L + sd * 0.02 * L - up * 0.3 * L
        if f <= r1:
            t = ss(0, 1, (f - f0) / (r1 - f0)); W = _bez(H0, Mid, Pend, t); w = ss(0.15, 0.8, t)
        elif f <= t1:
            W = Pend; w = 1.0
        else:
            t = ss(0, 1, (f - t1) / (e1 - t1)); W = _bez(Pend, Mid, H0, t); w = 1 - ss(0.2, 0.85, t)
        _put(per, side, f, wrist=W, F=F, P=P, pole=S + sd * 0.22 - up * 0.5 + fwd * 0.22, w=w)
    PO.setr(per, 'Head', z=sx * 7, frame=r1 + 2); PO.setr(per, 'neck_01', z=sx * 3, frame=r1 + 2)
    PO.setr(per, 'Head', z=sx * 7, frame=t1); PO.setr(per, 'neck_01', z=sx * 3, frame=t1)
    PO.setr(per, 'Head', z=0, frame=e1 + 2); PO.setr(per, 'neck_01', z=0, frame=e1 + 2)
    expr(per, f0, 'soft')
    talk(per, r1 + 3, t1 - 2, seed=seed, end='smile', nod=True, rate=3.0)
    m = (r1 + t1) // 2
    expr(per, m, eyes='happy'); expr(per, m + 10, eyes='open')
    rest(per, e1 + 4, ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side])


def eat_spoon(per, f0, bowl, spoon, scoops=3, cyc=26):
    """eat from a bowl held on the LEFT palm in front of the belly, spoon in the right hand held like a pencil (it
    leaves the hand between thumb and index): dip, scoop, up to the mouth (head meets it, mouth opens, closes on
    the spoon), chew, and again"""
    sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    fwd, sdl, up, Sl, L = _fr(per, 'l')
    bw = Sl + fwd * 0.5 * L - up * 0.56 * L - sdl * 0.18 * L           # left wrist under the bowl
    for f in (f0, f0 + 1):
        _put(per, 'l', f, wrist=bw, F=fwd * 0.75 - sdl * 0.55, P=up, pole=Sl + sdl * 0.3 - up * 0.5)
    hold_item(per, 'l', bowl, 'flat')
    hold_item(per, 'r', spoon, 'handle', grip='pinch', lean=45)
    H0 = _hands0(per)['r']
    _arm_keys(per, 'r', f0); PO.key(per, ['Head', 'neck_01'], f0)
    s0 = f0 + 10; e0 = s0 + scoops * cyc; e1 = e0 + 12
    tipd = 0.105

    def at_bowl(u, up, fwd):                                            # spoon tip in the food, scraping toward him
        return bowl.matrix_world.translation + up * 0.045 + fwd * (0.02 - 0.04 * u)

    def place(f, tip, F, P, pole, w=1.0, start=None):
        """palm direction only (the wrist follows the forearm), then two passes that slide the hand until the
        spoon tip is on the target"""
        W = tip - up * 0.08 - fwd * 0.05
        for _ in range(3):
            Wk = start.lerp(W, w) if start is not None else W
            _put(per, 'r', f, wrist=Wk, P=P, pole=pole, w=w)
            bpy.context.view_layer.update()
            Mw = per.arm.matrix_world @ PO.pb(per, 'hand_prop_r').matrix
            st = spoon.matrix_world @ Vector((0, 0, 0.128))                 # spoon bowl
            W = W + (tip - st)
    for f in range(f0 + 1, e1 + 1):
        sc.frame_set(f); PO.upd()
        fwd, sd, up, S, L = _fr(per, 'r'); hc, hr = _hd(per)
        mouth = hc + fwd * hr * 1.02 - up * hr * 0.38
        Fm = None; Pm = -sd * 0.9 + up * 0.15 + fwd * 0.1          # at the mouth: fingers point back-in
        Fb = None; Pb = -sd * 0.8 - up * 0.35          # in the bowl: fingers forward-down
        pole = S + sd * 0.3 - up * 0.55 - fwd * 0.05
        if f <= s0:
            t = ss(0, 1, (f - f0) / (s0 - f0))
            place(f, at_bowl(0, up, fwd) + up * 0.08, Fb, Pb, pole, w=t, start=H0)
            continue
        if f > e0:
            place(f, at_bowl(0, up, fwd) + up * 0.06, Fb, Pb, pole)
            continue
        u = ((f - s0) % cyc) / cyc
        if u < 0.22:                                                    # down into the food, scoop
            k = ss(0, 1, u / 0.22); tip = (at_bowl(0, up, fwd) + up * 0.07).lerp(at_bowl(k, up, fwd), k); F = Fb; P = Pb
        elif u < 0.55:                                                  # up to the mouth in an arc
            k = ss(0, 1, (u - 0.22) / 0.33)
            a = at_bowl(1, up, fwd); tip = _bez(a, a + up * 0.22 + fwd * 0.04, mouth, k)
            F = None; P = Pb.lerp(Pm, k)
        elif u < 0.72:                                                  # in the mouth
            tip = mouth; F = Fm; P = Pm
        else:                                                           # back down
            k = ss(0, 1, (u - 0.72) / 0.28)
            tip = _bez(mouth, mouth - up * 0.12 + fwd * 0.06, at_bowl(0, up, fwd) + up * 0.07, k)
            F = None; P = Pm.lerp(Pb, k)
        place(f, tip, F, P, pole)
    for k in range(scoops):                                             # head + face per scoop
        b = s0 + k * cyc
        PO.setr(per, 'Head', x=14, frame=b + int(cyc * 0.15)); PO.setr(per, 'neck_01', x=6, frame=b + int(cyc * 0.15))
        PO.setr(per, 'Head', x=4, frame=b + int(cyc * 0.52)); PO.setr(per, 'neck_01', x=3, frame=b + int(cyc * 0.52))
        expr(per, b + int(cyc * 0.42), mouth='O'); expr(per, b + int(cyc * 0.62), mouth='talk_m')
        for j, mm in enumerate(('soft', 'talk_m', 'soft', 'talk_m')):
            expr(per, b + int(cyc * 0.75) + j * 3, mouth=mm)
    PO.setr(per, 'Head', x=6, frame=e1); PO.setr(per, 'neck_01', x=3, frame=e1)
    expr(per, f0, 'soft'); expr(per, e0 + 2, 'joy')


def read_book(per, f0, f1, book, turn_at=None):
    """reading: the open book is held in front of the chest with both hands on its outer edges (thumbs on the
    pages), head bowed, eyes running along the lines, one page turn with the right hand, a smile at a good bit"""
    sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    fwd, sdl, up, Sl, L = _fr(per, 'l'); Sr = per.arm.matrix_world @ PO.pb(per, 'upperarm_r').head
    c = (Sl + Sr) * 0.5 + fwd * 0.62 * L - up * 0.52 * L
    M3 = per.arm.matrix_world.to_3x3().normalized() @ Matrix.Rotation(math.pi, 3, 'Z') @ Matrix.Rotation(math.radians(-28), 3, 'X')
    from people import bone_child
    bone_child(book, per.arm, 'spine_03', Matrix.Translation(c) @ M3.to_4x4())
    bpy.context.view_layer.update()
    _arm_keys(per, 'l', f0); _arm_keys(per, 'r', f0)
    turn_at = turn_at if turn_at is not None else (f0 + f1) // 2
    r1 = f0 + 12
    H0 = _hands0(per)
    for f in range(f0 + 1, f1 + 1):
        sc.frame_set(f); PO.upd()
        Mb = book.matrix_world.to_3x3().normalized(); cb = book.matrix_world.translation
        Xb, Yb, Zb = Mb.col[0], Mb.col[1], Mb.col[2]                     # Xb = his right, Yb = away from him, Zb = book up
        for s, sx in (('l', 1), ('r', -1)):
            fwd, sd, up, S, L = _fr(per, s)
            out = -Xb * sx
            edge = cb + out * 0.145 - Yb * 0.035 - Zb * 0.03
            W = edge + out * 0.03 + Yb * 0.01 - Zb * 0.035
            F = Yb * 0.75 - out * 0.45 + Zb * 0.25; P = -out
            if s == 'r' and turn_at <= f <= turn_at + 16:                # page turn: sweep over the pages and back
                k = (f - turn_at) / 16.0; a = math.sin(math.pi * k)
                W = W.lerp(cb - Yb * 0.05 + Zb * 0.02, a * 0.85) + Zb * 0.04 * a
                F = F.lerp(-Xb * 0.6 + Zb * 0.4 + Yb * 0.2, a); P = P.lerp(-Yb, a)
            w = ss(f0, r1, f)
            _put(per, s, f, wrist=H0[s].lerp(W, w), F=F, P=P, pole=S + sd * 0.25 - up * 0.55 - fwd * 0.05, w=w)
    PO.key(per, ['Head', 'neck_01'], f0)
    PO.setr(per, 'Head', x=16, frame=r1); PO.setr(per, 'neck_01', x=8, frame=r1)
    PO.setr(per, 'Head', x=16, frame=f1); PO.setr(per, 'neck_01', x=8, frame=f1)
    for s in ('l', 'r'):
        PO.grip(per, s, 'pinch', frame=r1, amount=0.7)
    f = r1 + 2                                                          # eyes read along the lines
    while f < f1 - 10:
        gaze(per, f, -7, -2); gaze(per, f + 14, 7, -3); f += 17
    gaze(per, f1, 0, 0)
    expr(per, f0, 'soft'); expr(per, turn_at + 20, 'smile'); expr(per, turn_at + 34, 'soft')
    blinks(per, f0, f1, 7, every=(40, 70))


def type_laptop(per, f0, f1, laptop, pause=True):
    """typing (seated): both hands on the keyboard, fingers tap in an uneven rhythm, wrists bob a touch,
    eyes on the screen; a short pause to think halfway, then a happy last 'enter' with the right hand"""
    sc = bpy.context.scene; rnd = random.Random(11)
    mid = (f0 + f1) // 2; p0, p1 = mid - 8, mid + 10
    ent = f1 - 12
    _arm_keys(per, 'l', f0); _arm_keys(per, 'r', f0)
    sc.frame_set(f0); PO.upd()
    H0 = _hands0(per)
    for f in range(f0 + 1, f1 + 1):
        sc.frame_set(f); PO.upd()
        kb = laptop.matrix_world @ Vector((0, 0.02, 0.018))
        for s, sx in (('l', 1), ('r', -1)):
            fwd, sd, up, S, L = _fr(per, s); hs = _hsc(per, s)
            W = kb + sd * 0.07 - fwd * 0.07 * hs + up * 0.03
            lift = math.sin(math.pi * (f - p0) / (p1 - p0)) if (pause and p0 <= f <= p1) else 0.0
            W = W + up * (0.004 * math.sin(f * 1.7 + sx) + 0.05 * lift) - fwd * 0.03 * lift
            F = fwd * 0.92 - up * 0.32 - sd * 0.12; P = -up
            if s == 'r' and ent - 6 <= f <= ent + 8:                     # big happy ENTER
                a = math.sin(math.pi * (f - (ent - 6)) / 14)
                W = W + up * 0.09 * a + sd * 0.03 * a
            w = ss(f0, f0 + 10, f)
            _put(per, s, f, wrist=H0[s].lerp(W, w), F=F, P=P, pole=S + sd * 0.25 - up * 0.5 - fwd * 0.15, w=w)
    for s in ('l', 'r'):                                                # finger taps
        for f in range(f0 + 10, f1, 2):
            typing = not (pause and p0 - 2 <= f <= p1 + 2)
            for fn in ('index', 'middle', 'ring', 'pinky'):
                v = 26 + (22 if typing and rnd.random() < 0.3 else 0)
                PO.setr(per, f'{fn}_01_{s}', x=v, frame=f); PO.setr(per, f'{fn}_02_{s}', x=v * 0.8, frame=f)
            PO.setr(per, 'thumb_01_' + s, x=15, frame=f)
    PO.key(per, ['Head', 'neck_01'], f0)
    PO.setr(per, 'Head', x=10, frame=f0 + 8); PO.setr(per, 'Head', x=10, frame=p0)
    PO.setr(per, 'Head', x=-6, z=5, frame=mid); PO.setr(per, 'Head', x=10, z=0, frame=p1 + 4); PO.setr(per, 'Head', x=10, frame=f1)
    gaze(per, f0 + 6, 0, -4); gaze(per, mid - 4, 8, 6); gaze(per, p1 + 2, 0, -4)
    expr(per, f0, 'soft'); expr(per, mid - 4, eyes='open', mouth='flat'); expr(per, p1 + 2, 'soft'); expr(per, ent, 'grin')
    blinks(per, f0, f1, 9)


def brush_teeth(per, f0, brush, side='r', scrub=44):
    """brush teeth: the brush comes up in front, bristles go in at the corner of the mouth (big toothy grin),
    quick side-to-side scrubs that slowly travel across, the head bobs a little with it, then back down"""
    sc = bpy.context.scene; sx = 1 if side == 'l' else -1
    r1 = f0 + 12; s1 = r1 + scrub; e1 = s1 + 12
    hold_item(per, side, brush, 'handle', grip='pinch')
    sc.frame_set(f0); PO.upd()
    H0 = _hands0(per)[side]
    _arm_keys(per, side, f0); PO.key(per, ['Head', 'neck_01'], f0)
    tipd = 0.142
    for f in range(f0 + 1, e1 + 1):
        sc.frame_set(f); PO.upd()
        fwd, sd, up, S, L = _fr(per, side); hc, hr = _hd(per)
        mouth = hc + fwd * hr * 1.03 - up * hr * 0.36
        T = (-sd * 0.55 - fwd * 0.8 + up * 0.08).normalized(); P = -fwd * 0.3 + up * 0.9
        u = (f - r1) / max(1, scrub)
        travel = sd * hr * 0.22 * math.cos(math.pi * min(1, max(0, u)))      # works its way across the teeth
        scr = sd * 0.016 * math.sin(2 * math.pi * (f - r1) / 5.0) if r1 < f < s1 else Vector()
        tip = mouth + fwd * 0.004 + travel + scr
        Wend = _wrist_for(per, side, tip - T * tipd, T=T, P=P)
        Mid = S + fwd * 0.42 * L - up * 0.35 * L
        pole = S + sd * 0.25 - up * 0.55 + fwd * 0.1
        if f <= r1:
            t = ss(0, 1, (f - f0) / (r1 - f0)); _put(per, side, f, wrist=_bez(H0, Mid, Wend, t), T=T, pole=pole, w=ss(0.2, 0.85, t))
        elif f <= s1:
            _put(per, side, f, wrist=Wend, T=T, pole=pole)
        else:
            t = ss(0, 1, (f - s1) / (e1 - s1)); _put(per, side, f, wrist=_bez(Wend, Mid, H0, t), T=T, pole=pole, w=1 - ss(0.15, 0.8, t))
    for f in range(r1, s1, 5):                                          # head bobs against the scrubbing a little
        PO.setr(per, 'Head', y=sx * 2.5, x=4, frame=f); PO.setr(per, 'Head', y=-sx * 1.5, x=4, frame=f + 2)
    PO.setr(per, 'Head', x=0, y=0, frame=e1)
    expr(per, f0, 'soft'); expr(per, r1 - 2, eyes='open', mouth='grin'); expr(per, r1 + 16, eyes='sleepy', mouth='grin')
    expr(per, s1 + 2, 'smile')
    rest(per, e1 + 4, ['upperarm_' + side, 'lowerarm_' + side, 'hand_' + side])


def stir_pot(per, f0, f1, pot, spoon, r=0.11, side='r'):
    """stirring a pot on the counter: wooden spoon held thumb-up, the spoon end circles inside the pot, the body
    sways with it a little, the free hand rests on the counter beside the pot, a happy sniff halfway"""
    sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    hold_item(per, side, spoon, 'stir')
    sc.frame_set(f0); PO.upd()
    H0 = _hands0(per)
    _arm_keys(per, 'l', f0); _arm_keys(per, 'r', f0)
    bpy.context.view_layer.update()
    pc = pot.matrix_world.translation + Vector((0, 0, r * 0.75)); ztop = pot.matrix_world.translation.z
    period = 22.0; spd = 0.17
    for f in range(f0 + 1, f1 + 1):
        sc.frame_set(f); PO.upd()
        fwd, sd, up, S, L = _fr(per, side)
        a = 2 * math.pi * (f - f0) / period
        e = ss(f0, f0 + 14, f)
        tip = pc + (sd * math.cos(a) + fwd * math.sin(a)) * 0.035 * e - fwd * 0.02
        T = up; F = -sd * 0.75 + fwd * 0.45
        W = _wrist_for(per, side, tip + up * spd, F=F, T=T)
        w = ss(f0, f0 + 12, f)
        _put(per, side, f, wrist=H0[side].lerp(W, w), F=F, T=T, pole=S + sd * 0.35 - up * 0.45 - fwd * 0.05, w=w)
        fo, so, uo, So, Lo = _fr(per, o)                                # other hand: flat on the counter
        Wo = Vector((pc.x, pc.y, ztop)) + so * (r + 0.13) - fo * 0.2 + uo * 0.06
        _put(per, o, f, wrist=H0[o].lerp(Wo, w), F=fo * 0.9 - so * 0.3, P=-uo, pole=So + so * 0.35 - uo * 0.5, w=w)
        if f % 2 == 0:
            PO.setr(per, 'spine_02', z=2.0 * math.sin(a) * e, frame=f)
    PO.grip(per, o, 'flat', frame=f0 + 12)
    PO.key(per, ['Head', 'neck_01', 'spine_01'], f0)
    PO.setr(per, 'spine_01', x=7, frame=f0 + 12); PO.setr(per, 'spine_01', x=7, frame=f1)
    PO.setr(per, 'Head', x=20, frame=f0 + 12); PO.setr(per, 'neck_01', x=8, frame=f0 + 12)
    m = (f0 + f1) // 2
    PO.setr(per, 'Head', x=20, frame=m - 6); PO.setr(per, 'Head', x=4, frame=m + 2)          # sniff: head comes up
    PO.setr(per, 'Head', x=4, frame=m + 14); PO.setr(per, 'Head', x=20, frame=m + 24); PO.setr(per, 'Head', x=20, frame=f1)
    expr(per, f0, 'soft'); expr(per, m, 'eyes_closed'); expr(per, m + 10, 'joy'); expr(per, m + 24, 'smile')


def carry_box(per, f0, f1, path, box, w=0.42, d=0.3, h=0.3):
    """walk carrying a big box in front of the belly: hands flat on its sides (low half), elbows bent, the upper
    body leans back against the weight, the box moves with the chest"""
    walk(per, f0, f1, path, amp=12, arms=0.0)
    sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    fwd, sdl, up, Sl, L = _fr(per, 'l'); Sr = per.arm.matrix_world @ PO.pb(per, 'upperarm_r').head
    c = (Sl + Sr) * 0.5 + fwd * (0.1 + d / 2 + 0.06) - up * (0.62 * L)
    M3 = per.arm.matrix_world.to_3x3().normalized()
    from people import bone_child
    bone_child(box, per.arm, 'spine_03', Matrix.Translation(c - up * h / 2) @ M3.to_4x4())
    for f in range(f0, f1 + 9):
        PO.setr(per, 'spine_01', x=-3, frame=f); PO.setr(per, 'spine_02', x=-4, frame=f)
    for f in range(f0, f1 + 9):
        sc.frame_set(f); PO.upd()
        Mb = box.matrix_world.to_3x3().normalized(); cb = box.matrix_world.translation + Mb.col[2] * (h * 0.4)
        for s, sx in (('l', 1), ('r', -1)):
            fwd, sd, up, S, L = _fr(per, s)
            out = Mb.col[0] * sx
            W = cb + out * (w / 2 + 0.03) + fwd * 0.02
            _put(per, s, f, wrist=W, F=fwd * 0.7 - up * 0.55 - out * 0.15, P=-out, pole=S + sd * 0.3 - up * 0.5 - fwd * 0.1)
    for s in ('l', 'r'):
        PO.grip(per, s, 'flat', frame=f0, amount=1.0)
    expr(per, f0, eyes='worried', mouth='flat'); expr(per, f1 - 6, 'smile')


def throw_catch(per, f0, ball, tosses=2, height=0.45, r=0.09):
    """toss a ball up with both hands and catch it: dip, push up, the ball flies (real arc), hands wait open,
    catch with a soft give; head and eyes follow the ball"""
    sc = bpy.context.scene
    air = max(10, int(round(FPS * 2 * math.sqrt(2 * height / 9.81))))
    cyc = 6 + 5 + air + 8
    e1 = f0 + 6 + tosses * cyc + 8
    sc.frame_set(f0); PO.upd()
    H0 = _hands0(per)
    _arm_keys(per, 'l', f0); _arm_keys(per, 'r', f0); PO.key(per, ['Head', 'neck_01'], f0)
    rel = {}
    for f in range(f0, e1 + 1):
        sc.frame_set(f); PO.upd()
        fwd, sdl, up, Sl, L = _fr(per, 'l'); Sr = per.arm.matrix_world @ PO.pb(per, 'upperarm_r').head
        Hp = (Sl + Sr) * 0.5 + fwd * 0.5 * L - up * 0.4 * L
        k = f - f0 - 6
        flying = False
        if k < 0:
            bc = Hp; wgt = ss(f0, f0 + 6, f)
        else:
            wgt = 1.0
            i, u = divmod(k, cyc)
            if i >= tosses:
                bc = Hp
            elif u < 6:                                                 # dip
                bc = Hp - up * 0.07 * ss(0, 1, u / 6.0)
            elif u < 11:                                                # push up, let go
                bc = Hp - up * 0.07 + up * 0.19 * ss(0, 1, (u - 6) / 5.0)
                if u == 10:
                    rel[i] = bc.copy()
            elif u < 11 + air:                                          # flight
                flying = True
                p0 = rel.get(i, Hp + up * 0.12); p1 = Hp + up * 0.05
                t = (u - 11 + 1) / (air + 1)
                bc = p0.lerp(p1, t) + up * (4 * height * t * (1 - t))
            else:                                                       # catch, give, come back
                t = (u - 11 - air) / 8.0
                bc = Hp + up * 0.05 - up * 0.08 * math.sin(math.pi * min(1, t * 1.3))
        ball.location = bc; ball.keyframe_insert('location', frame=f)
        ball.rotation_euler = (0.25 * f, 0.1 * f, 0); ball.keyframe_insert('rotation_euler', frame=f)
        hc_ = Hp + up * 0.1 if flying else bc
        for s in ('l', 'r'):
            fw, sd, upv, S, Ls = _fr(per, s)
            g = r + 0.036 + (0.05 if flying else 0.0)        # Dec 12: 3.0 cm: hands 3.6-3.8 cm into the ball (limit 3.5)
            W = H0[s].lerp(hc_ + sd * g - upv * 0.05 - fw * 0.03, wgt)
            _put(per, s, f, wrist=W, F=fw * 0.55 + upv * 0.45 - sd * 0.25, P=-sd * 0.85 + upv * 0.4,
                 pole=S + sd * 0.25 - upv * 0.55 - fw * 0.05, w=wgt)
        hc, hr = _hd(per)
        dv = bc - hc; pitch = math.degrees(math.atan2(dv.z, max(0.15, dv.xy.length)))
        PO.setr(per, 'Head', x=-pitch * 0.55, frame=f); PO.setr(per, 'neck_01', x=-pitch * 0.25, frame=f)
    for s in ('l', 'r'):
        PO.grip(per, s, 'cup', frame=f0 + 6, amount=0.6)
    expr(per, f0, 'grin')
    for i in range(tosses):
        b = f0 + 6 + i * cyc
        expr(per, b + 11 + air // 2, eyes='open', mouth='O'); expr(per, b + 11 + air + 1, 'laugh_closed')
    expr(per, e1 - 2, 'grin')
    rest(per, e1 + 12, ARM_BONES)


def dance(per, f0, f1, bpm=112):
    """happy little dance: knees bounce on every beat, hips sway, shoulders bob; first half the fists pump in front
    of the chest (alternating), second half both hands go up and sway side to side; head bobs with the beat"""
    sc = bpy.context.scene; beat = FPS * 60.0 / bpm
    base = per.arm.location.copy(); mid = (f0 + f1) // 2
    sc.frame_set(f0); PO.upd()
    side_x = per.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))
    H0 = _hands0(per)
    _arm_keys(per, 'l', f0); _arm_keys(per, 'r', f0)
    rest(per, f0, LEG_BONES + SPINE)
    for f in range(f0, f1 + 1):
        t = (f - f0) / beat; ph = 2 * math.pi * t
        e = ss(f0, f0 + 8, f) * (1 - ss(f1 - 8, f1, f))
        k = 0.5 + 0.5 * math.cos(ph)                                    # 1 = down on the beat
        _crouch(per, f, base + side_x * 0.025 * math.sin(ph / 2) * e, (8 + 16 * k) * e, (14 + 30 * k) * e)
        PO.setr(per, 'pelvis', z=7 * math.sin(ph / 2) * e, y=3 * math.sin(ph / 2) * e, frame=f)
        PO.setr(per, 'spine_02', z=-4 * math.sin(ph / 2) * e, y=-2 * math.sin(ph / 2) * e, frame=f)
        PO.setr(per, 'Head', x=(6 * k - 2) * e, z=4 * math.sin(ph / 2) * e, frame=f)
        sc.frame_set(f); PO.upd()
        hi = ss(mid - 6, mid + 6, f)                                     # 0 = pumps, 1 = hands up
        for s in ('l', 'r'):
            fwd, sd, up, S, L = _fr(per, s)
            pump = 0.5 + 0.5 * math.sin(ph / 2 + (0 if s == 'l' else math.pi))
            A = S + fwd * 0.38 * L - up * 0.42 * L + sd * 0.12 * L + up * 0.26 * L * pump
            B = S + up * 0.72 * L + sd * 0.28 * L + fwd * 0.12 * L + side_x * 0.12 * L * math.sin(ph / 2)
            W = H0[s].lerp(A.lerp(B, hi), e)
            FA, PA = fwd * 0.6 + up * 0.6, -sd
            FB, PB = up * 0.9 + fwd * 0.2, fwd * 0.9
            _put(per, s, f, wrist=W, F=FA.lerp(FB, hi), P=PA.lerp(PB, hi), w=e,
                 pole=S + sd * 0.5 - up * (0.5 - 0.4 * hi) + fwd * 0.1)
    for s in ('l', 'r'):
        PO.curl(per, s, 0.85, 0.5, frame=f0 + 8); PO.curl(per, s, 0.85, 0.5, frame=mid - 6)
        PO.curl(per, s, 0.05, 0.0, frame=mid + 4); PO.curl(per, s, 0.05, 0.0, frame=f1 - 8); PO.curl(per, s, 0.34, 0.25, frame=f1)
    ground_lock(per, f0, f1)
    expr(per, f0, 'grin'); expr(per, f0 + 20, 'laugh_closed'); expr(per, mid, 'joy'); expr(per, mid + 20, 'laugh')
    expr(per, f1, 'grin')


def cheer(per, f0, side='r', pumps=2):
    """'YES!': fist shoots up overhead, two quick pumps down to the shoulder and up, a last big pull down to the
    hip with a knee dip, the other fist clenches at the side; big grin into a laugh"""
    sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    up_f = f0 + 10; pk = 11; pull = up_f + pumps * pk; e1 = pull + 8 + 10 + 12
    base = per.arm.location.copy()
    sc.frame_set(f0); PO.upd()
    H0 = _hands0(per)
    _arm_keys(per, side, f0); _arm_keys(per, o, f0)
    rest(per, f0, LEG_BONES); _root_key(per, f0, loc=base)
    for f in range(f0 + 1, e1 + 1):
        sc.frame_set(f); PO.upd()
        fwd, sd, up, S, L = _fr(per, side)
        Top = S + up * 0.8 * L + sd * 0.12 * L + fwd * 0.1 * L
        Sh = S + up * 0.08 * L + sd * 0.25 * L + fwd * 0.18 * L
        Hip = S - up * 0.5 * L + sd * 0.18 * L + fwd * 0.3 * L
        if f <= up_f:
            W = _bez(H0[side], S + fwd * 0.4 * L - up * 0.2 * L, Top, ss(0, 1, (f - f0) / (up_f - f0)))
        elif f <= pull:
            u = ((f - up_f) % pk) / pk
            W = Top.lerp(Sh, 0.5 - 0.5 * math.cos(2 * math.pi * u))         # smooth at both turn points
        elif f <= pull + 8:
            W = _bez(Top, Sh + up * 0.1 * L, Hip, ss(0, 1, (f - pull) / 8.0))
        elif f <= pull + 16:
            W = Hip
        else:
            W = Hip.lerp(H0[side], ss(0, 1, (f - pull - 16) / 12.0))
        F = (up * 0.7 + fwd * 0.4) if f <= pull + 3 else (fwd * 0.8 + up * 0.3)
        _put(per, side, f, wrist=W, F=F, P=-sd, pole=S + sd * 0.5 - up * 0.3, w=ss(f0, f0 + 9, f) * (1 - ss(pull + 18, e1, f)))
        fo, so, uo, So, Lo = _fr(per, o)
        Wo = So - uo * 0.6 * Lo + so * 0.14 * Lo + fo * 0.25 * Lo
        a = ss(f0, f0 + 8, f) * (1 - ss(pull + 16, e1, f))
        _put(per, o, f, wrist=H0[o].lerp(Wo, a), F=fo * 0.8 - uo * 0.3, P=-so, pole=So + so * 0.3 - uo * 0.5 - fo * 0.2, w=a)
    for s in (side, o):
        PO.curl(per, s, 1.0, 0.7, frame=f0 + 6); PO.curl(per, s, 1.0, 0.7, frame=pull + 16); PO.curl(per, s, 0.34, 0.25, frame=e1)
    for f, th, ca in ((pull, 0, 0), (pull + 6, 22, 40), (pull + 14, 18, 32), (pull + 22, 0, 0)):
        _crouch(per, f, base, th, ca)
    PO.key(per, ['spine_02', 'Head'], f0)
    PO.setr(per, 'spine_02', x=-5, frame=up_f); PO.setr(per, 'spine_02', x=9, frame=pull + 6); PO.setr(per, 'spine_02', x=0, frame=e1)
    PO.setr(per, 'Head', x=-8, frame=up_f); PO.setr(per, 'Head', x=6, frame=pull + 6); PO.setr(per, 'Head', x=0, frame=e1)
    ground_lock(per, f0, e1)
    expr(per, f0, 'grin'); expr(per, up_f, 'laugh'); expr(per, pull + 4, 'laugh_closed'); expr(per, e1, 'grin')


def facepalm(per, f0, hold=26, side='r'):
    """facepalm: the hand comes up in front and the palm lands on the forehead / eyes as the head drops into it,
    a slow 'no no' shake while holding, shoulders sag with a sigh, then the hand slides off"""
    sc = bpy.context.scene
    r1 = f0 + 10; h1 = r1 + hold; e1 = h1 + 12
    sc.frame_set(f0); PO.upd()
    H0 = _hands0(per)[side]
    _arm_keys(per, side, f0); PO.key(per, ['Head', 'neck_01', 'clavicle_l', 'clavicle_r', 'spine_02'], f0)
    PO.setr(per, 'Head', x=13, frame=r1 + 1); PO.setr(per, 'neck_01', x=7, frame=r1 + 1)
    for k, f in enumerate(range(r1 + 4, h1 - 4, 8)):
        PO.setr(per, 'Head', x=13, y=(5 if k % 2 == 0 else -5), frame=f)
    PO.setr(per, 'Head', x=13, y=0, frame=h1); PO.setr(per, 'neck_01', x=7, frame=h1)
    PO.setr(per, 'Head', x=0, y=0, frame=e1 + 3); PO.setr(per, 'neck_01', x=0, frame=e1 + 3)
    for s in ('l', 'r'):
        PO.setr(per, 'clavicle_' + s, x=-4, frame=r1 + 6); PO.setr(per, 'clavicle_' + s, x=-4, frame=h1)
    PO.setr(per, 'spine_02', x=6, frame=r1 + 4); PO.setr(per, 'spine_02', x=6, frame=h1); PO.setr(per, 'spine_02', x=0, frame=e1)
    for f in range(f0 + 1, e1 + 1):
        sc.frame_set(f); PO.upd()
        fwd, sd, up, S, L = _fr(per, side); hc, hr = _hd(per); hs = _hsc(per, side)
        Mh = (per.arm.matrix_world @ PO.pb(per, 'Head').matrix).to_3x3().normalized()
        hu = (Mh @ Vector((0, 1, 0))).normalized()
        hf = (fwd - hu * fwd.dot(hu)).normalized()                       # face forward of the (dropped) head
        face = hc + hf * hr * 0.9 + hu * hr * 1.45                    # palm on the forehead (Head bone starts at the jaw)
        F = hu * 0.85 - sd * 0.35; P = -hf
        Fq, Tq, Pq = _basis(side, F=F, P=P)
        Wend = face - Fq * 0.05 * hs - Pq * 0.02 * hs
        Mid = S + fwd * 0.45 * L - up * 0.25 * L
        pole = S + sd * 0.15 - up * 0.6 + fwd * 0.15
        if f <= r1:
            t = ss(0, 1, (f - f0) / (r1 - f0)); _put(per, side, f, wrist=_bez(H0, Mid, Wend, t), F=F, P=P, pole=pole, w=ss(0.3, 0.9, t))
        elif f <= h1:
            _put(per, side, f, wrist=Wend, F=F, P=P, pole=pole)
        else:
            t = ss(0, 1, (f - h1) / (e1 - h1))
            pole_d = S + sd * 0.15 - up * 0.6 + fwd * (0.15 - 0.4 * t)      # Dec 11: lowering, the elbow swings down + back
            _put(per, side, f, wrist=_bez(Wend - hu * 0.04, Mid, H0, t), F=F, P=P, pole=pole_d, w=1 - ss(0.1, 0.7, t))   # (forward pole: 19 deg backwards)
    PO.curl(per, side, 0.3, 0.2, frame=f0); PO.curl(per, side, 0.12, 0.1, frame=r1); PO.curl(per, side, 0.12, 0.1, frame=h1); PO.curl(per, side, 0.34, 0.25, frame=e1)
    expr(per, f0, eyes='worried', mouth='flat'); expr(per, r1, eyes='blink', mouth='frown'); expr(per, h1 + 2, eyes='sad', mouth='flat')
    expr(per, e1 + 6, 'soft')


def think_scratch(per, f0, side='r', scratches=5):
    """'hmm...': the hand comes up and the fingertips scratch the side of the head, head tilts the other way, eyes
    roll up; then an idea - eyes pop, the hand comes forward and the index finger goes up for a beat, a grin"""
    sc = bpy.context.scene; sx = 1 if side == 'l' else -1
    r1 = f0 + 11; s1 = r1 + scratches * 5; i0 = s1 + 4; i1 = i0 + 18; e1 = i1 + 12
    sc.frame_set(f0); PO.upd()
    H0 = _hands0(per)[side]
    _arm_keys(per, side, f0); PO.key(per, ['Head', 'neck_01'], f0)
    for f in range(f0 + 1, e1 + 1):
        sc.frame_set(f); PO.upd()
        fwd, sd, up, S, L = _fr(per, side); hc, hr = _hd(per); hs = _hsc(per, side)
        spot = hc + sd * hr * 0.9 + up * hr * 0.55 - fwd * hr * 0.1
        scr = up * 0.013 * math.sin(2 * math.pi * (f - r1) / 5.0) if r1 < f <= s1 else Vector()
        F = (hc + up * hr * 0.25 - spot).normalized() + up * 0.35; P = -up * 0.4 - sd * 0.6 - fwd * 0.2
        Fq, Tq, Pq = _basis(side, F=F, P=P)
        Wsc = spot + scr - Fq * 0.115 * hs
        Idea = S + fwd * 0.35 * L + up * 0.05 * L + sd * 0.15 * L         # index up beside the face
        Mid = S + fwd * 0.4 * L - up * 0.3 * L
        pole = S + sd * 0.5 - up * 0.35
        if f <= r1:
            t = ss(0, 1, (f - f0) / (r1 - f0)); _put(per, side, f, wrist=_bez(H0, Mid, Wsc, t), F=F, P=P, pole=pole, w=ss(0.3, 0.9, t))
        elif f <= s1:
            _put(per, side, f, wrist=Wsc, F=F, P=P, pole=pole)
        elif f <= i0:
            t = ss(0, 1, (f - s1) / (i0 - s1)); _put(per, side, f, wrist=Wsc.lerp(Idea, t), F=Fq.lerp(up, t), P=Pq.lerp(fwd, t), pole=pole)
        elif f <= i1:
            bob = up * 0.02 * math.sin(math.pi * min(1, (f - i0) / 5.0))
            _put(per, side, f, wrist=Idea + bob, F=up, P=fwd * 0.8 - sd * 0.2, pole=pole)
        else:
            t = ss(0, 1, (f - i1) / (e1 - i1)); _put(per, side, f, wrist=_bez(Idea, Mid, H0, t), F=up, P=fwd, pole=pole, w=1 - ss(0.1, 0.7, t))
    for f in range(r1, s1, 5):                                          # fingertips work
        PO.curl(per, side, 0.5, 0.3, frame=f); PO.curl(per, side, 0.25, 0.3, frame=f + 2)
    PO.curl(per, side, 0.3, 0.2, frame=f0)
    for fn in ('middle', 'ring', 'pinky'):                              # index up for the idea
        PO.setr(per, f'{fn}_01_{side}', x=82, frame=i0); PO.setr(per, f'{fn}_02_{side}', x=92, frame=i0)
        PO.setr(per, f'{fn}_01_{side}', x=82, frame=i1); PO.setr(per, f'{fn}_02_{side}', x=92, frame=i1)
    PO.setr(per, f'index_01_{side}', x=0, frame=i0); PO.setr(per, f'index_02_{side}', x=0, frame=i0)
    PO.setr(per, f'index_01_{side}', x=0, frame=i1); PO.setr(per, f'index_02_{side}', x=0, frame=i1)
    PO.setr(per, f'thumb_01_{side}', x=40, frame=i0); PO.setr(per, f'thumb_01_{side}', x=40, frame=i1)
    PO.curl(per, side, 0.34, 0.25, frame=e1)
    PO.setr(per, 'Head', z=-sx * 9, x=-4, frame=r1 + 2); PO.setr(per, 'Head', z=-sx * 9, x=-4, frame=s1)
    PO.setr(per, 'Head', z=0, x=-6, frame=i0 + 2); PO.setr(per, 'Head', z=0, x=0, frame=e1)
    gaze(per, r1, -6 * sx, 7); gaze(per, s1, 0, 0)
    expr(per, f0, eyes='open', mouth='flat'); expr(per, r1, eyes='worried', mouth='flat'); expr(per, i0, eyes='surprised', mouth='O')
    expr(per, i0 + 6, 'grin'); expr(per, e1, 'smile')


def sneak(per, f0, f1, path, look=True):
    """tiptoe sneak: small slow steps, body hunched forward, hands up in front like little paws, head turning to
    check left and right"""
    walk(per, f0, f1, path, amp=10, arms=0.0, speed=0.3)
    sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    H0l = {s: per.arm.matrix_world.inverted() @ v for s, v in _hands0(per).items()}
    for f in range(f0, f1 + 9):
        e = ss(f0, f0 + 10, f) * (1 - ss(f1, f1 + 8, f))
        PO.setr(per, 'spine_01', x=14 * e, frame=f); PO.setr(per, 'spine_02', x=8 * e, frame=f)
        PO.setr(per, 'neck_01', x=-10 * e, frame=f)
        if look:
            PO.setr(per, 'Head', y=24 * math.sin(2 * math.pi * (f - f0) / 50.0) * e, x=-4 * e, frame=f)
    for f in range(f0, f1 + 13):
        sc.frame_set(f); PO.upd()
        e = ss(f0, f0 + 10, f) * (1 - ss(f1 - 4, f1 + 12, f))
        for s, sx in (('l', 1), ('r', -1)):
            fwd, sd, up, S, L = _fr(per, s)
            W = S + fwd * 0.3 * L - up * 0.42 * L + sd * 0.06 * L + up * 0.012 * math.sin(f * 0.6 + sx)
            _put(per, s, f, wrist=(per.arm.matrix_world @ H0l[s]).lerp(W, e), F=fwd * 0.45 - up * 0.9, P=-fwd * 0.9 - up * 0.45,
                 pole=S + sd * 0.3 - up * 0.45 - fwd * 0.2, w=e)
    for s in ('l', 'r'):
        PO.curl(per, s, 0.55, 0.3, frame=f0 + 10); PO.curl(per, s, 0.55, 0.3, frame=f1)
    expr(per, f0, eyes='worried', mouth='flat'); expr(per, (f0 + f1) // 2, eyes='open', mouth='whistle'); expr(per, f1, 'grin')


def slip_fall(per, f0, back=0.18):
    """slip: a foot shoots forward, arms fly up, bump down onto the bottom (legs out), hands land behind on the floor;
    a stunned beat, then a laugh and a little head shake"""
    sc = bpy.context.scene
    sc.frame_set(f0); PO.upd()
    yaw = math.degrees(per.arm.rotation_euler.z)
    fwd0 = per.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))
    spot = per.arm.location.copy() - fwd0 * back; spot.z = 0
    H0 = _hands0(per)
    _arm_keys(per, 'l', f0); _arm_keys(per, 'r', f0)
    sit_floor(per, f0 + 2, spot, yaw=yaw, dur=12, style='legs')
    PO.setr(per, 'thigh_r', x=-10, frame=f0 + 2); PO.setr(per, 'thigh_r', x=55, frame=f0 + 6)    # the slipping foot
    PO.setr(per, 'spine_01', x=-24, frame=f0 + 8); PO.setr(per, 'spine_02', x=-8, frame=f0 + 8)
    PO.setr(per, 'spine_01', x=-14, frame=f0 + 16); PO.setr(per, 'spine_02', x=2, frame=f0 + 16)
    PO.setr(per, 'spine_01', x=-14, frame=f0 + 60); PO.setr(per, 'spine_02', x=2, frame=f0 + 60)
    land = f0 + 15
    for f in range(f0 + 1, f0 + 61):
        sc.frame_set(f); PO.upd()
        for s in ('l', 'r'):
            fw, sd, up, S, L = _fr(per, s)
            Fly = S + up * 0.55 * L + sd * 0.55 * L + fw * 0.2 * L
            hip = per.arm.matrix_world @ PO.pb(per, 'thigh_' + s).head
            Fl = Vector((hip.x, hip.y, 0.07)) - fw * 0.1 + sd * 0.1
            if f <= f0 + 7:
                W = _bez(H0[s], S + sd * 0.3 * L, Fly, ss(f0, f0 + 7, f))
            elif f <= land:
                W = Fly.lerp(Fl, ss(f0 + 7, land, f))
            else:
                W = Fl
            _put(per, s, f, wrist=W, P=-up, pole=S + sd * 0.4 - fw * 0.4, w=ss(f0 + 7, land, f))
    for s in ('l', 'r'):
        PO.curl(per, s, 0.05, 0.0, frame=f0 + 6); PO.curl(per, s, 0.15, 0.1, frame=land); PO.curl(per, s, 0.15, 0.1, frame=f0 + 60)
    PO.key(per, ['Head', 'neck_01'], f0)
    PO.setr(per, 'Head', x=-14, frame=f0 + 8); PO.setr(per, 'Head', x=8, frame=land + 1); PO.setr(per, 'Head', x=0, frame=land + 6)
    for k, f in enumerate(range(land + 24, land + 40, 5)):
        PO.setr(per, 'Head', y=(8 if k % 2 == 0 else -8), frame=f)
    PO.setr(per, 'Head', y=0, frame=land + 44)
    expr(per, f0, 'soft'); expr(per, f0 + 3, 'surprised'); expr(per, land + 2, eyes='surprised', mouth='flat')
    expr(per, land + 18, 'laugh_closed'); expr(per, land + 40, 'grin')


MOTIONS['H'] = ['phone_call', 'eat_spoon', 'read_book', 'type_laptop', 'brush_teeth', 'stir_pot', 'carry_box',
                'throw_catch', 'dance', 'cheer', 'facepalm', 'think_scratch', 'sneak', 'slip_fall']


# ============================================================ BATCH S: STAIRS + HOLDS (video 009, Dec 9)
# Beat-callable: fn(person(s), f0, f1, ...). Stair = rooms_v2 'stairs' room by default (stairs2 at x -0.9, y -1.75,
# 13 steps, rise 0.2, run 0.25, going up towards +Y). Pass stair=dict(x, y0, rise, run, n) for another stair.
STAIR_V2 = dict(x=-0.9, y0=-1.75, rise=0.2, run=0.25, n=13)


def stair_tread(j, down=False, stair=None):
    """(y of a good ankle spot, z of the tread top) for tread j; j < 0 = floor in front, j >= n = landing"""
    st = stair or STAIR_V2
    if j < 0:
        return st['y0'] - 0.22, 0.0
    if j >= st['n']:
        return st['y0'] + st['n'] * st['run'] + 0.15 + (j - st['n']) * 0.3, st['n'] * st['rise']
    return st['y0'] + j * st['run'] + (0.165 if down else 0.075), st['rise'] * (j + 1) + 0.0175


def climb_plan(j_l, j_r, n, first='r', down=False):
    """alternate feet, one tread per move: [(side, j_from, j_to), ...] (feed it to stair_climb)"""
    pl = []; pos = {'l': j_l, 'r': j_r}; side = first
    for _ in range(n):
        o = 'l' if side == 'r' else 'r'
        to = pos[o] - 1 if down else pos[o] + 1
        pl.append((side, pos[side], to)); pos[side] = to; side = o
    return pl


def leg_info(per):
    """(leg length, hip height, ankle height, half hip width) in world units (armature scale included)"""
    B = per.arm.data.bones; s = per.arm.scale.z
    L1 = (B['calf_l'].head_local - B['thigh_l'].head_local).length * s
    L2 = (B['foot_l'].head_local - B['calf_l'].head_local).length * s
    return L1 + L2, B['thigh_l'].head_local.z * s, B['foot_l'].head_local.z * s, abs(B['thigh_l'].head_local.x) * s


def flat_foot(per, side, f):
    """after a foot IK: turn the foot bone so the sole is level again (rest pitch)"""
    B = per.arm.data.bones['foot_' + side]
    rest = (per.arm.matrix_world.to_3x3() @ (B.tail_local - B.head_local)).normalized()
    want = math.asin(max(-1, min(1, rest.z)))
    pbn = PO.pb(per, 'foot_' + side)
    for _ in range(3):
        PO.upd()
        d = ((per.arm.matrix_world @ pbn.matrix).to_3x3() @ Vector((0, 1, 0))).normalized()
        err = math.asin(max(-1, min(1, d.z))) - want
        if abs(err) < 0.01:
            break
        pbn.rotation_euler.x += err
    pbn.keyframe_insert('rotation_euler', index=0, frame=f)


def stair_climb(per, f0, f1, plan=None, lane_x=None, up=True, lean=6.0, frames_per_step=20, t_off=0.0, arms=True,
                u_of_f=None, climb=None, stair=None):
    """walk up / down a stair, one foot per tread on an arc; hips follow the feet and never over-stretch a leg.
    plan = climb_plan(...) or climb=(j_l, j_r, n[, first]); lane_x = x of the walking line (default stair centre);
    u_of_f(f) -> move index (float) for any pace (stop, speed up); otherwise (f-f0)/frames_per_step + t_off.
    Returns the foot-landing frames (put creaks / steps on them)."""
    st = stair or STAIR_V2
    if plan is None:
        c = list(climb); plan = climb_plan(c[0], c[1], c[2], c[3] if len(c) > 3 else 'r', down=not up)
    lane_x = st['x'] if lane_x is None else lane_x
    sc_ = bpy.context.scene
    Lg, Hh, Ah, hx = leg_info(per)
    yaw = 180.0 if up else 0.0
    fw = Vector((0, 1, 0)) if up else Vector((0, -1, 0))
    rt = Vector((1, 0, 0)) if up else Vector((-1, 0, 0))
    pos = {}
    for side, j0, j1 in plan:
        pos.setdefault(side, j0)
    T = frames_per_step
    U = {f: (u_of_f(f) if u_of_f else (f - f0) / T + t_off) for f in range(f0, f1 + 1)}
    lands = []
    for i in range(len(plan)):
        hit = [f for f in range(f0, f1 + 1) if U[f] >= i + 1 and (f == f0 or U[f - 1] < i + 1)]
        if hit and hit[0] > f0:
            lands.append(hit[0])
    roots = []; feet_t = {}
    for f in range(f0, f1 + 1):
        u = U[f]; cur = {}
        for side in ('l', 'r'):
            jy, jz = stair_tread(pos[side], not up, st); cur[side] = (Vector((0, jy, jz)), 0.0)
        for i, (side, j0, j1) in enumerate(plan):
            k = u - i
            y0, z0 = stair_tread(j0, not up, st); y1, z1 = stair_tread(j1, not up, st)
            if k >= 1:
                cur[side] = (Vector((0, y1, z1)), 0.0)
            elif k > 0:
                lift = 0.09 * math.sin(math.pi * min(1, k * 1.15))
                cur[side] = (Vector((0, y0 + (y1 - y0) * ss(0.15, 1.0, k), z0 + (z1 - z0) * ss(0.0, 0.7, k) + lift)), k)
        ft = {}
        for side in ('l', 'r'):
            p, k = cur[side]; sx = -1 if side == 'l' else 1
            ft[side] = Vector((lane_x + rt.x * sx * hx * 1.05, p.y, p.z + Ah + 0.012))       # +12 mm: kid soles reach below the ankle height and sank into the treads
        feet_t[f] = ft
        pl, pr = ft['l'], ft['r']
        wl = 0.5 + 0.2 * math.tanh((pl.z - pr.z) / 0.12)          # weight drifts onto the higher foot
        hy = pl.y * wl + pr.y * (1 - wl) + fw.y * 0.03
        zlim = 9.0
        for p in (pl, pr):
            dh = abs(p.y - hy)
            zlim = min(zlim, p.z + math.sqrt(max((0.95 * Lg) ** 2 - dh * dh, 0.01)))
        roots.append([f, hy, zlim - Hh])

    def smooth(v, r=6, passes=2):
        for _ in range(passes):
            v = [sum(v[max(0, i - r):i + r + 1]) / len(v[max(0, i - r):i + r + 1]) for i in range(len(v))]
        return v
    zs = [r[2] for r in roots]; sm = smooth(zs)
    over = max(0.0, max(a - b for a, b in zip(sm, zs))); sm = [a - over for a in sm]
    hys = smooth([r[1] for r in roots], 4, 1)
    for (f, _, _), z, hy in zip(roots, sm, hys):
        sc_.frame_set(f)
        _root_key(per, f, loc=(lane_x, hy, z), yaw=yaw)
        PO.setr(per, 'spine_01', x=lean, frame=f); PO.setr(per, 'pelvis', x=0, frame=f)
        PO.upd()
        for side in ('l', 'r'):
            hip = per.arm.matrix_world @ PO.pb(per, 'thigh_' + side).head
            PO.foot_to(per, side, feet_t[f][side], pole_world=hip + fw * 0.8 + Vector((0, 0, -0.2)), frame=f)
            flat_foot(per, side, f)
        if arms:
            ph = U[f] * math.pi
            for side, sgn in (('l', 1), ('r', -1)):
                PO.setr(per, 'upperarm_' + side, x=3 + 10 * sgn * math.sin(ph), frame=f)
                PO.setr(per, 'lowerarm_' + side, x=18 + 6 * max(0, sgn * math.sin(ph)), frame=f)
    return lands


def carry_asleep_shoulder(adult, kid, f0, f1, shift=(0.1, 0.08, 0.06), turn=-40.0, legs=(58, 30, 104), breath=70.0):
    """child asleep against the adult's chest, cheek on his RIGHT shoulder, face turned out (reads from behind / the
    right, tinyplanetlab 'carried to bed'). Legs wrap round his waist. Call AFTER the adult's walk / stair_climb.
    shift = (right, forward, up) metres from carry()'s seat; turn = head turn (deg, -40 faces out to his right)."""
    PO.rest_head(kid)                                  # bug guard: a sleeping cheek may tilt 30 deg, not 15
    carry(adult, kid, f0, f1, cradle=False, look_down=False)
    bpy.context.scene.frame_set(f0); PO.upd()
    A3 = adult.arm.matrix_world.to_3x3(); rgt = A3 @ Vector((-1, 0, 0)); fwd = A3 @ Vector((0, -1, 0))
    kid.arm.matrix_world = Matrix.Translation(rgt * shift[0] + fwd * shift[1] + Vector((0, 0, shift[2]))) @ kid.arm.matrix_world
    th, tz, cx = legs
    for f in range(f0, f1 + 1):
        br = math.sin(f * 2 * math.pi / breath)
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'thigh_' + s, x=th, y=0, z=sx * tz, frame=f); PO.setr(kid, 'calf_' + s, x=cx, frame=f)
        PO.setr(kid, 'spine_01', x=10 + br, frame=f); PO.setr(kid, 'spine_02', x=6, frame=f)
        PO.setr(kid, 'neck_01', x=6, z=turn * 0.4, frame=f); PO.setr(kid, 'Head', x=6, y=-turn * 0.35, z=turn * 0.6, frame=f)
        PO.setr(adult, 'neck_01', x=2, z=-6, frame=f); PO.setr(adult, 'Head', x=4, z=-10, y=-4, frame=f)
    # Dec 11: measured seat: she sat ~10 cm too low (calves + thigh through his waist / hip). Lift her (and a touch
    # forward) until her legs clear him, checked with the scan's own inside test on a few frames of the carry.
    legs_ = ('thigh_l', 'thigh_r', 'calf_l', 'calf_r')
    chk = sorted(set([f0, (f0 + f1) // 2, f1]))
    bpy.context.scene.frame_set(f0); PO.upd()
    A3 = adult.arm.matrix_world.to_3x3(); fwd = A3 @ Vector((0, -1, 0))
    M0 = kid.arm.matrix_world.copy(); best = None

    def _try(dz, fo, up_):
        kid.arm.matrix_world = Matrix.Translation(Vector((0, 0, up_)) + fwd * fo) @ M0; PO.upd()
        for ff in chk:
            for s, sx in (('l', 1), ('r', -1)):
                PO.setr(kid, 'thigh_' + s, x=th, y=0, z=sx * (tz + dz), frame=ff)
        return max(_part_depth(kid, adult, ff, legs_)[0] for ff in chk)
    for dz in (-40, -32, -24, -16):
        for fo in (0.0, 0.03, 0.06, 0.09):
            for up_ in (0.0, 0.03, 0.06):
                d_ = _try(dz, fo, up_) + 0.15 * (fo + up_)      # small cost on moving her: the least move that clears
                if best is None or d_ < best[0]:
                    best = (d_, dz, fo, up_)
    _, dz, fo, up_ = best
    kid.arm.matrix_world = Matrix.Translation(Vector((0, 0, up_)) + fwd * fo) @ M0; PO.upd()
    for f in range(f0, f1 + 1):
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'thigh_' + s, x=th, y=0, z=sx * (tz + dz), frame=f)
    # Dec 11: his arms hold HER (IK onto her skin): right hand under her bottom, left hand flat on her back. The generic
    # carry arm pose went 7 cm through her chest once she was moved onto his shoulder.
    for f in range(f0, f1 + 1):
        bpy.context.scene.frame_set(f); PO.upd()
        A3 = adult.arm.matrix_world.to_3x3(); K3 = kid.arm.matrix_world.to_3x3(); upv = Vector((0, 0, 1))
        kback = (K3 @ Vector((0, 1, 0))).normalized()
        seat = _skin_pt(kid, kid.arm.matrix_world @ PO.pb(kid, 'pelvis').head - kback * 0.03, -upv, gap=0.075)   # under her seat
        back = _skin_pt(kid, kid.arm.matrix_world @ PO.pb(kid, 'spine_02').head, kback, gap=0.05)
        for s, sx, tgt in (('r', -1, seat), ('l', 1, back)):
            sh = adult.arm.matrix_world @ PO.pb(adult, 'upperarm_' + s).head
            pv = Vector((sx * 0.5, 0.1, -0.4))
            PO.hand_to(adult, s, tgt, pole_world=sh + A3 @ pv, frame=f)
            PO.curl(adult, s, 0.35, frame=f)
    expr(kid, f0, 'asleep')


def shoulder_ride(adult, kid, f0, f1, cheer=None, back=0.28, up=0.2, thigh=(50, 38), calf=60, hold=(0.7, 0.09),
                  elbow=0.45, head_hold=1.3, bounce=22.0, adult_head=None):
    """child sits on the adult's shoulders, legs down his chest; his hands hold her shins, elbows down by his sides;
    her hands rest on his head, cheer=(fa, fb) lifts both arms (eased 16 frames) between fa and fb.
    adult_head(f) -> extra Head z turn (deg). Call AFTER the adult's walk / stair_climb. Clip check: ~3 cm max."""
    sc_ = bpy.context.scene
    sc_.frame_set(f0); PO.upd()
    A3 = adult.arm.matrix_world.to_3x3(); fw = A3 @ Vector((0, -1, 0)); upv = Vector((0, 0, 1)); drt = A3 @ Vector((-1, 0, 0))
    nk = adult.arm.matrix_world @ PO.pb(adult, 'neck_01').head
    hip_k = kid.arm.data.bones['thigh_l'].head_local.z * kid.arm.scale.z
    hips = nk - fw * back + upv * up
    kid.arm.parent = adult.arm; kid.arm.parent_type = 'BONE'; kid.arm.parent_bone = 'neck_01'
    PO.upd(); kid.arm.matrix_world = Matrix.Translation(hips - A3 @ Vector((0, 0, hip_k))) @ A3.to_4x4(); PO.upd()
    for f in range(f0, f1 + 1):
        b = math.sin(f * 2 * math.pi / bounce)
        for s_, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'thigh_' + s_, x=thigh[0], y=0, z=sx * thigh[1], frame=f); PO.setr(kid, 'calf_' + s_, x=calf, frame=f)
        PO.setr(kid, 'spine_01', x=-4 + 3 * b, frame=f); PO.setr(kid, 'Head', x=-6 + 4 * b, y=-6, z=8 * math.sin(f * 0.07), frame=f)
        PO.setr(adult, 'neck_01', x=-2, frame=f)
        PO.setr(adult, 'Head', x=6 + 2 * b, z=adult_head(f) if adult_head else 0.0, frame=f)   # chin a little down: the back of his head stays out of her
        sc_.frame_set(f); PO.upd()
        for s_ in ('l', 'r'):
            kn = kid.arm.matrix_world @ PO.pb(kid, 'calf_' + s_).head
            an = kid.arm.matrix_world @ PO.pb(kid, 'foot_' + s_).head
            dsh = adult.arm.matrix_world @ PO.pb(adult, 'upperarm_' + s_).head
            sx = -1 if s_ == 'l' else 1
            PO.hand_to(adult, s_, kn.lerp(an, hold[0]) + fw * hold[1] + drt * sx * 0.02,
                       pole_world=dsh + drt * sx * elbow - Vector((0, 0, 0.6)) - fw * 0.25, frame=f)
            PO.curl(adult, s_, 0.7, frame=f); PO.palm_to(adult, s_, -fw * 0.5 - Vector((0, 0, 0.8)), frame=f)
        ht = adult.arm.matrix_world @ PO.pb(adult, 'Head').head + upv * adult.head_r * 1.1
        ch = 0.0 if not cheer else ss(0, 1, (f - cheer[0]) / 16) * (1 - ss(0, 1, (f - cheer[1]) / 16))
        krt = kid.arm.matrix_world.to_3x3() @ Vector((-1, 0, 0))
        for s_, sx in (('l', -1), ('r', 1)):
            ks = kid.arm.matrix_world @ PO.pb(kid, 'upperarm_' + s_).head
            out_ = (upv * 0.6 + krt * sx * 0.8).normalized()
            palm_c = _skin_pt(adult, ht + krt * sx * (adult.head_r * head_hold * 0.6) + fw * 0.02, out_, gap=0.035)
            fing = (-krt * sx - out_ * (-krt * sx).dot(out_)).normalized()     # fingers over the top, along the head
            on_head = palm_c - fing * 0.05                                     # the wrist, 5 cm back from the palm
            upa = ks + upv * 0.33 + krt * sx * 0.14 + fw * 0.06
            PO.hand_to(kid, s_, on_head.lerp(upa, ch), pole_world=ks + krt * sx * 0.3 - fw * 0.2, frame=f)
            if ch < 0.99:
                PO.hand_orient(kid, s_, fing, -out_, frame=f, w=1 - ch)        # palm flat on his head
            PO.curl(kid, s_, 0.25 * (1 - ch), frame=f)


def clip_check(people, frames, depth=0.015, quiet=False):
    """mesh clip test between people: skin (body + head) vertices of one inside another (BVH nearest + normal side).
    Prints 'CLIP f.. a inside b: n verts, deepest .. m  partA>partB:depth ...' and returns the hits."""
    from mathutils.bvhtree import BVHTree
    sc_ = bpy.context.scene; hits = []
    parts = ('Head', 'neck_01', 'spine_03', 'spine_02', 'spine_01', 'pelvis', 'upperarm_l', 'upperarm_r', 'lowerarm_l',
             'lowerarm_r', 'hand_l', 'hand_r', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r')

    def part(per, v):
        best = None
        for bn in parts:
            pbn = PO.pb(per, bn); h = per.arm.matrix_world @ pbn.head; t = per.arm.matrix_world @ pbn.tail
            d = t - h; u = max(0, min(1, (v - h).dot(d) / max(d.length_squared, 1e-9)))
            dd = (v - (h + d * u)).length
            if best is None or dd < best[0]:
                best = (dd, bn)
        return best[1]
    P = {p.name: p for p in people}
    for f in frames:
        sc_.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        data = []
        for per in people:
            vs, polys = [], []
            for nm in ('_body', '_head'):
                ob = bpy.data.objects.get(per.name + nm)
                if not ob:
                    continue
                ev = ob.evaluated_get(dg); me = ev.to_mesh(); o = len(vs); mw = ev.matrix_world
                vs += [mw @ v.co for v in me.vertices]
                polys += [tuple(i + o for i in p.vertices) for p in me.polygons]
                ev.to_mesh_clear()
            data.append((per.name, vs, BVHTree.FromPolygons(vs, polys)))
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
    if not quiet:
        for h in hits:
            print('CLIP f%d %s inside %s: %d verts, deepest %.3f m  %s' % h)
        print('CLIPS %d  deepest %.3f m' % (len(hits), max([h[4] for h in hits] or [0])))
    return hits


MOTIONS['S'] = ['stair_climb', 'carry_asleep_shoulder', 'shoulder_ride']
