"""City life (video 010, Dec 10): keyframed traffic for the downtown room. Every helper keys one object on every
frame (location/rotation), so motion is exact and a FREEZE is just a hard brake at frame `stop`.
  drive(obj, lane_x, heading, y_at_stop, speed, f0, f1, stop=None, brake=8)   car/bus/taxi along the avenue (+Y/-Y)
  fly(obj, p0, vel, f0, f1, stop=None, sink=1.6)                               drone: straight line + bob; after stop
                                                                             it slows, tilts and sinks (powerless glide)
  spin(obj_root, f0, f1, stop)                                                 rotor discs turn until stop
Builders live in rooms_v2/rooms_city.py: robo_taxi, city_bus, drone, payphone, screen_dev."""
import math
from mathutils import Vector


def _brake_pos(v, t_stop, brake_s, t):
    """distance travelled at time t (s) for speed v, a smooth brake over brake_s starting at t_stop"""
    if t_stop is None or t <= t_stop:
        return v * t
    d0 = v * t_stop; u = min(t - t_stop, brake_s)
    return d0 + v * u - v * u * u / (2 * brake_s)


def drive(obj, lane_x, heading, y_stop, speed, f0, f1, stop=None, brake=8, fps=24.0, z=0.0):
    """heading +1 = away from the camera (+Y), -1 = toward it. y_stop = where the car is when it has fully
    stopped (with stop) or at f1 (without). Keys location every frame."""
    t_stop = (stop - f0) / fps if stop else None
    b = brake / fps
    end_t = (f1 - f0) / fps
    d_end = _brake_pos(speed, t_stop, b, end_t)
    obj.rotation_euler = (0, 0, math.radians(90 if heading > 0 else -90))
    obj.keyframe_insert('rotation_euler', frame=f0)
    for f in range(f0, f1 + 1):
        d = _brake_pos(speed, t_stop, b, (f - f0) / fps)
        obj.location = (lane_x, y_stop - heading * (d_end - d), z)
        obj.keyframe_insert('location', frame=f)


def park(obj, x, y, yaw_deg, f=1):
    obj.location = (x, y, 0); obj.rotation_euler = (0, 0, math.radians(yaw_deg))
    obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)


def fly(obj, p0, vel, f0, f1, stop=None, sink=1.6, fps=24.0, seed=0):
    """drone along p0 + vel*t with a small bob; after stop: coasts to a halt, tilts nose-down and sinks `sink` m."""
    p0 = Vector(p0); vel = Vector(vel)
    for f in range(f0, f1 + 1):
        t = (f - f0) / fps
        if stop is None or f <= stop:
            p = p0 + vel * t + Vector((0, 0, 0.08 * math.sin(t * 5.0 + seed)))
            tilt = 0.12
        else:
            ts = (stop - f0) / fps; u = (f - stop) / fps
            p = p0 + vel * ts + vel * (u - u * u / 2.0 if u < 1.0 else 0.5) + Vector((0, 0, -sink * min(1.0, u / 2.2) ** 1.5))
            tilt = 0.12 + 0.35 * min(1.0, u / 1.5)
        obj.location = p
        yaw = math.atan2(vel.y, vel.x)
        obj.rotation_euler = (0, tilt, yaw)
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)


def spin(root, f0, f1, stop=None, rate=0.9):
    for ch in root.children:
        if '_rotor' in ch.name:
            for f in range(f0, f1 + 1):
                k = (f - f0) if stop is None or f <= stop else (stop - f0)
                ch.rotation_euler = (0, 0, k * rate)
                ch.keyframe_insert('rotation_euler', frame=f)


def lerp_keys(obj, keys, path='location'):
    """keys = [(frame, value_tuple)]: linear keys (e.g. a car being pushed to the curb)"""
    for f, v in keys:
        setattr(obj, path, v); obj.keyframe_insert(path, frame=f)


# ---------------------------------------------------------------- crowds seen from far away (003 style dots)
_SKIN = ('#efc4a0', '#e3ab82', '#d48850', '#c08a5c', '#9a6440', '#6e4428')
_TOP = ('#c4322a', '#2f6b9a', '#e9c46a', '#3f7a46', '#f4efe2', '#7a2a5a', '#e9a03a', '#2fa89a', '#2b2522', '#f2b6c4')
_HAIR = ('#1c1410', '#2e1c12', '#4a2a18', '#6e2e18', '#c99a52', '#8c877e')


def tiny_person(name, loc, seed=0, kid=False):
    """a far-away person: legs, coat body, round head + hair cap (reads as a person at 30-60 m; Round look)"""
    import random, geo as G, mats as MT
    r = random.Random(seed); s = 0.72 if kid else 1.0
    R = G.root(name, loc)
    top = MT.matte(r.choice(_TOP), 0.8); legs = MT.matte(r.choice(('#2b2522', '#3a3a44', '#2f4f6f', '#5a4a3a')), 0.8)
    for sx in (-1, 1):
        G.cyl(R, name + '_leg', 0.075 * s, 0.8 * s, legs, (sx * 0.1 * s, 0, 0), seg=8)
    G.cyl(R, name + '_body', 0.2 * s, 0.68 * s, top, (0, 0, 0.78 * s), r2=0.16 * s, seg=12)
    G.ball(R, name + '_head', 0.15 * s, MT.matte(r.choice(_SKIN), 0.8), (0, 0, 1.62 * s), seg=12, rings=8)
    G.ball(R, name + '_hair', 0.155 * s, MT.matte(r.choice(_HAIR), 0.85), (0, 0.02, 1.66 * s), scale=(1, 1, 0.75), seg=12, rings=6)
    return R


def crowd_walk(objs, paths, f0, f1, speed=1.3, stop=None, fps=24.0, seed=0):
    """each obj walks its polyline (xy list) at `speed` m/s with a step bob; stops dead at `stop` (the freeze)"""
    import random
    from mathutils import Vector as V
    r = random.Random(seed)
    for ob, path in zip(objs, paths):
        pts = [V((p[0], p[1], 0)) for p in path]
        seg = [(pts[i], pts[i + 1], (pts[i + 1] - pts[i]).length) for i in range(len(pts) - 1)]
        total = sum(s[2] for s in seg); ph = r.uniform(0, 6.28); sp = speed * r.uniform(0.85, 1.15)
        for f in range(f0, f1 + 1):
            ff = f if stop is None or f <= stop else stop
            d = min(total, sp * (ff - f0) / fps)
            for a, b, l in seg:
                if d <= l or (a, b, l) == seg[-1]:
                    p = a + (b - a) * (min(d, l) / max(l, 1e-6)); dirv = (b - a).normalized(); break
                d -= l
            moving = (stop is None or f <= stop) and d < total
            bob = 0.035 * abs(math.sin(ph + (ff - f0) * 0.55)) if moving else 0.0
            ob.location = (p.x, p.y, bob)
            ob.rotation_euler = (0, 0, math.atan2(dirv.y, dirv.x) + math.pi / 2)
            ob.keyframe_insert('location', frame=f); ob.keyframe_insert('rotation_euler', frame=f)


def crowd_spawn(prefix, n, area, seed=0, kids=0.15):
    """n tiny people at random spots in area=(x0, x1, y0, y1), at least 0.9 m apart -> list of roots"""
    import random
    r = random.Random(seed); out = []; spots = []
    tries = 0
    while len(out) < n and tries < n * 60:
        tries += 1
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3])
        if any((x - a) ** 2 + (y - b) ** 2 < 0.81 for a, b in spots):
            continue
        spots.append((x, y)); out.append(tiny_person('%s%d' % (prefix, len(out)), (x, y, 0), seed=seed * 1000 + len(out), kid=r.random() < kids))
        out[-1].rotation_euler[2] = r.uniform(0, 6.28)
    return out


def look_up(objs, f, target, dur=10):
    """everyone in the crowd turns to face `target` (xy) over dur frames from f (heads can't tilt: whole body turns)"""
    for ob in objs:
        a0 = ob.rotation_euler[2]
        a1 = math.atan2(target[1] - ob.location.y, target[0] - ob.location.x) + math.pi / 2
        while a1 - a0 > math.pi: a1 -= 2 * math.pi
        while a1 - a0 < -math.pi: a1 += 2 * math.pi
        ob.keyframe_insert('rotation_euler', frame=f)
        ob.rotation_euler[2] = a1; ob.keyframe_insert('rotation_euler', frame=f + dur)


# ---------------------------------------------------------------- downtown section helpers (video 010)
SCREENS = (('video_wall', 'wide'), ('scr_e1', 'wide'), ('scr_w1', 'wide'))


def screens_mode(mode, f=None, glow=1.4, names=None, **spec):
    """put one billboard mode on every downtown screen (or `names`) from frame f"""
    import bpy, screens as SC
    for nm, dev in SCREENS:
        if (names is None or nm in names) and nm in bpy.data.objects:
            SC.put_screen(bpy.data.objects[nm], SC.screen('billboard', device=dev, mode=mode, **spec), f=f, glow=glow)


def curb_cars(seed=0, taxis=0.5):
    """dead cars + robo-taxis pushed to both curbs (outer lanes x +-6.4), out of the crossing"""
    import random, props2 as P2, rooms_city as RC
    r = random.Random(seed); out = []
    for sx in (-1, 1):
        for (ya, yb) in ((14.0, 95.0), (-45.0, -13.0)):
            y = ya + r.uniform(0, 2)
            while y < yb - 4:
                nm = 'curb%d_%d' % (sx, len(out))
                ob = RC.robo_taxi(nm) if r.random() < taxis else P2.car2(nm, (0, 0, 0), 0, None, colour=r.choice(
                    ('#e9c46a', '#c4322a', '#2f6b9a', '#3f7a46', '#f4efe2', '#5a6070')))
                park(ob, sx * 6.3, y + 2.3, (90 if sx > 0 else -90) + r.uniform(-4, 4)); out.append(ob)
                y += 4.6 + r.uniform(0.8, 3.0)
    return out


def stalled_cars(seed=0, clear=((0, 0, 4.0),)):
    """day-1 chaos: the frozen rush hour, every car where it stopped, a bit crooked; keeps `clear` circles empty"""
    import random, props2 as P2, rooms_city as RC
    r = random.Random(seed); out = []
    for lane, hd in ((-6.0, -1), (-2.0, -1), (2.0, 1), (6.0, 1)):
        y = -40.0 + r.uniform(0, 4)
        while y < 95:
            L = 4.6
            if all((lane - cx) ** 2 + (y - cy) ** 2 > rr ** 2 for cx, cy, rr in clear):
                nm = 'stall%d' % len(out)
                ob = RC.robo_taxi(nm) if r.random() < 0.45 else P2.car2(nm, (0, 0, 0), 0, None, colour=r.choice(
                    ('#e9c46a', '#c4322a', '#2f6b9a', '#3f7a46', '#f4efe2', '#5a6070', '#e9a03a')))
                park(ob, lane + r.uniform(-0.4, 0.4), y, (90 if hd > 0 else -90) + r.uniform(-14, 14)); out.append(ob)
            y += L + r.uniform(1.8, 5.0)
    return out


def sidewalk_walkers(prefix, f0, f1, seed=0, y_range=(-40, 75), lanes=((10.2, 1), (11.5, -1)), gap=(4.5, 7.5), speed=1.2,
                     stop=None, extra_lanes=()):
    """tiny people walking both sidewalks in opposite-direction lanes (never closer than ~4 m in a lane)"""
    import random
    r = random.Random(seed); obs, paths = [], []
    for sx in (-1, 1):
        for lx, hd in lanes:
            y = y_range[0] + r.uniform(0, 3)
            while y < y_range[1]:
                ob = tiny_person('%s%d' % (prefix, len(obs)), (sx * lx, y, 0), seed=seed * 100 + len(obs))
                obs.append(ob); paths.append([(sx * lx, y), (sx * lx, y + hd * speed * (f1 - f0) / 24.0 * 1.2)])
                y += r.uniform(*gap)
    for (p0, p1) in extra_lanes:
        ob = tiny_person('%s%d' % (prefix, len(obs)), (p0[0], p0[1], 0), seed=seed * 100 + len(obs))
        obs.append(ob); paths.append([p0, p1])
    crowd_walk(obs, paths, f0, f1, speed=speed, stop=stop, seed=seed)
    return obs


def seated(prefix, spots, seed=0):
    """tiny people sitting (lowered so the table hides the legs), spots = [(x, y, facing_x, facing_y)]"""
    out = []
    for k, (x, y, fx, fy) in enumerate(spots):
        ob = tiny_person('%s%d' % (prefix, k), (x, y, -0.38), seed=seed * 50 + k)
        ob.rotation_euler[2] = math.atan2(fy - y, fx - x) + math.pi / 2
        out.append(ob)
    return out


def rider_bikes(prefix, rides, f0, f1, seed=0):
    """bikes ridden by tiny people: rides = [(path, paint)], the rider sits on the saddle and follows the bike"""
    import riding as RI
    out = []
    for k, (path, paint) in enumerate(rides):
        bk = RI.bike3('%sbike%d' % (prefix, k), loc=(path[0][0], path[0][1], 0.0), paint=paint, s=1.0)
        RI.bike_follow(bk, f0, f1, path, ramp=1)
        p = tiny_person('%srider%d' % (prefix, k), (0, 0, 0), seed=seed * 70 + k)
        p.parent = bk; p.location = (-0.12, 0, 0.2); p.rotation_euler = (0, 0, math.pi / 2)
        out.append(bk)
    return out


def taxi(name):
    """an ordinary yellow cab with a human driver (roof sign, no sensor dome)"""
    import props2 as P2, geo as G, mats as MT
    R = P2.car2(name, (0, 0, 0), 0, None, colour='#f2c230')
    G.box(R, name + '_sign', (0.22, 0.55, 0.18), MT.matte('#f6f1e2', 0.6), (0, 0, 1.58))
    return R


def flow_traffic(prefix, f0, f1, seed=0, lanes=((-6.0, -1), (-2.0, -1), (2.0, 1), (6.0, 1)), gap=(9, 16), speed=(8.0, 10.0),
                 stop=None, brake=14, taxis=0.35, y_range=(-60.0, 138.0)):
    """normal traffic with human drivers (cars + yellow taxis), one speed per lane so nobody overtakes"""
    import random, props2 as P2
    r = random.Random(seed); out = []
    for lx, hd in lanes:
        v = r.uniform(*speed); y = y_range[0] + r.uniform(0, 6)
        while y < y_range[1]:
            nm = '%s%d' % (prefix, len(out))
            ob = taxi(nm) if r.random() < taxis else P2.car2(nm, (0, 0, 0), 0, None, colour=r.choice(
                ('#c4322a', '#2f6b9a', '#3f7a46', '#f4efe2', '#5a6070', '#1e2226', '#9a6a4a')))
            drive(ob, lx, hd, y, v, f0, f1, stop=stop, brake=brake); out.append(ob)
            y += r.uniform(*gap)
    return out


# ---------------------------------------------------------------- the thread: girl in a yellow raincoat + her dad
GIRL = (13.6, -23.5)
DAD = (14.7, -24.6)


def face(ob, target):
    ob.rotation_euler[2] = math.atan2(target[1] - ob.location.y, target[0] - ob.location.x) + math.pi / 2


def family(girl_at=GIRL, dad_at=DAD, stop_sign=True):
    """the same girl (yellow raincoat + hood, a bit bigger so she reads) and her dad (navy coat), never touching.
    Returns (girl, dad); both face each other by default."""
    import geo as G, mats as MT
    g = tiny_person('girl', (girl_at[0], girl_at[1], 0), seed=4242, kid=True)
    d = tiny_person('dad', (dad_at[0], dad_at[1], 0), seed=4343)
    coat = MT.matte('#f6c21a', 0.7, name='raincoat'); navy = MT.matte('#2a3a5a', 0.8, name='dad_coat')
    for ch in g.children:
        if ch.name.startswith('girl_body'):
            _objmat(ch, coat)
        if ch.name.startswith('girl_hair'):
            _objmat(ch, coat)       # the hood
    for ch in d.children:
        if ch.name.startswith('dad_body'):
            _objmat(ch, navy)
    g.scale = (1.15, 1.15, 1.15)
    face(g, dad_at); face(d, girl_at)
    if stop_sign:                                          # the bus stop they always wait at
        R = G.root('busstop')
        G.cyl(R, 'busstop_pole', 0.05, 2.6, MT.metal('#5a6070', 0.4), (12.9, -22.2, 0), seg=8)
        G.box(R, 'busstop_sign', (0.06, 0.7, 0.5), MT.matte('#2f6b9a', 0.6), (12.9, -22.2, 2.45))
    return g, d


def held(parent, name, size, col, loc, tilt=0.0, glow=0.0):
    """a flat thing held in front of a person (tablet, map): local -Y = their front"""
    import geo as G, mats as MT
    m = MT.emission(col, glow, name=name + '_m') if glow else MT.matte(col, 0.8, name=name + '_m')
    ob = G.box(parent, name, size, m, loc)
    if ob is not None:
        ob.rotation_euler[0] = tilt
    return ob


def _objmat(ob, m):
    """material on the object, not the (shared) mesh"""
    if not ob.material_slots:
        ob.data.materials.append(m)
    ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = m


def night_lights(beam=True):
    """night: every car (any root with a 'headlight' child) gets bright headlights, red tail lights and a warm light
    pool on the road in front (emission only, no real lamps: cheap)."""
    import bpy, geo as G, mats as MT, rooms_city as RC
    head = RC._nosample(MT.emission('#fff1cc', 14.0, name='hl_on'))
    tail = RC._nosample(MT.emission('#ff2a1a', 5.0, name='tl_on'))
    pool = RC._nosample(MT.emission('#ffe2a8', 0.5, name='hl_pool'))
    cars = {o.parent for o in bpy.data.objects if o.parent is not None and o.name.startswith('headlight')}
    for R in cars:
        for sy in (-1, 1):
            G.box(R, 'hl_on', (0.08, 0.34, 0.16), head, (2.05, sy * 0.56, 0.66))
            G.box(R, 'tl_on', (0.06, 0.24, 0.22), tail, (-2.04, sy * 0.66, 0.8))
        if beam:
            G.box(R, 'hl_pool', (5.0, 1.9, 0.004), pool, (4.6, 0, 0.013))
    print('NIGHT LIGHTS', len(cars))
