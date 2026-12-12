"""Room anchors (Dec 9, 2026): named spots in every rooms_v2 room, so a story never needs hand-measured coordinates.

  print one room (text only, no render):  blender -b --factory-startup -P kit/library/rooms_v2/anchors.py -- living [variant]
  all 50 rooms -> ANCHORS.md (read that file instead of running Blender):  ... anchors.py -- all

Each anchor = dict(p=(x, y, z), yaw=deg (kit yaw: 0 faces -Y, 90 faces +X), kind, label). In a story: '#seat_1' (the
point), '#seat_1.yaw', '#seat_1.xy', '#door_1.out' (just outside the door). A beat with an anchor and no yaw= gets the
anchor's yaw. Names:
  seat_N    where the room's own characters sit (z = seat height, yaw = facing), then sofa / chair cushions found in the room
  bed_N     edge of a mattress on the camera side, step_N stair treads, swing_N swing seats, floor_N floor sitting spots
  stand_N   where the room's own characters stand          front_N   standing in front of seat_N, facing it
  table     main table top centre (z = top height)          top_N     every other counter / desk / table top
  door_N    0.55 m inside a door, facing it ('.out' = 0.6 m beyond)    window_N  0.55 m in front of a window, facing it
  pair_a/b  default 2-person blocking (free floor, facing each other, 3/4 to the camera)    trio_a/b/c   3 people
  centre    the room's focus point on the floor              cam       the room camera
Sources: what the builders already place (rk.sit / rk.person / Room.door / Room.window, logged in rk.ANCH_LOG) plus a
scan of seat-type meshes and table roots. Hand fixes go in FIX below.
"""
import math, os, sys, json
import bpy
from mathutils import Vector, Matrix

_CAR = dict(driver=dict(p=(0.38, -0.78, 0.45), yaw=0.0, kind='seat', label='hand-set, steering wheel side'),
            passenger=dict(p=(-0.38, -0.78, 0.45), yaw=0.0, kind='seat', label='hand-set'),
            back_left=dict(p=(0.42, 0.5, 0.46), yaw=0.0, kind='seat', label='hand-set, next to the camera'),
            back_right=dict(p=(-0.42, 0.5, 0.46), yaw=0.0, kind='seat', label='hand-set, next to the camera'))
FIX = dict(car_back=_CAR, car_front=_CAR)   # room key -> {anchor: dict(p=, yaw=, kind=, label=)} (hand corrections, last)

SEAT_PARTS = {'seat': 'seat', 'cushion': 'seat', 'stool_seat': 'seat', 'chair_seat': 'seat', 'kc_seat': 'seat',
              'wc_seat': 'seat', 'front_seat': 'seat', 'mattress': 'bed', 'tread': 'step', 'step_tread': 'step',
              'porch_step': 'step', 'step': 'step', 'swing_seat': 'swing'}
TABLE_WORDS = ('table', 'desk', 'coffee', 'counter', 'island', 'workbench', 'nightstand', 'dresser', 'vanity', 'diner',
               'booth', 'picnic', 'bar')
MAIN_TABLE = ('table', 'desk', 'coffee', 'diner', 'picnic', 'island')


def base(n):
    return n.split('.')[0]


def yaw_of(d):
    return math.degrees(math.atan2(d.x, -d.y))


def fwd(yaw):
    return Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))


def aabb(ob):
    cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))),
            Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs))))


_OBST = []
_WALK = []      # raised floors people stand on (porch deck, platform): (lo, hi)
WALK_WORDS = ('deck', 'floor', 'platform', 'concrete', 'sidewalk', 'drive', 'slab', 'ground', 'lawn', 'path', 'road')


def obstacles():
    """world AABBs of everything a standing person would bump into (walls, furniture), not floors / rugs / ceilings"""
    del _OBST[:]; del _WALK[:]
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH' or not ob.visible_get():
            continue
        lo, hi = aabb(ob)
        nm = base(ob.name).lower()
        if any(w in nm for w in WALK_WORDS) and hi.z < 0.8:
            if (hi.x - lo.x) * (hi.y - lo.y) > 0.3:
                _WALK.append((lo, hi))
            continue
        if hi.z < 0.22 or lo.z > 2.2:
            continue                                   # floor, rugs, low clutter, ceiling
        if (hi.x - lo.x) > 12 or (hi.y - lo.y) > 12:
            continue                                   # ground planes, backdrops
        if nm.startswith(('view', 'sky', 'hill', 'beyond', 'backdrop', 'glow', 'light_cone', 'roof', 'rafter', 'ceiling', 'eave')):
            continue
        _OBST.append((lo, hi, ob.name))
    return _OBST


def floor_z(p):
    """height of what a person stands on at p (0, or a porch deck / platform top)"""
    return max([hi.z for lo, hi in _WALK if lo.x < p[0] < hi.x and lo.y < p[1] < hi.y] + [0.0])


def blocked(p, r=0.22):
    """first obstacle name within r of floor point p (things between knee and head height above the floor there)"""
    fz = floor_z(p)
    for lo, hi, nm in _OBST:
        if lo.x - r < p[0] < hi.x + r and lo.y - r < p[1] < hi.y + r and hi.z > fz + 0.22 and lo.z < fz + 1.4:
            return nm
    return None


def _root(ob):
    """the prop root (Empty) this mesh belongs to"""
    o = ob.parent
    while o is not None and o.type != 'EMPTY':
        o = o.parent
    return o


def collect(spec):
    import rk
    vl = bpy.context.view_layer; vl.update()
    cam_loc, cam_aim = Vector(spec['cam'][0]), Vector(spec['cam'][1])
    foc = Vector(spec.get('focus') or spec['cam'][1])
    A = {}
    log = list(rk.ANCH_LOG)

    def add(prefix, p, yaw, kind, label='', **kw):
        n = 1
        while '%s_%d' % (prefix, n) in A:
            n += 1
        A['%s_%d' % (prefix, n)] = dict(p=tuple(round(v, 3) for v in p), yaw=round(yaw, 1), kind=kind, label=label, **kw)

    def near(p, kinds, d):
        return any((Vector(a['p'][:2]) - Vector(p[:2])).length < d for a in A.values() if a['kind'] in kinds)

    obstacles()
    # 1 what the room builders placed
    for e in log:
        if e['kind'] == 'seat' and not near(e['p'], ('seat',), 0.25):
            add('seat', e['p'], e['yaw'], 'seat', 'builder')
    for e in log:
        if e['kind'] == 'floor' and not near(e['p'], ('floor',), 0.25):
            add('floor', e['p'], e['yaw'], 'floor', 'builder')
    # 2 seat-type meshes (sofa cushions, chairs, beds, stairs, swings)
    found = []
    for ob in bpy.context.scene.objects:
        k = SEAT_PARTS.get(base(ob.name))
        if ob.type != 'MESH' or not k:
            continue
        lo, hi = aabb(ob)
        if not (0.12 < hi.z < 1.0):
            continue
        R = _root(ob) or ob
        rot = R.matrix_world.to_3x3().normalized()
        face = (rot @ Vector((0, -1, 0))); face.z = 0
        face = face.normalized() if face.length > 1e-4 else Vector((0, -1, 0))
        c = (lo + hi) / 2
        found.append((k, ob, R, lo, hi, c, face))
    to_cam = lambda c: Vector(((cam_loc - c).x, (cam_loc - c).y, 0)).normalized()
    tops = []                                                  # table / counter / desk tops: (area, centre-top, name)
    for R in bpy.context.scene.objects:
        if R.type != 'EMPTY' or not any(w in base(R.name).lower() for w in TABLE_WORDS):
            continue
        best = None
        for ob in R.children_recursive:
            if ob.type != 'MESH':
                continue
            lo, hi = aabb(ob)
            area = (hi.x - lo.x) * (hi.y - lo.y)
            if 0.3 < hi.z < 1.2 and (hi.z - lo.z) < 0.25 and (best is None or area > best[0]):
                best = (area, Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z)))
        if best and best[0] > 0.08 and not any((best[1] - t[1]).length < 0.2 for t in tops):
            tops.append((best[0], best[1], base(R.name)))

    def backless_face(R, c, face):
        """benches / stools / poufs have no back: face the nearest table within 1.2 m, else the camera"""
        if not any(w in base(R.name).lower() for w in ('bench', 'stool', 'pouf', 'ottoman', 'beanbag')):
            return face
        t = min(tops, key=lambda t: ((t[1] - c).to_2d()).length, default=None)
        d = (t[1] - c) if t and ((t[1] - c).to_2d()).length < 1.2 else (cam_loc - c)
        d.z = 0
        return d.normalized() if d.length > 1e-4 else face
    steps = {}
    for k, ob, R, lo, hi, c, face in sorted(found, key=lambda t: (t[5] - foc).length):
        if k == 'seat':
            if (hi.x - lo.x) * (hi.y - lo.y) < 0.06:
                continue                                       # trims, piping
            face = backless_face(R, c, face)
            p = Vector((c.x, c.y, hi.z)) + face * 0.05
            lab = base(R.name)
            t = min(tops, key=lambda t: ((t[1] - c).to_2d()).length, default=None)
            if t and ((t[1] - c).to_2d()).length < 0.9 and face.dot(((t[1] - c).to_2d().normalized()).to_3d()) < -0.5:
                lab += ' BACK TO TABLE?'                       # a room bug worth fixing in the builder
            if t and ((t[1] - c).to_2d()).length < 0.9 and face.dot(((t[1] - c).to_2d().normalized()).to_3d()) > 0.5:
                p = p - face * 0.16                            # Dec 12: chair pulled out a little: hands / knees under the
                lab += ' (16 cm off the table)'                 # table apron otherwise (4.5 cm into it in the kitchen)
            if not near(p, ('seat',), 0.32):
                add('seat', p, yaw_of(face), 'seat', lab)
        elif k == 'bed':
            inv = R.matrix_world.inverted()
            cl = [inv @ (ob.matrix_world @ Vector(v)) for v in ob.bound_box]
            l0 = Vector((min(v.x for v in cl), min(v.y for v in cl))); l1 = Vector((max(v.x for v in cl), max(v.y for v in cl)))
            lc = (l0 + l1) / 2
            sides = ([((l1.x, lc.y), (1, 0)), ((l0.x, lc.y), (-1, 0))] if (l1.y - l0.y) >= (l1.x - l0.x)
                     else [((lc.x, l1.y), (0, 1)), ((lc.x, l0.y), (0, -1))])
            best = None
            rot_b = R.matrix_world.to_3x3().normalized()             # Dec 12: was `rot` left over from the scan loop above
            for (sx, sy), (nx, ny) in sides:                           # (another object's rotation: sitters landed past the wrong edge)
                n_w = rot_b @ Vector((nx, ny, 0)); n_w.z = 0; n_w.normalize()
                pw = R.matrix_world @ Vector((sx, sy, 0))
                pw = Vector((pw.x, pw.y, hi.z)) - n_w * 0.14
                score = n_w.dot(to_cam(pw)) - (2.0 if blocked(pw + n_w * 0.45, 0.12) else 0)
                if best is None or score > best[0]:
                    best = (score, pw, n_w)
            if not near(best[1], ('bed',), 0.4):
                add('bed', best[1], yaw_of(best[2]), 'bed', base(R.name))
        elif k == 'step':
            steps.setdefault(R.name, []).append((hi.z, c, face, lo, hi))
        elif k == 'swing':
            if not near(c, ('swing',), 0.3):
                add('swing', (c.x, c.y, hi.z), yaw_of(face if face.dot(to_cam(c)) > 0 else -face), 'swing', base(R.name))
    for rn, lst in steps.items():
        for z, c, face, lo, hi in sorted(lst, key=lambda t: t[0])[:3]:
            f = face if face.dot(to_cam(c)) > 0 else -face
            w = abs((hi.x - lo.x) * f.y) + abs((hi.y - lo.y) * f.x)        # tread width across the climb = the lane
            add('step', (c.x, c.y, z), yaw_of(f), 'step', base(rn), lane=round(w, 2))
    # 3 people the builders stood up (skip the ones that then sat down)
    for e in log:
        if e['kind'] == 'stand' and not near(e['p'], ('seat', 'floor', 'bed', 'stand'), 0.4):
            add('stand', e['p'], e['yaw'], 'stand', e.get('who', ''))
    # 4 in front of each seat (standing, facing the seat)
    for n in [n for n in A if A[n]['kind'] in ('seat', 'bed')]:
        a = A[n]; f = fwd(a['yaw']); p = Vector(a['p']) + f * 0.6; p.z = 0
        if not blocked(p, 0.16):
            A['front_' + n.split('_')[1] if n.startswith('seat') else 'front_' + n] = dict(
                p=tuple(round(v, 3) for v in p), yaw=round((a['yaw'] + 360) % 360 - 180, 1), kind='front', label=n)
    # 5 tables / tops (found earlier)
    mains = [t for t in tops if any(w in t[2].lower() for w in MAIN_TABLE) and 'night' not in t[2].lower()]
    if mains:
        t = max(mains, key=lambda t: (t[0], -(t[1] - foc).length))
        A['table'] = dict(p=tuple(round(v, 3) for v in t[1]), yaw=0.0, kind='table', label=t[2]); tops.remove(t)
    for t in sorted(tops, key=lambda t: (t[1] - foc).length):
        add('top', t[1], 0.0, 'top', t[2])
    # 6 doors / windows
    for e in log:
        if e['kind'] == 'door':
            add('door', e['p'], e['yaw'], 'door', '', out=tuple(round(v, 3) for v in e['out']))
    for e in log:
        if e['kind'] == 'window':
            add('window', e['p'], e['yaw'], 'window', 'z %.2f' % e['z'])
    # 7 default blocking on free floor around the focus point, 3/4 to the camera
    c = Vector((foc.x, foc.y, 0))
    v = Vector(((foc - cam_loc).x, (foc - cam_loc).y, 0)).normalized(); perp = Vector((v.y, -v.x, 0))
    to_c = -v
    A['centre'] = dict(p=tuple(round(x, 3) for x in c), yaw=round(yaw_of(to_c), 1), kind='centre', label='room focus')
    A['cam'] = dict(p=tuple(round(x, 3) for x in cam_loc), yaw=round(yaw_of(v), 1), kind='cam', label='lens %s' % spec['cam'][2],
                    aim=tuple(round(x, 3) for x in cam_aim))

    def formation(o, n):
        if n == 2:
            return [(o - perp * 0.45, perp * 0.82 + to_c * 0.57), (o + perp * 0.45, -perp * 0.82 + to_c * 0.57)]
        return [(o - perp * 0.6, perp * 0.7 + to_c * 0.7), (o + perp * 0.6, -perp * 0.7 + to_c * 0.7),
                (o + v * 0.4, to_c)]

    va = Vector(((cam_aim - cam_loc).x, (cam_aim - cam_loc).y, 0)).normalized()
    half = math.degrees(math.atan(10.1 / spec['cam'][2])) - 1.5        # portrait frame: half the horizontal view, small margin
    c2 = Vector((cam_loc.x, cam_loc.y, 0))

    def in_view(p):
        d = Vector((p.x, p.y, 0)) - c2
        return d.length > 1.2 and math.degrees(d.normalized().angle(va)) < half

    cands = sorted(((c - v * b + perp * s) for b in [i * 0.15 for i in range(21)] for s in [i * 0.2 for i in range(-8, 9)]),
                   key=lambda o: (o - c).length)
    for n, names in ((2, ('pair_a', 'pair_b')), (3, ('trio_a', 'trio_b', 'trio_c'))):
        ok = None
        for o in cands:
            pts = formation(o, n)
            if not all(in_view(p) for p, _ in pts) or any(blocked(p, 0.21) for p, _ in pts):
                continue
            zs = [floor_z(p) for p, _ in pts]
            if max(zs) - min(zs) < 0.05:                   # everyone on the same floor level
                ok = [(Vector((p.x, p.y, z)), f) for (p, f), z in zip(pts, zs)]; break
        if ok:
            for nm, (p, f) in zip(names, ok):
                A[nm] = dict(p=tuple(round(x, 3) for x in p), yaw=round(yaw_of(f.normalized()), 1), kind='block', label='%d people' % n)
    for k, d in FIX.get(spec.get('key', ''), {}).items():
        A[k] = dict(A.get(k, {}), **d)
    return A


LANE_TWO = 1.25          # m of tread width two people (adult + kid) need side by side, rail clearance included


def fmt(A):
    out = []
    for n, a in A.items():
        x, y, z = a['p']
        extra = ''
        if 'out' in a:
            extra = '  out (%.2f, %.2f)' % tuple(a['out'][:2])
        if 'lane' in a:                              # stairs: the lane width and how many people fit side by side
            extra = '  lane %.2f m (%s)' % (a['lane'], '2 side by side' if a['lane'] >= LANE_TWO else 'single file')
        if 'aim' in a:
            extra = '  aim (%.2f, %.2f, %.2f)' % tuple(a['aim'])
        out.append('%-9s (%5.2f, %5.2f, %4.2f)  yaw %6.1f  %s%s' % (n, x, y, z, a['yaw'], a.get('label', ''), extra))
    return '\n'.join(out)


if __name__ == '__main__':
    HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.dirname(HERE)
    for p in (LIB, HERE):
        if p not in sys.path:
            sys.path.insert(0, p)
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    import registry as REG
    if a and a[0] == 'all':                         # one Blender per room (clean state), collected into ANCHORS.md
        import subprocess
        keys = [r[1] for r in REG.ROOMS] if len(a) == 1 else a[1:]
        md = ['# Room anchors (made by `anchors.py -- all`; use them in a story as `\'#name\'`, see anchors.py)', '']
        for k in keys:
            r = subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '-P', os.path.abspath(__file__), '--', k, '--json'],
                               capture_output=True, text=True, encoding='utf-8', errors='replace')
            line = [l for l in r.stdout.splitlines() if l.startswith('ANCHJSON ')]
            if not line:
                print('FAILED', k, r.stdout[-600:], r.stderr[-600:]); md += ['## %s: BUILD FAILED' % k, '']; continue
            d = json.loads(line[0][9:])
            info = REG.get(k)
            md += ['## %d %s (%s; variants %s)' % (info['n'], k, info['title'], ', '.join(info['variants'])), '```', fmt(d), '```', '']
            print('OK', k, len(d), 'anchors', flush=True)
        open(os.path.join(HERE, 'ANCHORS.md'), 'w', encoding='utf-8').write('\n'.join(md))
        print('WROTE', os.path.join(HERE, 'ANCHORS.md'))
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        info, variant, spec = REG.build(a[0], a[1] if len(a) > 1 and not a[1].startswith('--') else None)
        if '--json' in a:
            print('ANCHJSON ' + json.dumps(spec['anchors']))
        else:
            print('== %s (%s)' % (a[0], variant)); print(fmt(spec['anchors']))
