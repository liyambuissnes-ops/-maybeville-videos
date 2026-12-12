"""ONE runner for every Maybeville video (Dec 9, 2026). A video = one short story file; this script does the rest.

  blender -b --factory-startup -P kit/story_run.py -- STORY.py FRAMES_DIR [START END]
  env:  FRAMES=1,60,100 (only these)   SAMPLES=n   JCHECK=1 (glitch scan only)   SAVEBLEND=path.blend   STILL=1 (frame 1 only)
Easiest: tools/make_video.ps1 -Story kit/stories/<name>/story.py   (scan -> render -> sound -> text -> MP4 -> contact sheet)

STORY.py holds a dict STORY (data) and, only if the video needs something the kit doesn't have, two optional hooks:
    def extra(ctx):        custom props / one-off build code, runs after cast + props, before the beats
    def per_frame(ctx, f): custom per-frame keys (a fork, a sliding plate ...), runs for f = 1..frames after the beats
ctx = dict(sc, cast{id: Person}, objs{name: object}, spec (room), STORY, MO, PO, G, MT, P, P2, P3, RU, LP, Vector, NF)
See kit/stories/README.md for every key. Anything new built in a hook that will be reused -> move it into kit/library.
"""
import sys, os, math, time, random, importlib, runpy, inspect
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, 'library'); RV2 = os.path.join(LIB, 'rooms_v2')
for p in (LIB, RV2, os.path.join(LIB, 'checks')):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy
from mathutils import Vector, Matrix
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
STORY_PATH = os.path.abspath(a[0])
SDIR = os.path.dirname(STORY_PATH)
OUT = os.path.abspath(a[1]) if len(a) > 1 else os.path.join(SDIR, 'frames')
bpy.ops.wm.read_factory_settings(use_empty=True)

import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, motions as MO, props as P, props2 as P2, props3 as P3
import handling as HA, screens as SC, riding as RI, items as IT, bedtime as BT
import light_presets as LP, registry as REG, rk
from palette import CLOTH, HAIR, SKIN, SHOE

NS = runpy.run_path(STORY_PATH)
S = NS['STORY']
if 'text' in S:                                          # captions + label for tools/finish_clip.py
    import json
    json.dump(S['text'], open(os.path.join(SDIR, 'text.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
NF = int(S.get('frames', 120))
F0 = int(a[2]) if len(a) > 2 else 1
F1 = int(a[3]) if len(a) > 3 else NF
LP.render_setup(samples=int(os.environ.get('SAMPLES', S.get('samples', 16))))
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF
MODS = dict(P=P, P2=P2, P3=P3, props=P, props2=P2, props3=P3, rk=rk, G=G, SC=SC, screens=SC, RI=RI, riding=RI, IT=IT, items=IT, BT=BT, bedtime=BT)


def V(x):
    return Vector(x) if x is not None else None


def eio(t):
    t = min(max(t, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * t)


# ================================================================ room (rooms_v2 library)
info, variant, spec = REG.build(S['room'], S.get('variant'))      # spec['anchors']: named spots, see rooms_v2/anchors.py
import anchors as AN


def drop(name):
    """delete a room object and its children (exact name, or 'prefix*')"""
    hits = [o for o in bpy.data.objects if (o.name.startswith(name[:-1]) if name.endswith('*') else o.name == name)]
    for ob in hits:
        try:
            if ob.name not in bpy.data.objects:
                continue
        except ReferenceError:                           # already removed as a child of an earlier hit
            continue
        for c in list(ob.children_recursive) + [ob]:
            if c.name in bpy.data.objects:
                bpy.data.objects.remove(c, do_unlink=True)
    return len(hits)


for nm in S.get('drop', ()):
    if not drop(nm):
        print('WARN drop: no object', nm)

# ================================================================ props:  dict(fn='P2.chair2', name='chair', at=(x,y,z), rot=deg, **opts)
ANCH = spec['anchors']


def anch(v):
    """room anchors: '#seat_1' -> (x, y, z)   '#seat_1.yaw' -> deg   '#seat_1.xy' -> (x, y)   '#door_1.out' -> beyond the
    door   '#table+0.1,-0.2,0' -> the point plus an offset. Anything else comes back unchanged."""
    if not (isinstance(v, str) and v.startswith('#')):
        return v
    s, off = v[1:], None
    if '+' in s:
        s, o = s.split('+', 1); off = [float(x) for x in o.split(',')]
    s, attr = (s.split('.', 1) + [None])[:2]
    if s not in ANCH:
        raise KeyError('no anchor %r in room %s; have: %s' % (s, S['room'], ', '.join(ANCH)))
    a = ANCH[s]
    if attr == 'yaw':
        return a['yaw']
    p = list(a['out'] if attr == 'out' else a.get('aim') if attr == 'aim' else a['p'])
    if off:
        p = [x + d for x, d in zip(p, off + [0] * (3 - len(off)))]
    return tuple(p[:2]) if attr == 'xy' else tuple(p)


def anch_yaw(v):
    """the yaw of the anchor a value names ('#seat_1', '#pair_a+0.1,0'), or None"""
    if isinstance(v, str) and v.startswith('#'):
        s = v[1:].split('+')[0].split('.')[0]
        return ANCH.get(s, {}).get('yaw')
    return None


objs = {}
for pr in S.get('props', ()):
    pr = dict(pr); mod, fn = pr.pop('fn').split('.')
    name = pr.pop('name', fn); at = tuple(anch(pr.pop('at', (0, 0, 0)))); rot = anch(pr.pop('rot', 0))
    objs[name] = getattr(MODS[mod], fn)(name, at, rot, None, **pr)
if S.get('drop') or S.get('props'):                     # the story changed the room: find the anchors again
    ANCH.clear(); ANCH.update(AN.collect(spec))
if os.environ.get('ANCHORS'):                            # ANCHORS=1: print this story's anchors and stop (no render)
    print(AN.fmt(ANCH)); raise SystemExit

# ================================================================ cast
def _col(table, v, default):
    return table.get(v, v) if v else default


# ================================================================ screens: dict(on='phone', kind='chat', f=1, **content); 'mom' in content = her portrait
_CSPEC = {c['id']: {k: v for k, v in c.items() if k not in ('id', 'at', 'yaw')} for c in S.get('cast', ())}


def _cs(v):
    if isinstance(v, str) and v in _CSPEC:
        return _CSPEC[v]
    if isinstance(v, list):
        return [_cs(x) for x in v]
    return v


for s_ in S.get('screens', ()):
    s_ = {k: _cs(v) for k, v in dict(s_).items()}
    dev_ = objs.get(s_['on']) or bpy.data.objects[s_['on']]; s_.pop('on')
    SC.screen_on(dev_, s_.pop('kind'), f=s_.pop('f', None), **s_)

cast = {}
for c in S.get('cast', ()):
    c = dict(c); pid = c.pop('id')
    colors = {k: (CLOTH.get(v, SHOE.get(v, v)) if isinstance(v, str) else v) for k, v in c.pop('colors', {}).items()}
    at_ = c.pop('at', (0, 0)); yaw = anch(c.pop('yaw', anch_yaw(at_) or 0))   # at='#pair_a' also sets the yaw
    p_ = tuple(anch(at_))
    stand = isinstance(at_, str) and ANCH.get(at_[1:].split('+')[0].split('.')[0], {}).get('kind') in (
        'block', 'stand', 'front', 'door', 'window', 'centre')
    at = p_[:2] + ((p_[2] if stand and len(p_) > 2 else 0),)    # standing spots keep their floor height (porch deck)
    per = PP.build_person(pid, c.pop('kind', 'man'), c.pop('hair', 'short'), c.pop('outfit', 'tshirt'),
                          skin=_col(SKIN, c.pop('skin', 'light'), SKIN['light']), colors=colors,
                          hair_col=_col(HAIR, c.pop('hair_col', 'brown'), HAIR['brown']),
                          expr=c.pop('expr', 'soft'), loc=at, yaw_deg=yaw, **c)
    PO.relax(per); cast[pid] = per
sc.frame_set(1); PO.upd()

ctx = dict(sc=sc, cast=cast, objs=objs, spec=spec, STORY=S, MO=MO, PO=PO, G=G, MT=MT, P=P, P2=P2, P3=P3, RU=RU, LP=LP,
           Vector=Vector, NF=NF, eio=eio, drop=drop, SDIR=SDIR)
if 'extra' in NS:
    NS['extra'](ctx)


# ================================================================ beats
def head_of(per):
    sc.frame_set(sc.frame_current); bpy.context.view_layer.update()
    return per.arm.matrix_world @ PO.pb(per, 'Head').head + Vector((0, 0, per.head_r * 0.2))


def resolve(v):
    """'mom' -> Person, '@name' -> object (props / room), '^mom' -> mom's head position, lists recurse"""
    if isinstance(v, str):
        if v in cast:
            return cast[v]
        if v.startswith('^') and v[1:] in cast:
            return head_of(cast[v[1:]])
        if v.startswith('@'):
            return objs.get(v[1:]) or bpy.data.objects[v[1:]]
        return anch(v)                                   # '#seat_1' etc: room anchors
    if isinstance(v, (list, tuple)) and v and all(isinstance(x, (int, float)) for x in v):
        return tuple(v)
    if isinstance(v, list):
        return [resolve(x) for x in v]
    if isinstance(v, dict):
        return {k: resolve(x) for k, x in v.items()}
    return v


# expr / gaze / blinks are face timeline entries; everything else is a motions.py call: fn(person(s), f0=frame, **kw)
beats = sorted(S.get('beats', ()), key=lambda b: (b['f'], 0 if b['do'] in ('sit_chair', 'sit_floor', 'lie_asleep') else 1))


def _stair_lanes(beats):
    """bug guard: two people climbing the same stair at the same time on a single-file lane -> the second one walks
    one step behind instead of side by side (009: a girl beside dad went through the rail and balusters)"""
    import anchors as ANm
    lanes = [a['lane'] for a in ANCH.values() if a.get('lane')]
    if not lanes:
        return beats
    lane = min(lanes); out = [dict(b) for b in beats]
    climbs = [b for b in out if b['do'] == 'stair_climb' and isinstance(b['who'], str)]
    for i, a in enumerate(climbs):
        for b in climbs[i + 1:]:
            ea, eb = a.get('until', a['f'] + 120), b.get('until', b['f'] + 120)
            same = a.get('lane_x') == b.get('lane_x') or abs((a.get('lane_x') or 0) - (b.get('lane_x') or 0)) < 0.5
            if a['who'] != b['who'] and b['f'] < ea and a['f'] < eb and (lane < ANm.LANE_TWO or same) and abs(b['f'] - a['f']) < b.get('frames_per_step', 20):
                if b.get('climb'):                       # same timing, two treads lower (0.5 m: an adult's body depth)
                    c = list(b['climb']); c[0] -= 2; c[1] -= 2; b['climb'] = tuple(c)
                    print('STAIRS: lane %.2f m is single file: %s walks 2 treads behind %s in the same lane' % (lane, b['who'], a['who']))
                else:                                    # a hand-made plan: start two steps later instead
                    d = 2 * b.get('frames_per_step', 20) - (b['f'] - a['f'])
                    print('STAIRS: lane %.2f m is single file: %s now starts %d frames later (behind %s)' % (lane, b['who'], d, a['who']))
                    b['f'] += d
                    if 'until' in b:
                        b['until'] = min(NF, b['until'] + d)
                b['lane_x'] = a.get('lane_x')
    return out


beats = _stair_lanes(beats)
blinked = set()
for b in beats:
    b = dict(b); f = b.pop('f'); do = b.pop('do'); who = b.pop('who')
    people = [cast[w] for w in (who if isinstance(who, (list, tuple)) else [who])]
    kw = resolve(b)
    if 'until' in kw:                                    # convenience: until= -> the move's end frame (2nd positional)
        kw['f1'] = kw.pop('until')
    if do == 'expr':
        MO.expr(people[0], f, kw.get('name'), eyes=kw.get('eyes'), mouth=kw.get('mouth'))
    elif do == 'gaze':
        MO.gaze(people[0], f, kw.get('dx', 0), kw.get('dy', 0))
    elif do == 'blinks':
        MO.blinks(people[0], f, kw.get('f1', NF), kw.get('seed', 0)); blinked.add(people[0].name)
    else:                                                # people fill the first params, the beat frame goes to f0 / f
        fn = getattr(HA, do, None) or getattr(MO, do)       # handling pack moves first, then motions.py
        prm = inspect.signature(fn).parameters
        if 'face' in kw and 'face' not in prm:           # face='^boy' / '#door_1' -> the yaw that faces it from here
            t_ = kw.pop('face'); t_ = head_of(t_) if hasattr(t_, 'arm') else Vector(t_)
            d_ = t_ - people[0].arm.matrix_world.translation
            y0_ = math.degrees(people[0].arm.rotation_euler.z)
            y1_ = math.degrees(math.atan2(d_.x, -d_.y))
            kw['yaw_deg' if 'yaw_deg' in prm else 'yaw'] = y0_ + (y1_ - y0_ + 180) % 360 - 180   # the short way round
        if 'yaw' in prm and 'yaw' not in kw:             # seat_world='#seat_1' and no yaw -> the anchor's yaw
            ys = [anch_yaw(x) for x in b.values() if anch_yaw(x) is not None]
            if ys:
                kw['yaw'] = ys[0]
        fk = 'f0' if 'f0' in prm else ('f' if 'f' in prm else None)
        if fk:
            kw[fk] = f
        sc.frame_set(f); PO.upd()
        fn(*people, **kw)
for pid, per in cast.items():                            # everyone blinks unless the story set blinks itself
    if per.name not in blinked:
        MO.blinks(per, 1, NF, seed=len(pid))

if 'per_frame' in NS:
    for f in range(1, NF + 1):
        sc.frame_set(f); PO.upd()
        NS['per_frame'](ctx, f)

if S.get('feet_on_floor', True) and cast:
    MO.feet_on_floor(1, NF, people=list(cast.values()))
if S.get('secondary', True) and cast:
    MO.secondary(1, NF, people=list(cast.values()))
if S.get('limits', True) and cast:                      # bug guard: neck / spine inside PO.LIMITS (after secondary)
    PO.limit_pass(list(cast.values()), 1, NF)
if S.get('despike', True) and cast:                     # bug guard (Dec 11): smooth 1-frame arm / head snaps, last pass
    PO.despike(list(cast.values()), 1, NF)
MO.install_face_handler()

# ================================================================ light
L_ = spec['L']
cam_cfg = S.get('camera', {})
room_cam = spec['cam']
SHOTS = sorted([dict(s) for s in cam_cfg['shots']], key=lambda s: s.get('f', 1)) if cam_cfg.get('shots') else [dict(cam_cfg)]
SHOTS[0]['f'] = 1
L_['cam'] = tuple(anch(SHOTS[0].get('start', room_cam[0])))      # the camera-side fill light follows the first shot
lt = S.get('light', {})
if 'lamps' in lt:
    L_['lamps'] = [V(x) for x in lt['lamps']]
if 'exposure' in lt:
    L_['exposure'] = lt['exposure']
LP.apply(lt.get('preset') or info['presets'].get(variant, variant), L_)
if lt.get('view_k'):                                     # brighten what you see through windows (night views read black)
    for mt in bpy.data.materials:
        if mt.name.startswith('view_') and mt.node_tree:
            for nd in mt.node_tree.nodes:
                for key in ('Strength', 'Emission Strength'):
                    if nd.type in ('EMISSION', 'BACKGROUND', 'BSDF_PRINCIPLED') and key in nd.inputs:
                        nd.inputs[key].default_value *= lt['view_k']
if 'exposure' in lt:
    sc.view_settings.exposure = lt['exposure']

# ================================================================ camera: still, or an eased move start -> end; aim + focus can follow a person
# camera=dict(start, end, aim, aim_end, lens, lens_end, fstop, focus)  = one shot (eased move start -> end)
# camera=dict(shots=[dict(f=1, ...same keys...), dict(f=49, on='mom', size='close'), ...])  = hard cuts inside one story
#   on='mom' / on=['mom','kid'] + size= close | medium | two  -> auto framing from the room camera's side, no coordinates
#   push=0.15 (m, a slow dolly in during the shot).  Anchors work everywhere: start='#cam', aim='#table', focus='^mom'
def pt(v):
    v = resolve(v)
    return head_of(v) if hasattr(v, 'arm') else Vector(v)


def _los(a, b, skip=0.35):
    """no wall / furniture box between a and b (the first `skip` m next to a are ignored: the person's own chair)"""
    d = b - a; n = max(2, int(d.length / 0.08))
    for i in range(n + 1):
        p = a + d * (i / n)
        if (p - a).length < skip:
            continue
        for lo, hi, nm in AN._OBST:
            if lo.x - 0.05 < p.x < hi.x + 0.05 and lo.y - 0.05 < p.y < hi.y + 0.05 and lo.z < p.z < hi.z:
                return nm
    return None


def frame_on(who, size, f):
    """auto framing at frame f -> (cam_loc, aim, focus, lens). Starts on the line from the person(s) to the room camera
    (turned a bit toward the face for one person), then swings / shortens until nothing is in the way."""
    ids = who if isinstance(who, (list, tuple)) else [who]
    sc.frame_set(f); bpy.context.view_layer.update()
    heads = [head_of(cast[w]) for w in ids]
    tgt = sum(heads, Vector()) / len(heads)
    d = Vector(room_cam[0]) - tgt; d.z = 0; d.normalize()
    if len(ids) == 1:
        fw = cast[ids[0]].arm.matrix_world.to_3x3() @ Vector((0, -1, 0)); fw.z = 0
        if fw.length > 1e-4:                             # half-way between the room camera side and the face: a 3/4 view
            fw.normalize()
            d = (d + fw).normalized() if (d + fw).length > 0.3 else fw
    else:                                                # a group: face them (their average facing), and look across
        fws = [cast[w].arm.matrix_world.to_3x3() @ Vector((0, -1, 0)) for w in ids]   # the line between them so
        fa_ = sum(fws, Vector()); fa_.z = 0                                          # nobody hides behind anybody
        side_ = heads[-1] - heads[0]; side_.z = 0
        want = (d + fa_.normalized()) if fa_.length > 0.6 * len(ids) else d
        if side_.length > 1e-3:
            perp_ = Vector((-side_.y, side_.x, 0)).normalized()
            perp_ = perp_ if perp_.dot(want) >= 0 else -perp_
            d = (perp_ * 0.7 + want.normalized() * 0.3).normalized()
    size = size or ('two' if len(ids) > 1 else 'close')
    hr = max(cast[w].head_r for w in ids)
    tgt = tgt + Vector((0, 0, hr * 0.8))                 # head_of() sits at the jaw: move up to the middle of the face
    dist, lens, drop = dict(close=(1.15, 40, 0.12), medium=(1.6, 40, 0.35), two=(1.7, 32, 0.30))[size]
    if len(ids) > 1:
        dist = max(dist, 1.1 * max((a - b).length for a in heads for b in heads) + 1.0)
    aim = tgt - Vector((0, 0, drop))                     # frame centre below the face: head in the top third, room above it
    for turn in (0, 15, -15, 30, -30, 45, -45, 60, -60):
        dd = Matrix.Rotation(math.radians(turn), 3, 'Z') @ d
        for k in (1.0, 0.9, 0.8, 0.7):
            c = tgt + dd * dist * k; c.z = tgt.z - 0.04
            if not _los(tgt, c) and not AN.blocked(c, 0.12):
                return c, aim, tgt, lens * (k ** 0.5)
    print('WARN frame_on: no clear view of', who, 'at', f, '- using the room camera')
    return Vector(room_cam[0]), aim, tgt, room_cam[2]


sc.frame_set(1)
RU.camera(tuple(room_cam[0]), tuple(room_cam[1]), lens=room_cam[2], fstop=cam_cfg.get('fstop', spec.get('fstop', 4.0)))
cam = sc.camera
for i, sh in enumerate(SHOTS):
    fa = sh['f']; fb = SHOTS[i + 1]['f'] - 1 if i + 1 < len(SHOTS) else NF
    if sh.get('on'):
        CA, aim0, foc, lens0 = frame_on(sh['on'], sh.get('size'), (fa + fb) // 2)   # framed on the middle of the shot
        CB = CA + (aim0 - CA).normalized() * sh.get('push', 0.0)
        AIM0 = AIM1 = tuple(aim0); FOC = sh.get('focus', tuple(foc)); lens0 = sh.get('lens', lens0)
    else:
        CA = V(anch(sh.get('start', room_cam[0]))); CB = V(anch(sh.get('end', sh.get('start', room_cam[0]))))
        if sh.get('push'):
            CB = CA + (pt(sh.get('aim', room_cam[1])) - CA).normalized() * sh['push']
        AIM0 = sh.get('aim', room_cam[1]); AIM1 = sh.get('aim_end', AIM0); FOC = sh.get('focus', AIM0)
        lens0 = sh.get('lens', room_cam[2])
    ROLL = None
    if sh.get('insert'):                                 # screen insert: full-frame close-up of a phone screen in the hand
        dev = resolve('@' + sh['insert'])
        sc.frame_set((fa + fb) // 2); bpy.context.view_layer.update()
        M = dev.matrix_world; n_ = -M.to_3x3().col[1].normalized(); upv = M.to_3x3().col[2].normalized()
        c_ = M.translation
        CA = CB = c_ + n_ * sh.get('dist', 0.16) - upv * 0.01    # between the screen and her eyes (they are ~30 cm away)
        AIM0 = AIM1 = FOC = tuple(c_ - upv * 0.01); lens0 = sh.get('lens', 30); ROLL = upv
    lens1 = sh.get('lens_end', lens0)
    fst = sh.get('fstop', cam_cfg.get('fstop', spec.get('fstop', 4.0)))
    print('SHOT %d f%d-%d cam (%.2f, %.2f, %.2f) lens %.0f' % (i + 1, fa, fb, CA.x, CA.y, CA.z, lens0))
    for f in range(fa, fb + 1):
        k = eio((f - fa) / max(1, fb - fa))
        sc.frame_set(f); bpy.context.view_layer.update()
        aim = pt(AIM0).lerp(pt(AIM1), k)
        if sh.get('pov'):                                # her eyes: the camera rides just in front of the person's head
            h_ = head_of(cast[sh['pov']]) + V(sh.get('eye', (0, 0, 0)))
            cam.location = h_ + (aim - h_).normalized() * sh.get('ahead', 0.13)
        else:
            cam.location = CA.lerp(CB, k)
        if ROLL is not None:                             # camera 'up' = the phone's top, so the screen reads upright
            zc = (cam.location - aim).normalized(); xc = ROLL.cross(zc).normalized(); yc = zc.cross(xc)
            cam.rotation_euler = Matrix((xc, yc, zc)).transposed().to_euler()
        else:
            cam.rotation_euler = (aim - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens0 + (lens1 - lens0) * k
        cam.data.dof.aperture_fstop = fst
        cam.data.dof.focus_distance = (pt(FOC) - cam.location).length
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        for p_ in ('lens', 'dof.focus_distance', 'dof.aperture_fstop'):
            cam.data.keyframe_insert(p_, frame=f)

# ================================================================ glitch scan (same pop finder as checks/motion_clip.py)
if os.environ.get('JCHECK'):
    J = ('hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r', 'Head', 'pelvis', 'foot_l', 'foot_r')
    Pp = {}
    for i in range(1, NF + 1):
        sc.frame_set(i); bpy.context.view_layer.update()
        for per in cast.values():
            for j in J:
                Pp.setdefault((per.name, j), []).append((per.arm.matrix_world @ PO.pb(per, j).tail).copy())
    pops = []
    JT = float(os.environ.get('JT', S.get('jt', 0.025)))
    for k, ps in Pp.items():
        for i in range(1, len(ps) - 1):
            jerk = (ps[i + 1] - 2 * ps[i] + ps[i - 1]).length
            if jerk > JT:
                pops.append((jerk, i + 1, k))
    pops.sort(reverse=True)
    for jerk, f, k in pops[:20]:
        print('POP %s %s frame %d jerk %.3f' % (k[0], k[1], f, jerk))
    print('POPS %d' % len(pops)); raise SystemExit

if os.environ.get('SCAN'):                               # SCAN=1: the bug guard (pops + people + room + poses), text only
    import scene_check as SCK
    SCK.run(list(cast.values()), range(1, NF + 1), ignore=tuple(S.get('scan_ignore', ()))); raise SystemExit

if os.environ.get('CLIPCHECK'):                        # CLIPCHECK=1: bodies inside each other? (two-body moves, text only)
    MO.clip_check(list(cast.values()), range(1, NF + 1, int(os.environ.get('CSTEP', '6')))); raise SystemExit

if os.environ.get('LIGHTS'):                             # LIGHTS=1: list every light (type, watts, where) and stop (text only)
    for ob in sorted([o for o in sc.objects if o.type == 'LIGHT'], key=lambda o: -o.data.energy):
        print('LIGHT %-26s %-5s %7.1f W  at (%.2f, %.2f, %.2f)' % (ob.name, ob.data.type, ob.data.energy, *ob.matrix_world.translation))
    print('EXPOSURE', sc.view_settings.exposure, 'WORLD', [round(x, 3) for x in sc.world.node_tree.nodes['Background'].inputs[0].default_value[:3]] if sc.world and sc.world.node_tree and 'Background' in sc.world.node_tree.nodes else '?')
    raise SystemExit
if os.environ.get('PROBE'):
    print('ANCH', {k: tuple(round(x, 2) for x in a['p']) for k, a in ANCH.items()})
if os.environ.get('PROBE'):                              # PROBE=mug_mom: is the object in a hand / at a mouth? (text only, cheap)
    ob = objs.get(os.environ['PROBE']) or bpy.data.objects[os.environ['PROBE']]
    for i in range(1, NF + 1, int(os.environ.get('PSTEP', '4'))):
        sc.frame_set(i); bpy.context.view_layer.update()
        o = ob.matrix_world.translation
        row = []
        for per in cast.values():
            for s in ('l', 'r'):
                palm = per.arm.matrix_world @ PO.pb(per, 'middle_01_' + s).head
                row.append('%s.%s %.3f' % (per.name, s, (palm - o).length))
            hc = per.arm.matrix_world @ PO.pb(per, 'Head').head
            fw = (per.arm.matrix_world.to_3x3() @ PO.pb(per, 'Head').matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
            row.append('%s.mouth %.3f' % (per.name, (hc - o).length))
        print('PROBE f%03d obj(%.2f,%.2f,%.2f) parent=%s  %s' % (i, o.x, o.y, o.z, ob.parent.name if ob.parent else '-', '  '.join(row)))
    raise SystemExit

if os.environ.get('SAVEBLEND'):
    sc.name = os.path.basename(SDIR); MO.bake_faces_for_save()
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'], copy=True, compress=True); print('SAVED_BLEND'); raise SystemExit

# ================================================================ render
RU.reel_look()
os.makedirs(OUT, exist_ok=True)
t1 = time.time(); n = 0
if os.environ.get('STILL'):
    todo = [1]
elif os.environ.get('FRAMES'):
    todo = [int(x) for x in os.environ['FRAMES'].split(',')]
else:
    todo = range(F0, F1 + 1)
for f in todo:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % f)
    bpy.ops.render.render(write_still=True); n += 1
    print('FRAME %d %.1fs' % (f, time.time() - t1), flush=True)
print('DONE build %.1fs render %.1fs  (%.1f s/frame)' % (t1 - T0, time.time() - t1, (time.time() - t1) / max(n, 1)))
