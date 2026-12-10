"""Handling pack step 3 (Dec 9): riding, pushing, vehicles. Story beats reach these through handling.py
(`from riding import *` at its end). Same rules as handling.py: people first, then f0; flat matte look, no shine.

bike3(...)            ride-able bike prop: wheels spin, fork steers, crank turns, pedals stay level (kid size: s=0.72)
ride_bike(per, f0, f1, bike, path, ...)   the rider pedals along a smooth path; wheels/crank synced to distance,
                      lean + steer in turns, hands on the grips, feet on the pedals, every frame
"""
import math
import bpy
from mathutils import Vector, Matrix, Euler
import geo as G
import mats as MT
import pose as PO
import motions as MO
from motions import ss, expr

S = MT.solid


# ------------------------------------------------------------------------------------------------ smooth paths
def smooth_path(pts, n=24):
    """Catmull-Rom through the points (world xy or xyz) -> dense polyline + cumulative lengths (no corner snaps)"""
    P = [Vector((p[0], p[1], p[2] if len(p) > 2 else 0.0)) for p in pts]
    if len(P) == 2:
        P = [P[0], P[0].lerp(P[1], 0.5), P[1]]
    E = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(E) - 2):
        p0, p1, p2, p3 = E[i - 1], E[i], E[i + 1], E[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    cum = [0.0]
    for a, b in zip(out, out[1:]):
        cum.append(cum[-1] + (b - a).length)
    return out, cum


def path_at(sp, s):
    """point, unit direction at arc length s on a smooth_path"""
    pts, cum = sp
    s = max(0.0, min(s, cum[-1]))
    for i in range(1, len(cum)):
        if cum[i] >= s or i == len(cum) - 1:
            L = max(cum[i] - cum[i - 1], 1e-9); u = (s - cum[i - 1]) / L
            d = pts[i] - pts[i - 1]
            return pts[i - 1].lerp(pts[i], u), (d.normalized() if d.length > 1e-9 else Vector((1, 0, 0)))
    return pts[-1], Vector((1, 0, 0))


def ease_dist(total, f0, f1, f, ramp):
    """distance travelled at frame f: accelerate over `ramp` frames, cruise, brake over `ramp` frames, stop at total"""
    T = max(1, f1 - f0); r = min(ramp, T / 2.0)
    v = total / (T - r)                                              # cruise speed (per frame) so the area = total
    t = max(0.0, min(T, f - f0))
    if t < r:
        return v * t * t / (2 * r)
    if t > T - r:
        u = T - t
        return total - v * u * u / (2 * r)
    return v * (t - r / 2)


# ------------------------------------------------------------------------------------------------ the bike prop
def _pivot(parent, name, loc, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.05
    for c in parent.users_collection:
        c.objects.link(e)
    e.parent = parent; e.location = loc; e.rotation_euler = rot
    return e


def bike3(name='bike', loc=(0, 0, 0), rot=0, coll=None, paint='#2e6fb0', s=1.0, training_wheels=False, basket=False,
          kickstand=False, seat_col='#3a2a22', grip_col='#2a2a2a', sweep=None):
    """Ride-able bike, front = local +X, root on the ground under the bottom bracket. Flat matte (no metal shine).
    Pivots (empties): `<name>_wheel_r`, `<name>_steer` (fork + front wheel + bars, turns on the head tube), `<name>_wheel_f`
    (inside steer), `<name>_crank` (+ `<name>_pedal_l/_r` that counter-turn so the pedals stay level).
    Markers for the rider: `<name>_saddle`, `<name>_grip_l/_r`, `<name>_pedal_l/_r` (pedal centres).
    s = scale (adult 1.0, kid ~0.72, small kid ~0.6)."""
    R = G.root(name, loc, rot, coll); R['base'] = name          # markers keep this name if the room renames R
    r = 0.33 * s
    TIRE, RIM, PAINT, DARK = S('#1d1c1b', 0.85), MT.matte('#b4b6b8', 0.75, 0.02), MT.matte(paint, 0.78, 0.03), S('#2b2a29', 0.8)
    XR, XF = -0.36 * s, 0.72 * s
    BB = Vector((0.05 * s, 0, 0.30 * s)); SEAT = Vector((-0.1 * s, 0, 0.78 * s)); HT = Vector((0.56 * s, 0, 0.84 * s))
    HB = Vector((0.61 * s, 0, 0.66 * s))
    BBg = BB - Vector((0, 0, 0)); R.location = Vector(loc)

    def wheel(par, nm, at):
        W = _pivot(par, nm, at)
        G.torus(W, 'tire', r - 0.025 * s, 0.026 * s, TIRE, (0, 0, 0), rot=(math.radians(90), 0, 0), seg=40)
        G.torus(W, 'rim', r - 0.055 * s, 0.011 * s, RIM, (0, 0, 0), rot=(math.radians(90), 0, 0), seg=40)
        G.cyl(W, 'hub', 0.03 * s, 0.09 * s, RIM, (0, 0, 0), rot=(math.radians(90), 0, 0))
        for i in range(16):
            a = 2 * math.pi * i / 16; sd = 0.022 * s if i % 2 else -0.022 * s
            G.rod(W, Vector((0, sd, 0)), Vector(((r - 0.06 * s) * math.cos(a), 0, (r - 0.06 * s) * math.sin(a))), 0.0022 * s + 0.0006, RIM, 'spoke', seg=5)
        return W

    wheel(R, name + '_wheel_r', (XR, 0, r))
    RA = Vector((XR, 0, r))
    for a_, b_, rr in ((BB, SEAT, 0.02), (SEAT, HT, 0.02), (BB, HB, 0.022)):
        G.rod(R, a_, b_, rr * s + 0.004, PAINT, 'frame')
    for sd in (-0.04 * s, 0.04 * s):
        G.rod(R, BB + Vector((0, sd, 0)), RA + Vector((0, sd, 0)), 0.012 * s + 0.002, PAINT, 'stay')
        G.rod(R, SEAT + Vector((0, sd * 0.5, 0)), RA + Vector((0, sd, 0)), 0.012 * s + 0.002, PAINT, 'stay')
    G.rod(R, HB, HT, 0.025 * s + 0.004, PAINT, 'headtube')
    G.rod(R, SEAT, SEAT + Vector((-0.03, 0, 0.12)) * s, 0.012 * s + 0.002, DARK)
    G.box(R, 'saddle', (0.24 * s, 0.1 * s, 0.05 * s), S(seat_col, 0.8), SEAT + Vector((-0.04, 0, 0.14)) * s, bevel=0.012 * s)
    _pivot(R, name + '_saddle', SEAT + Vector((-0.05, 0, 0.165)) * s)
    # steering: pivot on the head tube axis (tilted), holds fork + front wheel + bars
    ax = (HT - HB).normalized(); tilt = math.atan2(ax.x, ax.z)          # rake: lean of the head tube back toward the rider
    ST = _pivot(R, name + '_steer', HB, (0, -tilt, 0))
    Minv = ST.matrix_basis.inverted()
    loc_ = lambda w: Minv @ w                                          # bike-local point -> steer-local
    FA = Vector((XF, 0, r))
    for sd in (-0.04 * s, 0.04 * s):
        G.rod(ST, loc_(HB + Vector((0, sd * 0.5, 0))), loc_(FA + Vector((0, sd, 0))), 0.013 * s + 0.002, PAINT, 'fork')
    wheel(ST, name + '_wheel_f', loc_(FA))
    top = HT + Vector((-0.03, 0, 0.12)) * s
    sw = (0.2 if s < 0.9 else 0.04) if sweep is None else sweep          # kids' bikes: bars swept back to short arms
    G.rod(ST, loc_(HT), loc_(top), 0.014 * s + 0.002, DARK, 'stem')
    G.rod(ST, loc_(top + Vector((0, -0.14, 0)) * s), loc_(top + Vector((0, 0.14, 0)) * s), 0.012 * s + 0.002, DARK, 'bar')
    for sd, side in ((-1, 'r'), (1, 'l')):                             # bike -Y = the rider's right (rider faces +X)
        b0 = top + Vector((0, sd * 0.14, 0)) * s; b1 = top + Vector((-sw, sd * 0.22, 0.03)) * s
        G.rod(ST, loc_(b0), loc_(b1), 0.012 * s + 0.002, DARK, 'bar')
        g0 = b1; g1 = b1 + Vector((-0.07 * (1 if sw > 0.05 else 0), sd * 0.05, 0)) * s
        G.rod(ST, loc_(g0), loc_(g1), 0.018 * s + 0.003, S(grip_col, 0.85), 'grip')
        _pivot(ST, name + '_grip_' + side, loc_(g0.lerp(g1, 0.5)))
    G.box(ST, 'bell', (0.03, 0.03, 0.03), S('#e2b23a', 0.7), loc_(top + Vector((0.0, -0.15, 0.025)) * s))
    if basket:
        G.box(ST, 'basket', (0.2 * s, 0.3 * s, 0.16 * s), MT.matte('#c9a46a', 0.85, 0.05), loc_(top + Vector((0.2, 0, -0.06)) * s), bevel=0.01)
    # drive: chainring + crank pivot, pedals counter-turn
    G.cyl(R, 'chainring', 0.1 * s, 0.008, RIM, BB + Vector((0, -0.051 * s, 0)), rot=(math.radians(90), 0, 0), seg=28)
    G.cyl(R, 'cog', 0.045 * s, 0.008, RIM, RA + Vector((0, -0.046 * s, 0)), rot=(math.radians(90), 0, 0))
    for dz in (0.1, -0.1):
        G.rod(R, BB + Vector((0, -0.058 * s, dz * s)), RA + Vector((0, -0.058 * s, dz * 0.45 * s)), 0.006, S('#4a4640', 0.8), 'chain')
    CR = _pivot(R, name + '_crank', BB)
    L = 0.17 * s
    for side, sd, ang in (('r', -1, 0.0), ('l', 1, math.pi)):          # crank arms opposite; rider's right = -Y
        end = Vector((L * math.cos(ang), sd * 0.08 * s, L * math.sin(ang)))
        G.rod(CR, Vector((0, sd * 0.07 * s, 0)), end, 0.011 * s + 0.002, DARK, 'crank_arm')
        PD = _pivot(CR, name + '_pedal_' + side, end + Vector((0, sd * 0.04 * s, 0)))
        G.box(PD, 'pedal', (0.1 * s, 0.07 * s, 0.022 * s), DARK, (0, 0, 0))
    if kickstand:
        G.rod(R, BB + Vector((-0.1, 0.05, 0)) * s, Vector((-0.2, 0.18, -0.30)) * s + Vector((0, 0, 0)), 0.009, DARK)
    if training_wheels:
        for sd in (-1, 1):
            p = RA + Vector((-0.02, sd * 0.2, -r + 0.09 * s))
            G.rod(R, RA + Vector((0, sd * 0.05, 0)), p, 0.01 * s + 0.002, DARK, 'tw_arm')
            G.cyl(R, 'tw', 0.085 * s, 0.03 * s, TIRE, p + Vector((0, sd * 0.015, -0.005)), rot=(math.radians(90), 0, 0), seg=20)
    R['bike_r'] = r; R['bike_s'] = s
    return R


def _ob(bike, part):
    return bpy.data.objects[bike.get('base', bike.name) + '_' + part]


def _wp(ob):
    bpy.context.view_layer.update()
    return ob.matrix_world.translation.copy()


# ------------------------------------------------------------------------------------------------ riding
def bike_follow(bike, f0, f1, path, ramp=18, lean=1.0, gear=2.3, max_lean=14.0, max_steer=22.0, z=0.0, dist=None):
    """key the bike along a smooth path (world xy points): position, heading, lean into turns, steer, wheels + crank
    synced to the distance (pedals stay level). Returns a list of (frame, distance, speed m/s)."""
    sp = smooth_path(path); total = sp[1][-1]
    r = bike.get('bike_r', 0.33)
    W_r, W_f, ST, CR = _ob(bike, 'wheel_r'), _ob(bike, 'wheel_f'), _ob(bike, 'steer'), _ob(bike, 'crank')
    PL, PR = _ob(bike, 'pedal_l'), _ob(bike, 'pedal_r')
    st0 = ST.rotation_euler.copy()
    prev_yaw = None; out = []; roll_s = 0.0; steer_s = 0.0
    for f in range(f0 - 1, f1 + 2):
        D = dist or (lambda ff: ease_dist(total, f0, f1, ff, ramp))     # dist(frame) -> metres (to match a walker)
        d = min(total, D(f))
        p, dirv = path_at(sp, d)
        yaw = math.atan2(dirv.y, dirv.x)
        if prev_yaw is not None:
            while yaw - prev_yaw > math.pi: yaw -= 2 * math.pi
            while yaw - prev_yaw < -math.pi: yaw += 2 * math.pi
        # curvature from a look a little ahead / behind
        da, db = path_at(sp, d + 0.25)[1], path_at(sp, max(0.0, d - 0.25))[1]
        turn = math.atan2(db.x * da.y - db.y * da.x, db.dot(da)) / 0.5          # rad per metre (+ = left)
        v = (D(f + 1) - D(f - 1)) * MO.FPS / 2
        roll_t = max(-max_lean, min(max_lean, math.degrees(math.atan(v * v * turn / 9.81)) * lean))
        steer_t = max(-max_steer, min(max_steer, math.degrees(math.atan(turn * 1.08 * (0.72 + 0.36)))))
        roll_s += (roll_t - roll_s) * 0.35; steer_s += (steer_t - steer_s) * 0.35      # no instant snaps
        bike.location = (p.x, p.y, z)
        bike.rotation_euler = Euler((math.radians(-roll_s), 0, yaw), 'XYZ')    # lean INTO the turn (+X roll leans right)
        bike.keyframe_insert('location', frame=f); bike.keyframe_insert('rotation_euler', frame=f)
        a = d / r
        for W in (W_r, W_f):
            W.rotation_euler = (0, d / W.get('r', r), 0); W.keyframe_insert('rotation_euler', frame=f)   # own radius (trike)
        CR.rotation_euler = (0, a / gear, 0); CR.keyframe_insert('rotation_euler', frame=f)
        for P_ in (PL, PR):
            P_.rotation_euler = (0, -a / gear, 0); P_.keyframe_insert('rotation_euler', frame=f)
        ST.rotation_euler = Euler((st0.x, st0.y, math.radians(steer_s)), 'XYZ')
        ST.keyframe_insert('rotation_euler', frame=f)
        prev_yaw = yaw; out.append((f, d, v))
    return out


def ride_bike(per, f0, f1, bike, path, ramp=18, lean=1.0, gear=2.3, hunch=None, look=True, mood='smile', z=0.0, dist=None):
    """the rider sits on the saddle and pedals along `path` (world xy points, the bike's start first): bike_follow +
    the rider keyed EVERY frame: pelvis on the saddle, hands on the grips, feet on the pedals (knees forward), a small
    forward hunch, head up looking ahead. Call it with the bike at the first path point (any start heading)."""
    sc = bpy.context.scene
    bike_follow(bike, f0, f1, path, ramp=ramp, lean=lean, gear=gear, z=z, dist=dist)
    sad, GL, GR = _ob(bike, 'saddle'), _ob(bike, 'grip_l'), _ob(bike, 'grip_r')
    PL, PR = _ob(bike, 'pedal_l'), _ob(bike, 'pedal_r')
    a = per.arm; B = a.data.bones; scl = a.matrix_world.to_scale().z
    hipz = B['thigh_l'].head_local.z * scl
    ank = B['foot_l'].head_local.z * scl                              # ankle height above the sole
    PO.key(per, MO.SPINE + MO.LEG_BONES + MO.ARM_BONES, f0 - 1)
    hunch = (22 if bike.get('bike_s', 1.0) < 0.9 else 14) if hunch is None else hunch
    prev = None; worst = {}
    for f in range(f0 - 1, f1 + 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        BM = bike.matrix_world
        fwd = (BM.to_3x3() @ Vector((1, 0, 0))).normalized(); upb = (BM.to_3x3() @ Vector((0, 0, 1))).normalized()
        seat = _wp(sad)
        # rider root: faces the bike's +X (kit front = local -Y -> Rz(+90) on the bike frame), pelvis on the saddle
        Rr = BM.to_3x3().normalized() @ Matrix.Rotation(math.radians(90), 3, 'Z')
        M = Matrix.Translation(seat - upb * hipz - fwd * 0.02) @ Rr.to_4x4()
        loc, rot, _ = M.decompose()
        a.location = loc; a.rotation_euler = rot.to_euler('XYZ', prev) if prev else rot.to_euler('XYZ')
        a.keyframe_insert('location', frame=f); a.keyframe_insert('rotation_euler', frame=f); prev = a.rotation_euler.copy()
        PO.setr(per, 'spine_01', x=hunch, frame=f); PO.setr(per, 'spine_02', x=hunch * 0.4, frame=f)
        PO.setr(per, 'neck_01', x=-hunch * 0.6, frame=f); PO.setr(per, 'Head', x=-hunch * 0.3, frame=f)
        PO.upd()
        for side, P_ in (('l', PL), ('r', PR)):
            pp = _wp(P_) + upb * (ank + 0.012)
            hp = a.matrix_world @ PO.pb(per, 'thigh_' + side).head
            m = PO.foot_to(per, side, pp, pole_world=hp + fwd * 0.8 + upb * 0.3, frame=f)
            if m > worst.get(side, (0, 0))[0]:
                worst[side] = (m, f)
            PO.setr(per, 'foot_' + side, x=-6, frame=f)
        for side, Gp in (('l', GL), ('r', GR)):
            sh = a.matrix_world @ PO.pb(per, 'upperarm_' + side).head
            out_ = (BM.to_3x3() @ Vector((0, 1 if side == 'l' else -1, 0))).normalized()
            PO.hand_to(per, side, _wp(Gp) + upb * 0.01, pole_world=sh + out_ * 0.35 - upb * 0.25 - fwd * 0.1, frame=f)
            PO.palm_to(per, side, -upb, frame=f); PO.curl(per, side, 0.75, frame=f)
    for side, (m, f) in worst.items():
        if m > 0.03:
            print('FOOTMISS %s %s %.3f frame %d (pedal out of reach: lower the saddle / smaller bike)' % (per.name, side, m, f))
    if mood:
        expr(per, f0, mood)
    return bike


# ------------------------------------------------------------------------------------------------ park swing
def swing_pivot(swing, seat=0, beam_z=2.18):
    """turn one seat of rk.swing_set into a pendulum: a pivot Empty on the beam above it holds that seat's chains +
    board (chains made matte: no shine). Returns the pivot (rotate it about local X; + = the seat goes to +Y)."""
    nm = '%s_pivot%d' % (swing.name, seat)
    if nm in bpy.data.objects:
        return bpy.data.objects[nm]
    bpy.context.view_layer.update()
    seats = sorted([o for o in swing.children if o.name.startswith('swing_seat')], key=lambda o: o.location.x)
    x = seats[seat].location.x
    pv = _pivot(swing, nm, (x, 0, beam_z))
    bpy.context.view_layer.update()
    chain_m = MT.matte('#8d9195', 0.75, 0.02)
    for o in list(swing.children):
        if o is pv or not (o.name.startswith('chain') or o.name.startswith('swing_seat')):
            continue
        c = o.matrix_world.translation if o.name.startswith('swing_seat') else (o.matrix_world @ Vector(o.bound_box[0]).lerp(Vector(o.bound_box[6]), 0.5))
        if abs((swing.matrix_world.inverted() @ c).x - x) < 0.32:
            W = o.matrix_world.copy(); o.parent = pv; o.matrix_world = W
            if o.name.startswith('chain'):
                o.data.materials.clear(); o.data.materials.append(chain_m)
    return pv


def push_swing(adult, kid, f0, f1, swing, seat=0, amp=22.0, place_adult=True, mood=('joy', 'smile')):
    """park swing: the kid sits on the seat holding both chains and swings like a real pendulum (period from the chain
    length); the adult stands behind and pushes the kid's back each time the swing comes back to their hands.
    swing = the rk.swing_set root ('@swings' in the park room). place_adult: put the adult where the back swing meets
    their hands (else keep where the story put them)."""
    sc = bpy.context.scene
    pv = swing_pivot(swing, seat)
    sc.frame_set(f0); bpy.context.view_layer.update()
    PM = pv.matrix_world.copy(); P3 = PM.to_3x3().normalized()
    Yb = (P3 @ Vector((0, 1, 0))).normalized(); Zw = Vector((0, 0, 1))      # +Y = the back of the swing
    seat_ob = [o for o in pv.children if o.name.startswith('swing_seat')][0]
    seat_top = seat_ob.matrix_world.translation + Zw * 0.02
    L = (PM.translation - seat_top).length
    T = 2 * math.pi * math.sqrt(L / 9.81) * MO.FPS                       # frames per full swing
    # kid: sitting on the board facing -Y (away from the adult), parented to the pivot
    a = kid.arm; scl = a.matrix_world.to_scale().z
    hipz = a.data.bones['thigh_l'].head_local.z * scl
    yaw = math.atan2(-Yb.x, Yb.y)                                           # kit front (-Y local) -> world -Yb
    Mk = Matrix.Translation(seat_top + Zw * 0.05 - Zw * hipz + Yb * 0.02) @ Matrix.Rotation(yaw, 4, 'Z')
    a.matrix_world = Mk; bpy.context.view_layer.update()
    W = a.matrix_world.copy(); a.parent = pv; a.matrix_world = W
    a.keyframe_insert('location', frame=f0); a.keyframe_insert('rotation_euler', frame=f0)
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(kid, 'thigh_' + s, x=88, z=sx * 6, frame=f0); PO.setr(kid, 'calf_' + s, x=70, frame=f0)
        PO.setr(kid, 'foot_' + s, x=-10, frame=f0)
    PO.setr(kid, 'spine_01', x=-4, frame=f0)
    bpy.context.view_layer.update()
    for s in ('l', 'r'):                                                    # hands round the chains, a bit above the shoulder
        sh = a.matrix_world @ PO.pb(kid, 'upperarm_' + s).head
        chains = [o for o in pv.children if o.name.startswith('chain')]
        ch = min(chains, key=lambda o: ((o.matrix_world @ Vector(o.bound_box[0]).lerp(Vector(o.bound_box[6]), 0.5)) - sh).xy.length)
        cx = ch.matrix_world @ Vector(ch.bound_box[0]).lerp(Vector(ch.bound_box[6]), 0.5)
        tgt = Vector((cx.x, cx.y, sh.z - 0.16))                         # chest height, elbows bent (shoulder height = 'wings')
        PO.hand_to(kid, s, tgt, frame=f0); PO.grip(kid, s, 'power', frame=f0); PO.palm_to(kid, s, (tgt - sh).normalized().cross(Zw) if s == 'l' else -(tgt - sh).normalized().cross(Zw), frame=f0, amount=0.5)
    # the swing: theta(f) = amp * sin(phase); starts already moving at f0 (gentle ramp of 1/2 swing)
    def th(f):
        u = (f - f0) / T
        return math.radians(amp) * math.sin(2 * math.pi * u) * (0.55 + 0.45 * ss(0, 0.5, u))
    rx0 = pv.rotation_euler.x
    for f in range(f0, f1 + 2):
        pv.rotation_euler.x = rx0 + th(f); pv.keyframe_insert('rotation_euler', index=0, frame=f)
        PO.setr(kid, 'thigh_l', x=88 - 18 * math.sin(2 * math.pi * (f - f0) / T), z=6, frame=f) if f % 2 == 0 else None   # pump the legs
        PO.setr(kid, 'thigh_r', x=88 - 18 * math.sin(2 * math.pi * (f - f0) / T), z=-6, frame=f) if f % 2 == 0 else None
    # adult behind: where the top of the back swing meets the hands
    back_disp = L * math.sin(math.radians(amp))
    if place_adult:
        ad = adult.arm; ay = math.atan2(-Yb.x, Yb.y)                         # faces -Yb (toward the kid's back; kit front = local -Y)
        pos = Vector((PM.translation.x, PM.translation.y, 0)) + Vector((Yb.x, Yb.y, 0)).normalized() * (back_disp + 0.25)
        ad.location = (pos.x, pos.y, 0); ad.rotation_euler = (0, 0, ay)
        ad.keyframe_insert('location', frame=f0); ad.keyframe_insert('rotation_euler', frame=f0)
    sc.frame_set(f0); bpy.context.view_layer.update()
    ready = {}
    afw = (adult.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    for s, sx in (('l', 1), ('r', -1)):
        sh = adult.arm.matrix_world @ PO.pb(adult, 'upperarm_' + s).head
        alf = (adult.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        ready[s] = sh + afw * 0.32 - Zw * 0.3 + alf * sx * -0.04
    PO.key(adult, ['spine_01', 'neck_01'], f0 - 1)
    for s in ('l', 'r'):                                                    # hands already up and ready on frame 1
        PO.hand_to(adult, s, ready[s], frame=f0 - 1); PO.curl(adult, s, 0.15, frame=f0 - 1)
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        ph = 2 * math.pi * (f - f0) / T
        w = max(0.0, math.sin(ph)) ** 3 * ss(0, 1, (f - f0) / 10.0)          # 1 at the back peak, 0 on the front half
        kfw = (kid.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        klf = (kid.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        back = MO._bw(kid, 'spine_02') if hasattr(MO, '_bw') else kid.arm.matrix_world @ PO.pb(kid, 'spine_02').head
        for s, sx in (('l', 1), ('r', -1)):
            import handling as HA
            on = HA._skin(kid, back + klf * sx * 0.06, -kfw, gap=0.035)
            push = afw * 0.12 * max(0.0, math.cos(ph)) * (1 if math.sin(ph) > 0 else 0)   # arms follow through as it leaves
            PO.hand_to(adult, s, ready[s].lerp(on, w) + push * w, frame=f)
            PO.palm_to(adult, s, afw, frame=f, amount=w); PO.curl(adult, s, 0.15, frame=f)
        PO.setr(adult, 'spine_01', x=6 + 16 * w, frame=f); PO.setr(adult, 'spine_02', x=6 * w, frame=f)   # bends to her low back
    MO.look_at(adult, f0, kid.arm.matrix_world @ PO.pb(kid, 'Head').head, dur=6)
    if mood:
        expr(kid, f0, mood[0]); expr(adult, f0, mood[1])
    return pv


# ------------------------------------------------------------------------------------------------ stroller
def stroller3(name='stroller', loc=(0, 0, 0), rot=0, coll=None, col='#3f6b9a', trim='#efe4cf', canopy=0.7):
    """baby stroller, front = local +X, root on the ground at the middle. Handle bar at x=-0.475, z~1.0 (the
    motions.push_cart defaults). Wheels spin on pivots `<name>_wheel_*`. Seat marker `<name>_seat` (baby's bottom),
    facing +X. canopy 0..1 = how far the hood is pulled forward. Flat matte, no shine."""
    R = G.root(name, loc, rot, coll); R['base'] = name          # markers keep this name if the room renames R
    body, tr, dk = MT.matte(col, 0.8, 0.04), MT.matte(trim, 0.85, 0.03), S('#2b2a29', 0.82)
    fr = MT.matte('#9da2a6', 0.72, 0.02)
    G.rod(R, Vector((-0.475, -0.24, 1.0)), Vector((-0.475, 0.24, 1.0)), 0.018, S('#3a3532', 0.85), 'handle')
    for sy in (-0.22, 0.22):
        G.rod(R, Vector((-0.475, sy, 1.0)), Vector((-0.2, sy, 0.12)), 0.013, fr, 'frame')
        G.rod(R, Vector((-0.33, sy, 0.62)), Vector((0.3, sy, 0.12)), 0.013, fr, 'frame')
    G.box(R, 'tub', (0.46, 0.4, 0.2), body, (0.02, 0, 0.4), bevel=0.04)                # low tub: the baby sits IN it
    G.box(R, 'back', (0.08, 0.38, 0.4), body, (-0.2, 0, 0.66), rot=(0, math.radians(-18), 0), bevel=0.03)
    G.box(R, 'seat_pad', (0.34, 0.34, 0.03), tr, (0.0, 0, 0.51), bevel=0.012)
    for sy in (-0.2, 0.2):
        G.box(R, 'side', (0.4, 0.03, 0.2), body, (0.02, sy, 0.6), bevel=0.012)
    G.box(R, 'footrest', (0.08, 0.34, 0.12), body, (0.25, 0, 0.36), bevel=0.02)
    G.rod(R, Vector((0.16, -0.2, 0.74)), Vector((0.16, 0.2, 0.74)), 0.014, tr, 'bumper')
    b0 = math.radians(165); b1 = b0 - math.radians(60 + 70 * canopy)     # hood: slats on an arc over the seat back
    n = 9
    for k in range(n):
        bb = b0 + (b1 - b0) * k / (n - 1)
        G.box(R, 'hood', (0.075, 0.42, 0.012), body, (-0.12 + 0.27 * math.cos(bb), 0, 0.72 + 0.27 * math.sin(bb)),
              rot=(0, -(bb + math.pi / 2), 0))
    _pivot(R, name + '_seat', (-0.02, 0, 0.54))
    for sx, sy, r_ in ((-0.2, -0.24, 0.11), (-0.2, 0.24, 0.11), (0.3, -0.2, 0.08), (0.3, 0.2, 0.08)):
        W = _pivot(R, '%s_wheel_%s%s' % (name, 'b' if sx < 0 else 'f', 'r' if sy < 0 else 'l'), (sx, sy, r_))
        G.torus(W, 'tire', r_ - 0.015, 0.018, dk, (0, 0, 0), rot=(math.radians(90), 0, 0), seg=28)
        G.cyl(W, 'hubcap', r_ * 0.45, 0.03, tr, (0, 0, 0), rot=(math.radians(90), 0, 0), seg=16)
        G.box(W, 'spokemark', (r_ * 1.5, 0.032, 0.012), tr, (0, 0, 0))
        W['r'] = r_
    return R


def push_stroller(per, f0, f1, path, stroller, baby=None, step=2, mood='soft'):
    """walk behind the stroller pushing it (motions.push_cart: hands on the bar, slight lean), wheels roll with the
    distance, the baby (optional) sits in the seat facing forward, legs out, hands on the bumper."""
    sc = bpy.context.scene
    MO.push_cart(per, f0, f1, path, stroller, step=step)
    wheels = [o for o in stroller.children if o.name.startswith(stroller.get('base', stroller.name) + '_wheel_')]
    prev = None; dist = 0.0
    for f in range(f0, f1 + 9):
        sc.frame_set(f); bpy.context.view_layer.update()
        p = stroller.matrix_world.translation.copy()
        if prev is not None:
            fwd = stroller.matrix_world.to_3x3() @ Vector((1, 0, 0))
            dist += (p - prev).dot(fwd)
        prev = p
        for W in wheels:
            W.rotation_euler = (0, dist / W['r'], 0); W.keyframe_insert('rotation_euler', frame=f)
    if baby is not None:
        seat = _ob(stroller, 'seat'); a = baby.arm
        sc.frame_set(f0); bpy.context.view_layer.update()
        hipz = a.data.bones['thigh_l'].head_local.z * a.matrix_world.to_scale().z
        Ms = seat.matrix_world.copy(); Rs = Ms.to_3x3().normalized() @ Matrix.Rotation(math.radians(90), 3, 'Z')
        a.matrix_world = Matrix.Translation(Ms.translation - (Ms.to_3x3().normalized() @ Vector((0, 0, 1))) * hipz) @ Rs.to_4x4()
        bpy.context.view_layer.update()
        W_ = a.matrix_world.copy(); a.parent = seat; a.matrix_world = W_
        a.keyframe_insert('location', frame=f0); a.keyframe_insert('rotation_euler', frame=f0)
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(baby, 'thigh_' + s, x=80, z=sx * 8, frame=f0); PO.setr(baby, 'calf_' + s, x=30, frame=f0)
        PO.setr(baby, 'spine_01', x=-8, frame=f0)
        bpy.context.view_layer.update()
        bump = [o for o in stroller.children if o.name.startswith('bumper')]
        if bump:
            bc = bump[0].matrix_world @ Vector(bump[0].bound_box[0]).lerp(Vector(bump[0].bound_box[6]), 0.5)
            side = stroller.matrix_world.to_3x3() @ Vector((0, 1, 0))
            for s, sx in (('l', 1), ('r', -1)):
                PO.hand_to(baby, s, bc + side * sx * 0.09 + Vector((0, 0, 0.03)), frame=f0); PO.curl(baby, s, 0.6, frame=f0)
        expr(baby, f0, 'smile')
    if mood:
        expr(per, f0, mood)
    return stroller


# ------------------------------------------------------------------------------------------------ car
def _wheel_frame(wheel):
    """steering wheel torus (rooms_places car cabin): centre, axis (toward the driver), in-plane up, in-plane right,
    radius"""
    bpy.context.view_layer.update()
    M = wheel.matrix_world; R3 = M.to_3x3()
    ax = (R3 @ Vector((0, 0, 1))).normalized()
    if ax.y < 0:
        ax = -ax                                                       # car faces -Y: the driver is on the +Y side
    upv = (Vector((0, 0, 1)) - ax * ax.z).normalized()
    right = upv.cross(ax).normalized()
    rr = max(wheel.dimensions.x, wheel.dimensions.y) / 2 - 0.012
    return M.translation.copy(), ax, upv, right, rr


def drive(per, f0, f1, wheel='wheel', steer=(), mirror=(), mirror_obj='mirror', look_road=True, mood='soft'):
    """seated driver (sit_chair beat first): both hands on the wheel at 9 and 3, the wheel turns with `steer` =
    [(frame, degrees), ...] (+ = left) and the hands ride the rim; `mirror` = frames for a quick glance at the
    rear-view mirror (head turns, ~1 s, back to the road). wheel / mirror_obj = object names in the car rooms."""
    sc = bpy.context.scene
    W = bpy.data.objects[wheel] if isinstance(wheel, str) else wheel
    hub = bpy.data.objects.get('wheel_hub')
    C, ax, upv, right, rr = _wheel_frame(W)
    keys = sorted([(f0, 0.0)] + list(steer) + [(f1, (list(steer)[-1][1] if steer else 0.0))])

    def ang(f):
        for (fa, a0), (fb, a1) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                return math.radians(a0 + (a1 - a0) * ss(0, 1, (f - fa) / max(1, fb - fa)))
        return math.radians(keys[-1][1])
    base = {o: o.matrix_world.copy() for o in (W, hub) if o is not None}
    for f in range(f0, f1 + 1):
        Rot = Matrix.Translation(C) @ Matrix.Rotation(ang(f), 4, ax) @ Matrix.Translation(-C)
        for o, M0 in base.items():
            o.matrix_world = Rot @ M0
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    PO.key(per, MO.ARM_BONES, f0 - 1)
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        a = ang(f)
        for s, base_deg in (('l', 180.0), ('r', 0.0)):                 # 9 and 3 (10-and-2 puts a kit hand at the mouth); `right` = driver's right
            b = math.radians(base_deg) + a                             # hands turn with the wheel (+ = left, CCW)
            rim = C + (right * math.cos(b) + upv * math.sin(b)) * rr
            out = (rim - C).normalized()
            sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + s).head
            PO.hand_to(per, s, rim + ax * 0.03 + out * 0.01, pole_world=sh + out * 0.3 - upv * 0.35 + ax * 0.15, frame=f)
            PO.palm_to(per, s, -ax, frame=f, amount=0.6); PO.curl(per, s, 0.8, frame=f)
    mo = bpy.data.objects.get(mirror_obj)
    for fm in mirror:
        if mo is not None:
            MO.look_at(per, fm, mo.matrix_world.translation, dur=6, hold=12)
    if mood:
        expr(per, f0, mood)
    return W


# ------------------------------------------------------------------------------------------------ step 3, batch 2
def _follow_root(per, f0, f1, target_fn, settle=8):
    """after a walk(): replace the walker's root xy + heading every frame with target_fn(f) -> (xy Vector, fwd Vector)
    (keeps walk's legs, bob and arms). Used to walk beside a moving prop at exactly its speed."""
    sc = bpy.context.scene; a = per.arm; prev = None
    for f in range(f0, f1 + settle + 1):
        sc.frame_set(f)
        z = a.location.z
        xy, fw = target_fn(min(f, f1))
        yaw = math.atan2(fw.x, -fw.y)
        a.location = (xy.x, xy.y, z); r = Euler((0, 0, yaw), 'XYZ')
        if prev is not None:
            while r.z - prev > math.pi: r.z -= 2 * math.pi
            while r.z - prev < -math.pi: r.z += 2 * math.pi
        a.rotation_euler = r; prev = r.z
        a.keyframe_insert('location', frame=f); a.keyframe_insert('rotation_euler', frame=f)


def _bike_frame(bike, f):
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update()
    M = bike.matrix_world
    fw = M.to_3x3() @ Vector((1, 0, 0)); fw.z = 0; fw.normalize()
    return M.translation.copy(), fw, Vector((-fw.y, fw.x, 0))           # pos, forward, left


def walk_s(speed, f0, f, total):
    """motions.walk's own distance along its path at frame f (so a prop can move at exactly the walker's pace)"""
    t = (f - f0) / MO.FPS
    return min(speed * max(t - 0.1, 0) * (0.5 + 0.5 * ss(0, 0.5, t)), total)



def walk_bike(per, f0, f1, bike, path, side='l', ramp=24):
    """walk beside the bike pushing it: the walker walks `path` (motions.walk) and the bike rolls next to them at exactly
    the walker's pace (wheels turn, pedals still); outer hand on its grip, the bike-side hand on the bar.
    `path` = the BIKE's line; the walker keeps 0.42 m to its `side`, level with the handlebars."""
    sc = bpy.context.scene; sx = 1 if side == 'l' else -1
    sp = smooth_path(path); total = sp[1][-1]
    spd = total / max(0.1, (f1 - f0) / MO.FPS - 0.55)
    D = lambda f: walk_s(spd, f0, f, total)
    bike_follow(bike, f0, f1, path, lean=0.0, gear=1e9, dist=D)
    for P_ in (_ob(bike, 'crank'), _ob(bike, 'pedal_l'), _ob(bike, 'pedal_r')):
        if P_.animation_data:
            P_.animation_data_clear()
    wp = []                                                              # the walker's line: offset from the bike's
    for k in range(0, 41):
        p, d = path_at(sp, total * k / 40); lf = Vector((-d.y, d.x, 0))
        q = p + lf * sx * 0.42 + d * 0.42; wp.append((q.x, q.y))
    MO.walk(per, f0, f1, wp, speed=spd, arms=0.0)
    grip = _ob(bike, 'grip_' + side); other = _ob(bike, 'grip_' + ('r' if side == 'l' else 'l'))
    o = 'r' if side == 'l' else 'l'
    for f in range(f0, f1 + 9):                                        # EVERY frame: walk() keys the arms every frame
        sc.frame_set(f); bpy.context.view_layer.update()
        PO.hand_to(per, side, _wp(grip) + Vector((0, 0, 0.01)), frame=f); PO.curl(per, side, 0.75, frame=f)
        PO.hand_to(per, o, _wp(grip).lerp(_wp(other), 0.45) + Vector((0, 0, 0.01)), frame=f); PO.curl(per, o, 0.75, frame=f)
        PO.setr(per, 'spine_01', x=6, frame=f)
    expr(per, f0, 'soft')


def teach_bike(adult, kid, f0, f1, bike, path, let_go=None, ramp=30, side='l', cheer=True):
    """the kid rides (ride_bike, training pace); the adult jogs alongside on the bike's `side`, one hand holding the
    back of the saddle, the other at the kid's back; at `let_go` the adult lets go, slows down and stops, cheering
    while the kid rides on"""
    let_go = let_go or (f0 + (f1 - f0) // 2)
    sx = 1 if side == 'l' else -1
    sp = smooth_path(path); total = sp[1][-1]
    spd = 0.78                                                         # walking pace beside a wobbly first ride (m/s)
    d_lg = walk_s(spd, f0, let_go, 1e9)

    def D(f):                                                          # the bike: the adult's exact pace until let_go,
        if f <= let_go:                                                # then rolls on and brakes at the end
            return walk_s(spd, f0, f, 1e9)
        t = (f - let_go) / MO.FPS; T = (f1 - let_go) / MO.FPS; r = min(1.0, T / 2)
        v = spd
        if t < T - r:
            return d_lg + v * t
        w = min(t, T) - (T - r)                                        # brakes smoothly to a stop
        return d_lg + v * (T - r) + v * (w - w * w / (2 * r))
    ride_bike(kid, f0, f1, bike, path, ramp=ramp, lean=0.6, mood='surprised', dist=D)
    # the adult walks his own line beside the bike and slows to a stop a little after letting go
    stop_d = d_lg + 0.55
    apts = []
    for k in range(0, 31):
        q, dv = path_at(sp, min(total, stop_d) * k / 30); lfv = Vector((-dv.y, dv.x, 0))
        q = q + lfv * sx * 0.34 - dv * 0.22; apts.append((q.x, q.y))
    MO.walk(adult, f0, f1, apts, speed=spd, arms=0.0)
    sad = _ob(bike, 'saddle'); hs = 'l' if side == 'r' else 'r'           # the hand next to the bike
    PO.key(adult, MO.ARM_BONES, f0 - 1)
    for f in range(f0, let_go + 17):                                   # every frame (walk keys arms + spine every frame)
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        w = 1 - ss(let_go, let_go + 16, f)                              # lets go gently (no head snap)
        p, fw, lf = _bike_frame(bike, f)
        sh = adult.arm.matrix_world @ PO.pb(adult, 'upperarm_' + hs).head
        import handling as HA                                          # hand on the kid's back (a kid-size saddle is
        hold = HA._skin(kid, HA._bw(kid, 'spine_02'), -fw, gap=0.035)  # out of reach of the kit's short arms)
        nat = adult.arm.matrix_world @ PO.pb(adult, 'hand_' + hs).head   # where the walk swings the hand (not yet overridden)
        PO.hand_to(adult, hs, nat.lerp(hold, w), frame=f); PO.curl(adult, hs, 0.25 * w, frame=f)
        PO.setr(adult, 'spine_01', x=16 * w, frame=f); PO.setr(adult, 'spine_02', x=6 * w, frame=f)
    stop = f0 + int((stop_d / spd + 0.6) * MO.FPS)                    # about when the walk arrives
    if cheer:
        MO.clap(adult, stop + 2, claps=3)
        expr(adult, stop, 'grin'); expr(kid, let_go + 20, 'grin')
    look = lambda f: kid.arm.matrix_world @ PO.pb(kid, 'Head').head
    # (no look_at here: walk() keys the neck every frame, a look_at on top snaps when the walk takes over)


def kid_in_cart(adult, kid, f0, f1, path, cart, step=2):
    """adult pushes the shopping cart (motions.push_cart); the kid sits in the child seat at the handle end, facing the
    adult, legs through the leg holes, hands on the bar"""
    cs = G.box(cart, 'kid_seat', (0.2, 0.38, 0.03), MT.matte('#d9453a', 0.8, 0.02), (-0.3, 0, 0.82), bevel=0.01)
    bpy.context.scene.frame_set(f0); bpy.context.view_layer.update()
    a = kid.arm; hipz = a.data.bones['thigh_l'].head_local.z * a.matrix_world.to_scale().z
    M = cart.matrix_world
    yaw_l = math.radians(-90)                                          # kit front (-Y) -> cart -X (toward the pusher)
    Mk = M @ Matrix.Translation(Vector((-0.26, 0, 0.85 - hipz))) @ Matrix.Rotation(yaw_l, 4, 'Z')
    a.matrix_world = Mk; bpy.context.view_layer.update()
    W = a.matrix_world.copy(); a.parent = cart; a.matrix_world = W
    a.keyframe_insert('location', frame=f0); a.keyframe_insert('rotation_euler', frame=f0)
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(kid, 'thigh_' + s, x=80, z=sx * 10, frame=f0); PO.setr(kid, 'calf_' + s, x=75, frame=f0)
    MO.push_cart(adult, f0, f1, path, cart, step=step)
    bpy.context.scene.frame_set(f0); bpy.context.view_layer.update()
    bar_y = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    for s, sx in (('l', 1), ('r', -1)):
        bar = cart.matrix_world @ Vector((-0.43, 0, 0.98))
        PO.hand_to(kid, s, bar + bar_y * sx * 0.1, frame=f0); PO.curl(kid, s, 0.7, frame=f0)
    expr(kid, f0, 'smile')


def rock_stroller(per, f0, f1, stroller, amp=0.14, period=40):
    """standing behind the stroller, rocking it gently forward and back (baby asleep); feet stay planted, the arms
    and a little of the body follow the handle"""
    sc = bpy.context.scene
    sc.frame_set(f0); bpy.context.view_layer.update()
    p0 = stroller.location.copy(); fw = stroller.matrix_world.to_3x3() @ Vector((1, 0, 0)); fw.z = 0; fw.normalize()
    sd = Vector((-fw.y, fw.x, 0))
    wheels = [o for o in stroller.children if o.name.startswith(stroller.get('base', stroller.name) + '_wheel_')]
    for f in range(f0, f1 + 1):
        u = math.sin(2 * math.pi * (f - f0) / period) * ss(f0, f0 + 12, f) * (1 - ss(f1 - 12, f1, f))
        stroller.location = p0 + fw * amp * u; stroller.keyframe_insert('location', frame=f)
        for W in wheels:
            W.rotation_euler = (0, amp * u / W['r'], 0); W.keyframe_insert('rotation_euler', frame=f)
    PO.key(per, MO.ARM_BONES + ['spine_01'], f0 - 1)
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        h = stroller.matrix_world @ Vector((-0.475, 0, 1.0))
        u = (stroller.location - p0).dot(fw) / amp
        PO.setr(per, 'spine_01', x=8 + 6 * u, frame=f)
        for s, sx in (('l', 1), ('r', -1)):
            PO.hand_to(per, s, h + sd * sx * 0.19, frame=f); PO.curl(per, s, 0.7, frame=f)
    expr(per, f0, 'soft')


# ------------------------------------------------------------------------------------------------ bands (rope, belt)
def band(name, r=0.012, col='#2b2826', parent=None):
    """a stretchy strap / rope: an Empty whose local Z runs from its origin to the far end (scale z = length) holding
    a unit cylinder. Key it with band_to(b, p0, p1, f)."""
    E = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(E); E.empty_display_size = 0.02
    if parent is not None:
        E.parent = parent
    me = bpy.data.meshes.new(name + '_m'); import bmesh
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r, radius2=r, depth=1.0)
    for v in bm.verts:
        v.co.z += 0.5
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name + '_strap', me); bpy.context.scene.collection.objects.link(ob); ob.parent = E
    me.materials.append(MT.matte(col, 0.85, 0.02))
    return E


def band_to(E, p0, p1, f):
    d = Vector(p1) - Vector(p0); L = max(d.length, 1e-4)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    M = Matrix.Translation(Vector(p0)) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, L, 1))
    if E.parent is not None:
        M = E.parent.matrix_world.inverted() @ M
    loc, rot, sc_ = M.decompose()
    E.location = loc; E.rotation_mode = 'QUATERNION'; E.rotation_quaternion = rot; E.scale = sc_
    for p_ in ('location', 'rotation_quaternion', 'scale'):
        E.keyframe_insert(p_, frame=f)


# ------------------------------------------------------------------------------------------------ slide
def slide_down(kid, f0, slide, dur=34, cheer=True):
    """the kid sits at the top of the park slide (rk.slide), slides down speeding up, legs out along the chute,
    arms up at the bottom. The chute ends are read from the slide's 'chute' part (top = the higher end)."""
    sc = bpy.context.scene; sc.frame_set(f0); bpy.context.view_layer.update()
    ch = [o for o in slide.children if o.name.startswith('chute') and not o.name.startswith('chute_side')][0]
    M = ch.matrix_world; ly = ch.dimensions.y / 2 if ch.dimensions.y > ch.dimensions.x else ch.dimensions.x / 2
    e1, e2 = M @ Vector((0, ly / M.to_scale().y, 0)), M @ Vector((0, -ly / M.to_scale().y, 0))
    tw = slide.matrix_world.translation                                 # the top end is the one at the tower (the root)
    top, bot = (e1, e2) if (e1 - tw).xy.length < (e2 - tw).xy.length else (e2, e1)
    if top.z < bot.z:                                                   # the chute box's local Z may point down:
        top.z, bot.z = bot.z, top.z                                     # heights from the chute's real top / bottom
    nrm = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    if nrm.z < 0:
        nrm = -nrm
    down = (bot - top).normalized()
    hz = Vector((down.x, down.y, 0)).normalized()
    yaw = math.atan2(hz.x, -hz.y)                                       # kit front (-Y) along hz
    pitch = math.asin(max(-1.0, min(1.0, -down.z)))                     # lean back with the chute
    a = kid.arm; hipz = a.data.bones['thigh_l'].head_local.z * a.matrix_world.to_scale().z
    R = Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-pitch * 0.85, 4, 'X')
    start = top + down * 0.18; end = bot - down * 0.12
    prev = None
    v_end = (end - start).length * 2.4 / dur                           # m per frame leaving the chute
    R_ = 14                                                            # run-out frames: glides off and slows down
    def P0(f):
        t = max(0.0, min(1.0, (f - f0) / dur)); u = t * t * (0.6 + 0.4 * t)
        if f > f0 + dur:
            tau = min(R_, f - f0 - dur)
            return end + nrm * 0.02 + hz * v_end * (tau - tau * tau / (2 * R_))
        return start.lerp(end, u) + nrm * 0.02

    def P_(f):                                                         # the bottom of the chute curves out (smoothed)
        if abs(f - (f0 + dur)) > 6:
            return P0(f)
        w = [1, 2, 3, 4, 3, 2, 1]
        return sum((P0(f + k - 3) * w[k] for k in range(7)), Vector()) / sum(w)
    for f in range(1, f0 + dur + R_ + 1):                              # seated at the top from frame 1 (no teleport)
        t = max(0.0, min(1.0, (f - f0) / dur)); u = t * t * (0.6 + 0.4 * t)          # speeds up
        p = P_(f)
        Mk = Matrix.Translation(p - (R.to_3x3() @ Vector((0, 0, hipz)))) @ R
        loc, rot, _ = Mk.decompose()
        a.location = loc; a.rotation_euler = rot.to_euler('XYZ', prev) if prev else rot.to_euler('XYZ'); prev = a.rotation_euler.copy()
        a.keyframe_insert('location', frame=f); a.keyframe_insert('rotation_euler', frame=f)
    for f, k in ((1, 0.0), (f0, 0.0), (f0 + dur - 8, 0.0), (f0 + dur + 10, 1.0)):   # arms up, not too fast
        for s, sx in (('l', 1), ('r', -1)):
            PO.setr(kid, 'thigh_' + s, x=88, z=sx * 6, frame=f); PO.setr(kid, 'calf_' + s, x=6, frame=f)
            PO.setr(kid, 'upperarm_' + s, x=-20 * k + 30 * (1 - k), z=-sx * (70 * k + 10), frame=f)
            PO.setr(kid, 'lowerarm_' + s, x=20, frame=f)
        PO.setr(kid, 'spine_01', x=-6 * k, frame=f)
    if cheer:
        expr(kid, f0, 'surprised'); expr(kid, f0 + dur - 8, 'joy')


# ------------------------------------------------------------------------------------------------ sled
def sled3(name='sled', loc=(0, 0, 0), rot=0, coll=None, col='#c4532f'):
    """wooden sled, front = local +X, curled runners, rope ring at the front (marker `<name>_rope`), seat marker
    `<name>_seat`. Matte."""
    R = G.root(name, loc, rot, coll); R['base'] = name; wd = MT.matte('#b98552', 0.8, 0.05); rn = MT.matte(col, 0.78, 0.03)
    for k in range(5):
        G.box(R, 'slat', (0.95, 0.07, 0.025), wd, (0, -0.16 + k * 0.08, 0.14), bevel=0.006)
    for sy in (-0.17, 0.17):
        G.box(R, 'runner', (0.9, 0.025, 0.03), rn, (-0.02, sy, 0.03), bevel=0.008)
        G.torus(R, 'curl', 0.065, 0.014, rn, (0.43, sy, 0.09), rot=(math.radians(90), 0, 0), seg=16, arc=math.pi)
        for x in (-0.3, 0.0, 0.3):
            G.box(R, 'post', (0.03, 0.025, 0.1), rn, (x, sy, 0.08))
    _pivot(R, name + '_rope', (0.5, 0, 0.14)); _pivot(R, name + '_seat', (-0.12, 0, 0.16))
    return R


def sled_pull(adult, kid, f0, f1, path, sled, rope=1.2, step=1):
    """the adult walks along `path` towing the sled by its rope (right hand behind the hip); the sled follows the
    adult's own track `rope` metres behind; the kid sits on it, legs forward, hands on the slats"""
    sc = bpy.context.scene
    MO.walk(adult, f0, f1, path, arms=0.6)
    a = adult.arm; hist = []
    for f in range(f0, f1 + 9):
        sc.frame_set(f); bpy.context.view_layer.update()
        hist.append(Vector((a.location.x, a.location.y, 0)))
    def behind(i, dist):
        """the point `dist` metres back along the adult's track from sample i"""
        need = dist; j = i
        while j > 0:
            seg = (hist[j] - hist[j - 1]).length
            if seg >= need:
                return hist[j].lerp(hist[j - 1], need / max(seg, 1e-9))
            need -= seg; j -= 1
        return hist[0]
    sc.frame_set(f0); bpy.context.view_layer.update()
    fw0 = Vector((a.matrix_world.to_3x3() @ Vector((0, -1, 0)))); fw0.z = 0; fw0.normalize()
    hist = [hist[0] - fw0 * (rope + 0.6) * (1 - k / 30.0) for k in range(30)] + hist     # a lead-in track behind the start
    off = 30
    rb = band(sled.name + '_cord', r=0.007, col='#e9c46a')
    prev_yaw = None
    for i, f in enumerate(range(f0, f1 + 9)):
        p = behind(i + off, rope + 0.45); q = behind(i + off, rope + 0.75)
        d = (p - q); d = d.normalized() if d.length > 1e-4 else fw0
        yaw = math.atan2(d.y, d.x)
        if prev_yaw is not None:
            while yaw - prev_yaw > math.pi: yaw -= 2 * math.pi
            while yaw - prev_yaw < -math.pi: yaw += 2 * math.pi
        prev_yaw = yaw
        sled.location = (p.x, p.y, sled.location.z); sled.rotation_euler = (0, 0, yaw)
        sled.keyframe_insert('location', frame=f); sled.keyframe_insert('rotation_euler', frame=f)
    PO.key(adult, ['clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r'], f0 - 1)
    for f in range(f0, f1 + 9):                                        # EVERY frame: walk() keys the arms every frame
        sc.frame_set(f); bpy.context.view_layer.update()
        fw = a.matrix_world.to_3x3() @ Vector((0, -1, 0)); lf = a.matrix_world.to_3x3() @ Vector((1, 0, 0))
        hip = a.matrix_world @ PO.pb(adult, 'thigh_r').head
        hand = hip - fw * 0.22 - lf * 0.12 + Vector((0, 0, 0.05))
        PO.hand_to(adult, 'r', hand, frame=f); PO.curl(adult, 'r', 0.85, frame=f)
        sc.frame_set(f); bpy.context.view_layer.update()
        band_to(rb, _wp(_ob(sled, 'rope')), a.matrix_world @ PO.pb(adult, 'hand_r').head, f)
    seat = _ob(sled, 'seat'); k = kid.arm
    sc.frame_set(f0); bpy.context.view_layer.update()
    hipz = k.data.bones['thigh_l'].head_local.z * k.matrix_world.to_scale().z
    Ms = seat.matrix_world; Rs = Ms.to_3x3().normalized() @ Matrix.Rotation(math.radians(90), 3, 'Z')
    k.matrix_world = Matrix.Translation(Ms.translation - Vector((0, 0, hipz))) @ Rs.to_4x4(); bpy.context.view_layer.update()
    W_ = k.matrix_world.copy(); k.parent = seat; k.matrix_world = W_
    k.keyframe_insert('location', frame=f0); k.keyframe_insert('rotation_euler', frame=f0)
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(kid, 'thigh_' + s, x=88, z=sx * 8, frame=f0); PO.setr(kid, 'calf_' + s, x=12, frame=f0)
        PO.setr(kid, 'upperarm_' + s, x=20, z=-sx * 20, frame=f0); PO.setr(kid, 'lowerarm_' + s, x=30, frame=f0)
    expr(kid, f0, 'joy'); expr(adult, f0, 'smile')


# ------------------------------------------------------------------------------------------------ car extras
def wave_from_car(per, f0, side='l', window=None, waves=3, dur=40):
    """seated in the car (sit_chair beat first): turns to the side window and waves out of it"""
    sc = bpy.context.scene; sc.frame_set(f0); bpy.context.view_layer.update()
    a = per.arm; lf = (a.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    head = a.matrix_world @ PO.pb(per, 'Head').head
    tgt = Vector(window) if window is not None else head + lf * (1 if side == 'l' else -1) * 1.5
    MO.look_at(per, f0, tgt, dur=8, hold=dur)
    MO.wave(per, f0 + 4, dur=dur, side=side, waves=waves)
    expr(per, f0 + 4, 'smile')


def buckle_seatbelt(per, f0, out='l', dur=44):
    """seated (sit_chair beat first): the outboard hand reaches up behind the outboard shoulder, takes the belt, pulls
    it down across the chest to the buckle by the inboard hip, clicks it, and the hand goes back to the lap. The belt is
    drawn as two straps that stay on the chest (anchor -> chest -> buckle) plus the lap strap."""
    import handling as HA
    sc = bpy.context.scene; sc.frame_set(f0); bpy.context.view_layer.update()
    a = per.arm; R3 = a.matrix_world.to_3x3()
    fw = (R3 @ Vector((0, -1, 0))).normalized(); lf = (R3 @ Vector((1, 0, 0))).normalized(); upv = Vector((0, 0, 1))
    so = lf if out == 'l' else -lf; inn = 'r' if out == 'l' else 'l'
    sh = a.matrix_world @ PO.pb(per, 'upperarm_' + out).head
    hip_out = a.matrix_world @ PO.pb(per, 'thigh_' + out).head
    hip_in = a.matrix_world @ PO.pb(per, 'thigh_' + inn).head
    anchor = sh + so * 0.14 - fw * 0.12 + upv * 0.12
    lap0 = hip_out + so * 0.12 - fw * 0.05
    buckle = hip_in - so * 0.02 + fw * 0.04 + upv * 0.03                # by the inboard hip, in reach of the far hand
    fa, fb, fc = f0 + 14, f0 + 36, f0 + dur
    chest = HA._skin(per, a.matrix_world @ PO.pb(per, 'spine_03').head, fw, gap=0.015)
    s1, s2, s3 = band(per.name + '_belt1', r=0.02), band(per.name + '_belt2', r=0.02), band(per.name + '_belt3', r=0.02)
    PO.key(per, ['clavicle_' + out, 'upperarm_' + out, 'lowerarm_' + out, 'hand_' + out], f0 - 1)
    for f in range(f0, fc + 16, 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        if f <= fa:                                                   # reach up for the belt
            hp = None; t = ss(f0, fa, f)
        elif f <= fb:                                                 # pull across the chest (an arc over the chest)
            t = ss(fa, fb, f); hp = MO._bez(anchor - fw * 0.0 + fw * 0.08, chest + fw * 0.12, buckle + fw * 0.04, t)
        else:
            hp = buckle + fw * 0.04
        if f <= fa:
            rest_h = a.matrix_world @ PO.pb(per, 'hand_' + out).head if f == f0 else None
            if f == f0:
                h0 = rest_h
            hp = h0.lerp(anchor + fw * 0.08, t)
        if f <= fc:
            if f % 2 == 0 or f in (fa, fb, fc):
                PO.hand_to(per, out, hp, frame=f); PO.curl(per, out, 0.75, frame=f)
        bpy.context.view_layer.update()
        hw = a.matrix_world @ PO.pb(per, 'hand_' + out).head
        if f <= fa:                                                   # belt still parked by the door
            band_to(s1, anchor, anchor - upv * 0.25 + so * 0.03, f); band_to(s2, anchor - upv * 0.25 + so * 0.03, lap0, f)
            band_to(s3, lap0, lap0 + upv * 0.001, f)
        elif f <= fc:                                                 # follows the hand, wraps the chest
            mid = HA._skin(per, (anchor + hw) / 2, fw, gap=0.02) if (anchor + hw).length else chest
            band_to(s1, anchor, mid, f); band_to(s2, mid, hw, f); band_to(s3, lap0, hw, f)
        else:                                                         # buckled
            band_to(s1, anchor, chest, f); band_to(s2, chest, buckle, f); band_to(s3, lap0, buckle, f)
    MO.look_at(per, fa - 4, buckle, dur=8, hold=fc - fa)
    PO.key(per, ['clavicle_' + out, 'upperarm_' + out, 'lowerarm_' + out, 'hand_' + out], fc + 2)
    MO.rest(per, fc + 16, ['clavicle_' + out, 'upperarm_' + out, 'lowerarm_' + out])


MOVES_RIDING = ['ride_bike', 'bike_follow', 'push_swing', 'push_stroller', 'drive', 'walk_bike', 'teach_bike',
                'kid_in_cart', 'rock_stroller', 'slide_down', 'sled_pull', 'wave_from_car', 'buckle_seatbelt']


# ------------------------------------------------------------------------------------------------ trike + scooter
def trike3(name='trike', loc=(0, 0, 0), rot=0, coll=None, paint='#c4322a', s=1.0):
    """toddler tricycle, front = local +X: big front wheel with the pedals on its hub (crank = the front wheel, so
    ride_bike(..., gear=1) pedals it), low saddle, two small rear wheels on one axle. Same pivot / marker names as
    bike3 so ride_bike works unchanged. Matte."""
    R = G.root(name, loc, rot, coll); R['base'] = name          # markers keep this name if the room renames R
    rf, rr = 0.2 * s, 0.13 * s
    TIRE, PAINT, DARK, LIGHT = S('#1d1c1b', 0.85), MT.matte(paint, 0.78, 0.03), S('#2b2a29', 0.8), MT.matte('#efe4cf', 0.8, 0.02)
    XR, XF = -0.32 * s, 0.24 * s
    WR = _pivot(R, name + '_wheel_r', (XR, 0, rr)); WR['r'] = rr
    for sy in (-0.2 * s, 0.2 * s):
        G.torus(WR, 'tire', rr - 0.02 * s, 0.022 * s, TIRE, (0, sy, 0), rot=(math.radians(90), 0, 0), seg=28)
        G.cyl(WR, 'hub', rr * 0.55, 0.03 * s, LIGHT, (0, sy, 0), rot=(math.radians(90), 0, 0), seg=16)
    G.rod(R, Vector((XR, -0.2 * s, rr)), Vector((XR, 0.2 * s, rr)), 0.012 * s, DARK, 'axle')
    HT = Vector((0.16 * s, 0, 0.52 * s)); SEAT = Vector((-0.12 * s, 0, 0.36 * s))
    G.rod(R, Vector((XR, 0, rr + 0.02 * s)), HT, 0.024 * s, PAINT, 'frame')
    G.rod(R, SEAT - Vector((0, 0, 0.06 * s)), SEAT.lerp(HT, 0.0) - Vector((0.02, 0, 0.14)) * s, 0.02 * s, PAINT, 'seatpost')
    G.box(R, 'saddle', (0.16 * s, 0.13 * s, 0.05 * s), S('#2b2522', 0.8), SEAT, bevel=0.02 * s)
    _pivot(R, name + '_saddle', SEAT + Vector((-0.01, 0, 0.03)) * s)
    ST = _pivot(R, name + '_steer', (XF, 0, rf))
    G.rod(ST, Vector((0, 0, 0)), HT - Vector((XF, 0, rf)) + Vector((0, 0, 0.14 * s)), 0.02 * s, PAINT, 'fork')
    WF = _pivot(ST, name + '_wheel_f', (0, 0, 0)); WF['r'] = rf
    G.torus(WF, 'tire', rf - 0.02 * s, 0.026 * s, TIRE, (0, 0, 0), rot=(math.radians(90), 0, 0), seg=36)
    G.cyl(WF, 'hub', rf * 0.6, 0.04 * s, LIGHT, (0, 0, 0), rot=(math.radians(90), 0, 0), seg=20)
    top = HT - Vector((XF, 0, rf)) + Vector((-0.06, 0, 0.16)) * s
    G.rod(ST, top + Vector((0, -0.17, 0)) * s, top + Vector((0, 0.17, 0)) * s, 0.012 * s, DARK, 'bar')
    for sd, side in ((-1, 'r'), (1, 'l')):
        g = top + Vector((-0.08, sd * 0.17, 0)) * s
        G.rod(ST, top + Vector((0, sd * 0.17, 0)) * s, g, 0.02 * s, S('#e9c46a', 0.8), 'grip')
        _pivot(ST, name + '_grip_' + side, (top + Vector((0, sd * 0.17, 0)) * s).lerp(g, 0.5))   # middle of the grip
    CR = _pivot(ST, name + '_crank', (0, 0, 0))                         # the front hub
    L = 0.08 * s
    for side, sd, ang in (('r', -1, 0.0), ('l', 1, math.pi)):
        end = Vector((L * math.cos(ang), sd * 0.07 * s, L * math.sin(ang)))
        G.rod(CR, Vector((0, sd * 0.05 * s, 0)), end, 0.009 * s, DARK, 'crank_arm')
        PD = _pivot(CR, name + '_pedal_' + side, end + Vector((0, sd * 0.03 * s, 0)))
        G.box(PD, 'pedal', (0.07 * s, 0.05 * s, 0.02 * s), S('#e9c46a', 0.8), (0, 0, 0))
    R['bike_r'] = rf; R['bike_s'] = s * 0.6
    return R


def scooter3(name='scooter', loc=(0, 0, 0), rot=0, coll=None, paint='#2f9a8a', s=1.0):
    """kick scooter, front = local +X: low deck (marker `<name>_deck` = standing spot, `<name>_deck_back`), steering
    stem with a T bar (grips), two small wheels. Uses bike_follow's pivots (crank/pedals are hidden stubs). Matte."""
    R = G.root(name, loc, rot, coll); R['base'] = name; r = 0.07 * s
    TIRE, PAINT, DARK = S('#1d1c1b', 0.85), MT.matte(paint, 0.78, 0.03), S('#2b2a29', 0.8)
    WR = _pivot(R, name + '_wheel_r', (-0.36 * s, 0, r)); WR['r'] = r
    G.cyl(WR, 'wheel', r, 0.035 * s, TIRE, (0, 0, 0), rot=(math.radians(90), 0, 0), seg=20)
    G.box(R, 'deck', (0.6 * s, 0.13 * s, 0.03 * s), PAINT, (0, 0, 0.09 * s), bevel=0.01)
    G.box(R, 'grip_tape', (0.5 * s, 0.11 * s, 0.004), S('#2a2a2a', 0.9), (0.0, 0, 0.107 * s))
    _pivot(R, name + '_deck', (0.08 * s, 0, 0.11 * s)); _pivot(R, name + '_deck_back', (-0.18 * s, 0, 0.11 * s))
    _pivot(R, name + '_saddle', (0.0, 0, 0.11 * s))
    ST = _pivot(R, name + '_steer', (0.34 * s, 0, r), (0, math.radians(-12), 0))
    WF = _pivot(ST, name + '_wheel_f', (0, 0, 0)); WF['r'] = r
    G.cyl(WF, 'wheel', r, 0.035 * s, TIRE, (0, 0, 0), rot=(math.radians(90), 0, 0), seg=20)
    H = 0.82 * s
    G.rod(ST, Vector((0, 0, 0)), Vector((0, 0, H)), 0.02 * s, PAINT, 'stem')
    G.rod(ST, Vector((0, -0.22 * s, H)), Vector((0, 0.22 * s, H)), 0.014 * s, DARK, 'bar')
    for sd, side in ((-1, 'r'), (1, 'l')):
        G.rod(ST, Vector((0, sd * 0.15 * s, H)), Vector((0, sd * 0.23 * s, H)), 0.022 * s, S('#e9c46a', 0.8), 'grip')
        _pivot(ST, name + '_grip_' + side, (0, sd * 0.19 * s, H))
    CR = _pivot(R, name + '_crank', (0, 0, 0.09 * s))
    for side in ('l', 'r'):
        _pivot(CR, name + '_pedal_' + side, (0, 0, 0))
    R['bike_r'] = r; R['bike_s'] = s
    return R


def ride_scooter(per, f0, f1, scooter, path, kick=20, ramp=24, z=0.0, foot='l'):
    """kick scooter: the `foot` foot stands on the deck, the other one pushes off the ground every `kick` frames (the
    pushing foot holds its ground spot while the scooter rolls on, lifts, comes back to the deck); hands on the bar,
    a little forward lean, knees soft"""
    sc = bpy.context.scene
    bike_follow(scooter, f0, f1, path, ramp=ramp, lean=0.4, gear=1e9, max_steer=15, z=z)
    for nm in ('crank', 'pedal_l', 'pedal_r'):
        o = _ob(scooter, nm)
        if o.animation_data:
            o.animation_data_clear()
    deck, back = _ob(scooter, 'deck'), _ob(scooter, 'deck_back')
    GL, GR = _ob(scooter, 'grip_l'), _ob(scooter, 'grip_r')
    a = per.arm; B = a.data.bones; scl = a.matrix_world.to_scale().z
    ank = B['foot_l'].head_local.z * scl; hipz = B['thigh_l'].head_local.z * scl
    kf = 'r' if foot == 'l' else 'l'
    PO.key(per, MO.SPINE + MO.LEG_BONES + MO.ARM_BONES, f0 - 1)
    prev = None; plant = None
    for f in range(f0 - 1, f1 + 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        BM = scooter.matrix_world; fwd = (BM.to_3x3() @ Vector((1, 0, 0))).normalized(); lft = Vector((-fwd.y, fwd.x, 0))
        dk = _wp(deck); sx = 1 if foot == 'l' else -1
        Rr = BM.to_3x3().normalized() @ Matrix.Rotation(math.radians(90), 3, 'Z')
        loc = dk - fwd * 0.04 + lft * sx * -0.02 + Vector((0, 0, -0.03))     # standing over the deck, knee soft
        a.location = loc; r = Rr.to_euler('XYZ', prev) if prev else Rr.to_euler('XYZ'); a.rotation_euler = r; prev = r.copy()
        a.keyframe_insert('location', frame=f); a.keyframe_insert('rotation_euler', frame=f)
        PO.setr(per, 'spine_01', x=8, frame=f); PO.setr(per, 'neck_01', x=-4, frame=f)
        PO.upd()
        PO.foot_to(per, foot, dk + lft * sx * 0.03 + Vector((0, 0, ank)), pole_world=a.matrix_world @ PO.pb(per, 'thigh_' + foot).head + fwd * 0.8, frame=f)
        ks = f0 + 7; nk = max(0, (f1 - ramp - ks) // kick)                 # whole kicks only: start + end on the deck
        u = ((f - ks) % kick) / kick; moving = ks <= f < ks + nk * kick
        rest_spot = _wp(back) - lft * sx * 0.03 + Vector((0, 0, ank + 0.02))
        if moving and u < 0.45 and plant is None:                      # the landing spot, fixed on the ground
            plant = dk - fwd * 0.02 - lft * sx * 0.14
            plant.z = z + ank
        if moving and u < 0.15:                                        # step down off the deck
            k = ss(0, 1, u / 0.15); tgt = rest_spot.lerp(plant, k) + Vector((0, 0, 0.04 * math.sin(math.pi * k)))
        elif moving and u < 0.45:                                      # push: the foot holds its ground spot
            tgt = plant
        elif moving and u < 0.8:                                       # swing back up to the deck, lifted
            k = ss(0, 1, (u - 0.45) / 0.35); tgt = plant.lerp(rest_spot, k) + Vector((0, 0, 0.07 * math.sin(math.pi * k)))
            if u > 0.75:
                plant = None
        else:
            tgt = rest_spot; plant = None
        PO.foot_to(per, kf, tgt, pole_world=a.matrix_world @ PO.pb(per, 'thigh_' + kf).head + fwd * 0.8, frame=f)
        for s, Gp in (('l', GL), ('r', GR)):
            sh = a.matrix_world @ PO.pb(per, 'upperarm_' + s).head
            PO.hand_to(per, s, _wp(Gp), pole_world=sh + (lft if s == 'l' else -lft) * 0.3 - Vector((0, 0, 0.3)), frame=f)
            PO.curl(per, s, 0.8, frame=f)
    expr(per, f0, 'grin')


MOVES_RIDING += ['ride_scooter']
