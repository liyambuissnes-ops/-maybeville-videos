"""Hard-surface props, NO CLAY (Dec 4 rules): clean edges, small 3-8 mm bevels, real construction details,
matte master materials with texture. Every fn(name, loc, rot, coll, **opts) -> root Empty, facing -Y.
couch2, armchair2, side_table2, frame2, wall_shelf2, floor_lamp2, door_frame2, switch2, outlet2, baseboard2"""
import math, random
import bpy
from mathutils import Vector
import geo as G
import mats as MT

BEV = 0.006        # default small crisp bevel


def _r(name, loc, rot, coll):
    return G.root(name, loc, rot, coll)


def piping(R, p0, p1, m, r=0.006):
    return G.rod(R, p0, p1, r, m, 'piping', seg=8)


def couch2(name='couch', loc=(0, 0, 0), rot=0, coll=None, colour='#2f5a3a', width=2.0, seats=2, leg_wood='#5a3a22',
           pillows=None, ribs=True):
    """the controller-reel couch: crisp frame, flat-top seat cushions with piping, back cushions, boxy arms, wood legs,
    corduroy ribs. Seat height 0.44 m, depth 0.9 m."""
    R = _r(name, loc, rot, coll)
    fab = MT.corduroy(colour, ribs=70.0) if ribs else MT.weave(colour)
    dark = MT.matte(colour, 0.9)
    wood = MT.matte(leg_wood, 0.6)
    w, d = width, 0.9
    legh, baseh = 0.08, 0.2
    zb = legh + baseh                                     # top of the base frame
    G.box(R, 'base', (w, d, baseh), fab, (0, 0, legh + baseh / 2), bevel=BEV)
    G.box(R, 'back_frame', (w, 0.16, 0.62), fab, (0, d / 2 - 0.08, zb + 0.31 - 0.04), bevel=0.012, seg=2)
    for sx in (-1, 1):
        G.box(R, 'arm', (0.17, d, 0.3), fab, (sx * (w / 2 - 0.085), 0, zb + 0.15), bevel=0.025, seg=3)
        G.box(R, 'arm_front', (0.18, 0.02, 0.5), dark, (sx * (w / 2 - 0.085), -d / 2 - 0.004, legh + 0.25), bevel=0.004)
        for sy in (-1, 1):
            G.cyl(R, 'leg', 0.024, legh, wood, (sx * (w / 2 - 0.09), sy * (d / 2 - 0.09), 0), r2=0.018, seg=10)
    inner = w - 0.34; cw = inner / seats
    for i in range(seats):
        x = -inner / 2 + cw * (i + 0.5)
        cd = d - 0.26; z = zb + 0.07
        G.box(R, 'seat', (cw - 0.012, cd, 0.14), fab, (x, -0.13 + 0.0, z), bevel=0.018, seg=3)
        for zz in (z + 0.07, z - 0.07):                     # piping along the front edges, top and bottom
            piping(R, (x - cw / 2 + 0.02, -0.13 - cd / 2, zz), (x + cw / 2 - 0.02, -0.13 - cd / 2, zz), dark)
        bk = G.box(R, 'back', (cw - 0.012, 0.18, 0.42), fab, (x, d / 2 - 0.25, zb + 0.14 + 0.21), rot=(math.radians(-9), 0, 0), bevel=0.025, seg=3)
    for i, pc in enumerate(pillows or ()):
        sx = -1 if i == 0 else 1
        G.box(R, 'pillow', (0.36, 0.12, 0.34), MT.weave(pc), (sx * (w / 2 - 0.4), d / 2 - 0.38, zb + 0.36), rot=(math.radians(-14), 0, math.radians(sx * 8)), bevel=0.04, seg=3)
    return R


def side_table2(name='side_table', loc=(0, 0, 0), rot=0, coll=None, wood='#7a4a2a', h=0.55, w=0.45):
    R = _r(name, loc, rot, coll); m = MT.wood(wood, '#9a6438', 7)
    G.box(R, 'top', (w, w, 0.035), m, (0, 0, h - 0.0175), bevel=0.004)
    G.box(R, 'apron', (w - 0.05, w - 0.05, 0.07), m, (0, 0, h - 0.07), bevel=0.003)
    G.box(R, 'shelf', (w - 0.06, w - 0.06, 0.02), m, (0, 0, 0.16), bevel=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(R, 'leg', (0.035, 0.035, h - 0.035), m, (sx * (w / 2 - 0.035), sy * (w / 2 - 0.035), (h - 0.035) / 2), bevel=0.003)
    G.box(R, 'drawer_front', (w - 0.08, 0.008, 0.05), MT.matte(wood, 0.7), (0, -w / 2 + 0.02, h - 0.07), bevel=0.002)
    G.cyl(R, 'knob', 0.011, 0.016, MT.metal('#c9a45a', 0.4), (0, -w / 2 + 0.012, h - 0.07), rot=(math.radians(90), 0, 0), seg=10)
    return R


def frame2(name='frame', loc=(0, 0, 0), rot=0, coll=None, w_=0.42, h_=0.32, picture='landscape', moulding='#6a4024', mat_border=True, seed=0):
    """picture frame with a real moulding profile (outer rim + inner step) and a cream mat; hangs on a wall at loc (faces -Y)"""
    import props as P
    R = _r(name, loc, rot, coll); fm = MT.wood(moulding, '#835232', 14)
    t, dpt = 0.035, 0.03
    for (sx, sz, ww, hh) in ((0, 1, w_ + 2 * t, t), (0, -1, w_ + 2 * t, t), (1, 0, t, h_), (-1, 0, t, h_)):
        G.box(R, 'moulding', (ww, dpt, hh), fm, (sx * (w_ / 2 + t / 2), -dpt / 2, sz * (h_ / 2 + t / 2)), bevel=0.004)
        G.box(R, 'lip', (ww if sx == 0 else t * 0.35, 0.008, hh * 0.35 if sx == 0 else hh), fm,
              (sx * (w_ / 2 + t * 0.15) if sx else 0, -dpt - 0.002, sz * (h_ / 2 + t * 0.15) if sz else 0), bevel=0.002)
    inset = 0.04 if mat_border else 0.0
    G.box(R, 'mat', (w_, 0.006, h_), MT.matte('#efe6d2', 0.9), (0, -0.012, 0))
    img = P._paint(picture, 192, int(192 * h_ / w_), seed)
    G.plane(R, 'pic', w_ - 2 * inset, h_ - 2 * inset, MT.image_mat(name + '_pic_' + picture + str(seed), img, img.shape[1], img.shape[0], 0.9, alpha=False), (0, -0.0158, 0))
    return R


def wall_shelf2(name='wall_shelf', loc=(0, 0, 0), rot=0, coll=None, w=0.8, wood='#7a4a2a', books=6, seed=3):
    """floating wall shelf with brackets + a row of books + a small object (loc = on the wall, shelf top height)"""
    R = _r(name, loc, rot, coll); m = MT.wood(wood, '#9a6438', 7)
    G.box(R, 'board', (w, 0.2, 0.03), m, (0, -0.1, -0.015), bevel=0.003)
    for sx in (-1, 1):
        G.box(R, 'bracket', (0.02, 0.15, 0.12), MT.matte('#2b2522', 0.6), (sx * (w / 2 - 0.08), -0.075, -0.09), bevel=0.002)
    rnd = random.Random(seed); x = -w / 2 + 0.06
    cols = ['#b8322a', '#c94a3c', '#2f4f6f', '#e9c46a', '#5c8f55', '#efe3c8']
    for i in range(books):
        t = rnd.uniform(0.03, 0.05); h = rnd.uniform(0.18, 0.25)
        G.box(R, 'book', (t, 0.15, h), MT.matte(rnd.choice(cols), 0.8), (x + t / 2, -0.1, h / 2), bevel=0.003)
        G.box(R, 'spine_band', (t + 0.001, 0.002, 0.012), MT.matte('#e9d9a8', 0.7), (x + t / 2, -0.176, h * 0.75))
        x += t + 0.003
    G.cyl(R, 'vase', 0.05, 0.14, MT.matte('#d9a52a', 0.7), (w / 2 - 0.12, -0.1, 0), r2=0.035, seg=16)
    return R


def floor_lamp2(name='floor_lamp', loc=(0, 0, 0), rot=0, coll=None, shade='#efe2c4', on=True, power=45):
    R = _r(name, loc, rot, coll); met = MT.metal('#3a3330', 0.45)
    G.cyl(R, 'base', 0.15, 0.025, met, (0, 0, 0), seg=24)
    G.rod(R, (0, 0, 0.025), (0, 0, 1.42), 0.011, met, seg=10)
    sh = MT.emission(shade, 1.8) if on else MT.weave(shade)
    G.cyl(R, 'shade', 0.21, 0.3, sh, (0, 0, 1.32), r2=0.14, cap=False, seg=28)
    G.torus(R, 'shade_rim', 0.21, 0.004, met, (0, 0, 1.32), seg=28, rseg=4); G.torus(R, 'shade_rim', 0.14, 0.004, met, (0, 0, 1.62), seg=28, rseg=4)
    if on:
        G.point_light(R, name + '_light', (0, 0, 1.45), power, (1.0, 0.7, 0.42), 0.08)
    return R


def door_opening2(R, x, wall_y, w=0.9, h=2.05, trim='#f2ead8', light=True, coll=None):
    """door casing (moulding on both sides + head) around an opening in a back wall; warm lit hallway behind"""
    tm = MT.matte(trim, 0.6)
    for sx in (-1, 1):
        G.box(R, 'casing', (0.08, 0.03, h + 0.04), tm, (x + sx * (w / 2 + 0.04), wall_y - 0.065, (h + 0.04) / 2), bevel=0.004)
        G.box(R, 'jamb', (0.02, 0.14, h), tm, (x + sx * (w / 2 - 0.01), wall_y, h / 2))
    G.box(R, 'head', (w + 0.2, 0.035, 0.1), tm, (x, wall_y - 0.065, h + 0.05), bevel=0.004)
    G.box(R, 'jamb_top', (w, 0.14, 0.02), tm, (x, wall_y, h - 0.01))
    # hallway behind: walls + floor + warm light
    hall = MT.painted_wall('#e8cf9e')
    G.box(R, 'hall_back', (w + 1.0, 0.05, 2.5), hall, (x + 0.3, wall_y + 1.4, 1.25))
    G.box(R, 'hall_side', (0.05, 1.4, 2.5), hall, (x - w / 2 - 0.2, wall_y + 0.7, 1.25))
    G.box(R, 'hall_floor', (w + 1.0, 1.5, 0.02), MT.floor_planks('#9a6a3e', '#b9844f'), (x + 0.3, wall_y + 0.7, -0.01))
    if light:
        G.area_light(R, 'hall_sun', (x + 0.5, wall_y + 0.6, 2.3), 90, 0.6, (1.0, 0.82, 0.58), rot=(math.radians(28), math.radians(-20), 0))


def switch2(R, x, z, wall_y):
    G.box(R, 'switch_plate', (0.08, 0.012, 0.12), MT.matte('#f4efe4', 0.5), (x, wall_y - 0.006, z), bevel=0.002)
    G.box(R, 'switch_rocker', (0.02, 0.01, 0.04), MT.matte('#e9e2d2', 0.5), (x, wall_y - 0.014, z), bevel=0.002)


def outlet2(R, x, z, wall_y):
    G.box(R, 'outlet_plate', (0.075, 0.012, 0.11), MT.matte('#f4efe4', 0.5), (x, wall_y - 0.006, z), bevel=0.002)
    for dz in (0.022, -0.022):
        for dx in (-0.01, 0.01):
            G.box(R, 'slot', (0.004, 0.004, 0.012), MT.matte('#2b2522', 0.6), (x + dx, wall_y - 0.0125, z + dz))


def baseboard2(R, x0, x1, wall_y, h=0.1, colour='#f2ead8'):
    G.box(R, 'baseboard', (x1 - x0, 0.02, h), MT.matte(colour, 0.55), ((x0 + x1) / 2, wall_y - 0.01, h / 2), bevel=0.003)
    G.box(R, 'baseboard_cap', (x1 - x0, 0.026, 0.014), MT.matte(colour, 0.55), ((x0 + x1) / 2, wall_y - 0.013, h), bevel=0.003)


# ============================================================ KITCHEN + DINING (Dec 4, no clay)
def _handle(R, x, y, z, m, vertical=False, L=0.12):
    """bar pull on two standoffs"""
    if vertical:
        G.rod(R, (x, y - 0.025, z - L / 2), (x, y - 0.025, z + L / 2), 0.006, m, 'pull', seg=10)
        for dz in (-L / 2 + 0.01, L / 2 - 0.01):
            G.rod(R, (x, y, z + dz), (x, y - 0.025, z + dz), 0.004, m, 'standoff', seg=8)
    else:
        G.rod(R, (x - L / 2, y - 0.025, z), (x + L / 2, y - 0.025, z), 0.006, m, 'pull', seg=10)
        for dx in (-L / 2 + 0.01, L / 2 - 0.01):
            G.rod(R, (x + dx, y, z), (x + dx, y - 0.025, z), 0.004, m, 'standoff', seg=8)


def _door_panel(R, x, z, w, h, y, m, trim):
    """shaker door: flat slab + raised frame rails/stiles"""
    G.box(R, 'door', (w - 0.006, 0.02, h - 0.006), m, (x, y - 0.01, z), bevel=0.003)
    rw = 0.055
    for sz in (-1, 1):
        G.box(R, 'rail', (w - 0.006, 0.008, rw), trim, (x, y - 0.024, z + sz * (h / 2 - rw / 2 - 0.003)), bevel=0.002)
    for sx in (-1, 1):
        G.box(R, 'stile', (rw, 0.008, h - 2 * rw - 0.006), trim, (x + sx * (w / 2 - rw / 2 - 0.003), y - 0.024, z), bevel=0.002)


def counter2(name='counter', loc=(0, 0, 0), rot=0, coll=None, w=1.8, colour='#3f6b4e', top='#e9dfcc', sink=False, drawers=True):
    """base cabinets (0.9 m high, 0.6 deep): toe kick, shaker doors, drawer row, brass pulls, thick worktop"""
    R = _r(name, loc, rot, coll)
    cab = MT.matte(colour, 0.8); trim = MT.matte(colour, 0.75, 0.03); brass = MT.metal('#c9a45a', 0.35)
    G.box(R, 'carcass', (w, 0.56, 0.8), cab, (0, 0.02, 0.5), bevel=0.003)
    G.box(R, 'toe_kick', (w - 0.02, 0.5, 0.1), MT.matte('#2b2522', 0.7), (0, 0.06, 0.05))
    G.box(R, 'worktop', (w + 0.02, 0.63, 0.04), MT.matte(top, 0.55, 0.04), (0, 0.0, 0.92), bevel=0.004, seg=3)
    n = max(1, round(w / 0.6)); dw = w / n
    for i in range(n):
        x = -w / 2 + dw * (i + 0.5)
        if drawers:
            _door_panel(R, x, 0.8, dw, 0.18, -0.26, cab, trim); _handle(R, x, -0.29, 0.8, brass)
            _door_panel(R, x, 0.4, dw, 0.58, -0.26, cab, trim); _handle(R, x + dw * 0.35 * (1 if i % 2 else -1), -0.29, 0.6, brass, vertical=True, L=0.1)
        else:
            _door_panel(R, x, 0.5, dw, 0.78, -0.26, cab, trim); _handle(R, x + dw * 0.35, -0.29, 0.75, brass, vertical=True)
    if sink:
        st = MT.metal('#c7cacd', 0.28)
        G.box(R, 'sink_rim', (0.56, 0.42, 0.006), st, (0, 0.02, 0.943), bevel=0.003)
        G.box(R, 'sink_bowl', (0.5, 0.36, 0.005), MT.matte('#8f9396', 0.4), (0, 0.02, 0.941))
        G.cyl(R, 'tap_base', 0.022, 0.03, st, (0, 0.24, 0.94), seg=16)
        G.tube(R, [(0, 0.24, 0.97), (0, 0.24, 1.2), (0, 0.18, 1.25), (0, 0.1, 1.2)], 0.012, st, 'tap')
        for sx in (-1, 1):
            G.cyl(R, 'tap_knob', 0.016, 0.03, st, (sx * 0.08, 0.24, 0.94), seg=12)
    return R


def upper_cab2(name='upper', loc=(0, 0, 0), rot=0, coll=None, w=1.2, h=0.7, colour='#efe6d2'):
    """wall cabinets (loc = on the wall, bottom edge height), with crown moulding"""
    R = _r(name, loc, rot, coll); cab = MT.matte(colour, 0.8); brass = MT.metal('#c9a45a', 0.35)
    G.box(R, 'carcass', (w, 0.33, h), cab, (0, -0.165, h / 2), bevel=0.003)
    G.box(R, 'crown', (w + 0.05, 0.37, 0.04), cab, (0, -0.18, h + 0.02), bevel=0.006, seg=3)
    G.box(R, 'light_rail', (w, 0.34, 0.02), cab, (0, -0.17, -0.01), bevel=0.003)
    n = max(1, round(w / 0.4)); dw = w / n
    for i in range(n):
        x = -w / 2 + dw * (i + 0.5)
        _door_panel(R, x, h / 2, dw, h - 0.01, -0.33, cab, cab)
        _handle(R, x + dw * 0.35 * (1 if i % 2 else -1), -0.355, 0.1, brass, vertical=True, L=0.09)
    return R


def fridge2(name='fridge', loc=(0, 0, 0), rot=0, coll=None, colour='#e8e2d4', magnets=True):
    """retro fridge 0.7 x 0.7 x 1.75: rounded corners, freezer split, long chrome handles, magnets + drawing"""
    R = _r(name, loc, rot, coll); body = MT.matte(colour, 0.45, 0.02); chrome = MT.metal('#c7cacd', 0.25)
    G.box(R, 'body', (0.7, 0.68, 1.7), body, (0, 0, 0.9), bevel=0.04, seg=4)
    G.box(R, 'feet', (0.64, 0.6, 0.05), MT.matte('#2b2522', 0.7), (0, 0, 0.025))
    G.box(R, 'gap', (0.66, 0.004, 0.006), MT.matte('#2b2522', 0.7), (0, -0.341, 1.28))
    G.box(R, 'gasket_l', (0.006, 0.004, 1.6), MT.matte('#d8d1c0', 0.6), (-0.33, -0.341, 0.9))
    for z0, z1 in ((1.32, 1.6), (0.55, 1.2)):
        G.rod(R, (0.29, -0.37, z0), (0.29, -0.37, z1), 0.011, chrome, 'handle', seg=12)
        for z in (z0 + 0.02, z1 - 0.02):
            G.rod(R, (0.29, -0.34, z), (0.29, -0.37, z), 0.007, chrome, 'standoff', seg=8)
    G.box(R, 'badge', (0.1, 0.004, 0.02), chrome, (-0.2, -0.342, 1.22), bevel=0.002)
    if magnets:
        import props as P
        img = P._paint('family', 96, 128, 4)
        G.plane(R, 'drawing', 0.2, 0.27, MT.image_mat(name + '_drawing', img, img.shape[1], img.shape[0], 0.9, alpha=False), (-0.08, -0.3425, 0.95), rot=(math.radians(90), 0, math.radians(4)))
        for (x, z, c) in ((-0.15, 1.07, '#e8475f'), (0.0, 1.07, '#5fb0e8'), (-0.22, 0.7, '#f2c94c'), (0.12, 1.45, '#5fd36a')):
            G.cyl(R, 'magnet', 0.014, 0.01, MT.matte(c, 0.5), (x, -0.345, z), rot=(math.radians(90), 0, 0), seg=12)
    return R


def stove2(name='stove', loc=(0, 0, 0), rot=0, coll=None, colour='#e8e2d4', on=False):
    """freestanding range 0.76 wide: oven door + window, knob row, 4 cast-iron grates"""
    R = _r(name, loc, rot, coll); body = MT.matte(colour, 0.45, 0.02); dark = MT.matte('#1f1c1a', 0.6); chrome = MT.metal('#c7cacd', 0.25)
    G.box(R, 'body', (0.76, 0.64, 0.9), body, (0, 0, 0.45), bevel=0.01, seg=3)
    G.box(R, 'top', (0.76, 0.64, 0.02), MT.matte('#2b2826', 0.5), (0, 0, 0.91), bevel=0.004)
    G.box(R, 'backguard', (0.76, 0.06, 0.14), body, (0, 0.29, 0.99), bevel=0.008)
    G.box(R, 'oven_door', (0.66, 0.02, 0.5), body, (0, -0.33, 0.4), bevel=0.006)
    G.box(R, 'window', (0.42, 0.004, 0.22), MT.glass() if hasattr(MT, 'glass') else dark, (0, -0.342, 0.44), bevel=0.01)
    G.box(R, 'window_back', (0.42, 0.003, 0.22), dark, (0, -0.336, 0.44))
    G.rod(R, (-0.28, -0.37, 0.69), (0.28, -0.37, 0.69), 0.011, chrome, 'oven_handle', seg=12)
    for i in range(5):
        G.cyl(R, 'knob', 0.022, 0.025, dark, (-0.26 + i * 0.13, -0.33, 0.8), rot=(math.radians(90), 0, 0), seg=14)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * 0.18, sy * 0.14, 0.925)
            G.cyl(R, 'burner', 0.045, 0.012, dark, c, seg=16)
            for a in (0, 90):
                G.box(R, 'grate', (0.2, 0.012, 0.012), dark, (c[0], c[1], c[2] + 0.02), rot=(0, 0, math.radians(a)))
            if on and sx < 0 and sy < 0:
                G.torus(R, 'flame', 0.04, 0.006, MT.emission('#3f8cff', 6), (c[0], c[1], c[2] + 0.016), seg=16, rseg=4)
    return R


def dining_table2(name='table', loc=(0, 0, 0), rot=0, coll=None, w=1.4, d=0.85, wood='#8a5530', cloth=None):
    """4-leg wood table 0.75 h: thick top with chamfer, apron, tapered legs; optional gingham cloth runner"""
    R = _r(name, loc, rot, coll); m = MT.wood(wood, '#94592f', 14)
    G.box(R, 'top', (w, d, 0.035), m, (0, 0, 0.7325), bevel=0.006, seg=2)
    G.box(R, 'apron', (w - 0.12, d - 0.12, 0.09), m, (0, 0, 0.67), bevel=0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.cyl(R, 'leg', 0.03, 0.715, m, (sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), 0), r2=0.022, seg=12)
    if cloth:
        G.box(R, 'runner', (w * 0.4, d + 0.06, 0.003), MT.gingham('#f4efe4', cloth, freq=24.0, name=name + '_cloth'), (0, 0, 0.7515))
    return R


def chair2(name='chair', loc=(0, 0, 0), rot=0, coll=None, wood='#8a5530', cushion=None):
    """spindle-back kitchen chair, seat 0.45 h"""
    R = _r(name, loc, rot, coll); m = MT.wood(wood, '#94592f', 14)
    G.box(R, 'seat', (0.42, 0.4, 0.03), m, (0, 0, 0.45), bevel=0.006, seg=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.cyl(R, 'leg', 0.017, 0.435, m, (sx * 0.17, sy * 0.16, 0), r2=0.014, seg=10)
        G.rod(R, (sx * 0.17, -0.16, 0.16), (sx * 0.17, 0.16, 0.16), 0.008, m, 'stretcher', seg=8)
        G.cyl(R, 'post', 0.016, 0.45, m, (sx * 0.18, 0.18, 0.465), seg=10)
    G.box(R, 'crest', (0.42, 0.03, 0.07), m, (0, 0.18, 0.89), bevel=0.008, seg=2)
    for i in range(4):
        G.rod(R, (-0.105 + i * 0.07, 0.18, 0.465), (-0.105 + i * 0.07, 0.18, 0.86), 0.007, m, 'spindle', seg=8)
    if cushion:
        G.box(R, 'cushion', (0.38, 0.36, 0.035), MT.gingham('#f4efe4', cushion, freq=14.0, name=name + '_cush'), (0, -0.01, 0.483), bevel=0.012, seg=3)
    return R


def pendant2(name='pendant', loc=(0, 0, 0), rot=0, coll=None, shade='#2f5a3a', drop=0.7, power=40, on=True):
    """ceiling pendant: canopy, cord, metal dome shade (glossy outside = metal rule), warm bulb (loc = ceiling point)"""
    R = _r(name, loc, rot, coll); sm = MT.metal(shade, 0.4)
    G.cyl(R, 'canopy', 0.05, 0.02, sm, (0, 0, -0.02), seg=16)
    G.rod(R, (0, 0, -0.02), (0, 0, -drop), 0.003, MT.matte('#1f1c1a', 0.6), 'cord', seg=6)
    G.cyl(R, 'shade', 0.2, 0.16, sm, (0, 0, -drop - 0.16), r2=0.03, cap=False, seg=28)
    G.ball(R, 'bulb', 0.035, MT.emission('#ffe2b0', 8 if on else 0.2), (0, 0, -drop - 0.13), seg=12)
    if on:
        G.point_light(R, name + '_light', (0, 0, -drop - 0.15), power, (1.0, 0.72, 0.45), 0.05)
    return R


def window2(R, x, z, wall_y, w=1.0, h=1.1, trim='#f2ead8', night=False, panes=(2, 2), curtain=None):
    """wall window: casing, sash with muntins, deep sill, glowing sky (day) or blue night behind; optional cafe curtain"""
    tm = MT.matte(trim, 0.6)
    sky = MT.emission('#bcd8ee' if not night else '#1d2c52', 2.2 if not night else 0.6, name='sky_night' if night else 'sky_day')
    G.box(R, 'sky', (w, 0.004, h), sky, (x, wall_y - 0.004, z))
    for sx in (-1, 1):
        G.box(R, 'casing', (0.07, 0.03, h + 0.14), tm, (x + sx * (w / 2 + 0.035), wall_y - 0.065, z), bevel=0.004)
    G.box(R, 'head', (w + 0.2, 0.035, 0.08), tm, (x, wall_y - 0.065, z + h / 2 + 0.06), bevel=0.004)
    G.box(R, 'sill', (w + 0.22, 0.12, 0.035), tm, (x, wall_y - 0.09, z - h / 2 - 0.02), bevel=0.005)
    G.box(R, 'apron', (w + 0.1, 0.02, 0.07), tm, (x, wall_y - 0.06, z - h / 2 - 0.07), bevel=0.003)
    G.box(R, 'jamb_top', (w, 0.16, 0.02), tm, (x, wall_y + 0.03, z + h / 2))
    for sx in (-1, 1):
        G.box(R, 'jamb', (0.02, 0.16, h), tm, (x + sx * w / 2, wall_y + 0.03, z))
    nx, nz = panes
    for i in range(1, nx):
        G.box(R, 'muntin', (0.025, 0.02, h), tm, (x - w / 2 + w * i / nx, wall_y - 0.02, z))
    for j in range(1, nz):
        G.box(R, 'rail', (w, 0.025, 0.035 if j != nz // 2 else 0.05), tm, (x, wall_y - 0.022, z - h / 2 + h * j / nz))
    if curtain:
        cm = MT.gingham('#f4efe4', curtain, freq=18.0, name='curtain_' + curtain.lstrip('#'))
        G.rod(R, (x - w / 2 - 0.05, wall_y - 0.1, z + 0.05), (x + w / 2 + 0.05, wall_y - 0.1, z + 0.05), 0.008, MT.metal('#c9a45a', 0.35), 'curtain_rod', seg=8)
        G.box(R, 'cafe_curtain', (w + 0.06, 0.015, h / 2 - 0.02), cm, (x, wall_y - 0.1, z + 0.05 - h / 4), bevel=0.004)
    if not night:
        G.area_light(R, 'window_sun', (x, wall_y - 0.15, z + 0.1), 160, max(w, h), (1.0, 0.86, 0.66), rot=(math.radians(-80), 0, 0))


def pot2(name='pot', loc=(0, 0, 0), rot=0, coll=None, colour='#c4532f', r=0.11):
    """enamel cooking pot with lid, knob and side handles"""
    R = _r(name, loc, rot, coll); m = MT.matte(colour, 0.4, 0.02); dk = MT.matte('#2b2522', 0.5)
    G.cyl(R, 'body', r, r * 1.1, m, (0, 0, 0), seg=28)
    G.cyl(R, 'lid', r * 1.02, 0.02, m, (0, 0, r * 1.1), r2=r * 0.8, seg=28)
    G.cyl(R, 'knob', 0.016, 0.025, dk, (0, 0, r * 1.1 + 0.02), seg=12)
    G.torus(R, 'rim', r, 0.005, m, (0, 0, r * 1.1), seg=28, rseg=4)
    for sx in (-1, 1):
        G.box(R, 'handle', (0.04, 0.03, 0.015), dk, (sx * (r + 0.02), 0, r * 0.9), bevel=0.005)
    return R


def kettle2(name='kettle', loc=(0, 0, 0), rot=0, coll=None, colour='#e8e2d4'):
    R = _r(name, loc, rot, coll); m = MT.matte(colour, 0.4, 0.02); dk = MT.matte('#2b2522', 0.5)
    G.cyl(R, 'body', 0.09, 0.15, m, (0, 0, 0), r2=0.06, seg=24)
    G.cyl(R, 'lid', 0.045, 0.02, m, (0, 0, 0.15), r2=0.02, seg=20)
    G.tube(R, [(0.07, 0, 0.05), (0.12, 0, 0.12), (0.15, 0, 0.16)], 0.012, m, 'spout')
    G.tube(R, [(-0.05, 0, 0.15), (-0.03, 0, 0.23), (0.03, 0, 0.23), (0.05, 0, 0.15)], 0.009, dk, 'handle')
    return R


def fruit_bowl2(name='fruit', loc=(0, 0, 0), rot=0, coll=None, bowl='#2f5a7a'):
    R = _r(name, loc, rot, coll)
    G.cyl(R, 'bowl', 0.15, 0.07, MT.matte(bowl, 0.5), (0, 0, 0), r2=0.08, seg=28)
    for (x, y, z, r, c) in ((-0.05, 0.02, 0.08, 0.04, '#d9472f'), (0.05, -0.01, 0.08, 0.04, '#e8a12f'), (0.0, 0.05, 0.09, 0.038, '#8fbf3a'), (0.01, -0.05, 0.1, 0.037, '#d9472f')):
        G.ball(R, 'fruit', r, MT.matte(c, 0.6), (x, y, z), seg=14, rings=10)
        G.rod(R, (x, y, z + r * 0.9), (x + 0.004, y, z + r * 1.25), 0.003, MT.matte('#5a3a22', 0.7), 'stem', seg=5)
    G.tube(R, [(-0.1, -0.02, 0.07), (-0.02, -0.03, 0.13), (0.09, 0.0, 0.08)], 0.012, MT.matte('#f2cf4a', 0.6), 'banana')
    return R


# ============================================================ BEDROOMS (Dec 4, no clay)
def bed2(name='bed', loc=(0, 0, 0), rot=0, coll=None, w=1.0, L=2.0, wood='#8a5530', quilt='#3f6b9a', quilt2='#f4efe4',
         pattern='gingham', pillow='#f4efe4', kid=True, tucked=False):
    """wood bed (loc = foot-end centre on the floor, head at +Y): panel headboard + footboard, mattress with piping,
    folded-back quilt, pillow with a seam. quilt pattern gingham | plaid | knit | plain"""
    R = _r(name, loc, rot, coll); m = MT.wood(wood, '#94592f', 14)
    hb = 1.0 if not kid else 0.9
    G.box(R, 'headboard', (w + 0.08, 0.05, hb - 0.3), m, (0, L, 0.3 + (hb - 0.3) / 2), bevel=0.008, seg=2)
    G.box(R, 'head_cap', (w + 0.14, 0.08, 0.04), m, (0, L, hb + 0.02), bevel=0.008, seg=2)
    G.box(R, 'footboard', (w + 0.08, 0.05, 0.3), m, (0, 0.0, 0.33), bevel=0.008, seg=2)
    G.box(R, 'foot_cap', (w + 0.14, 0.08, 0.035), m, (0, 0.0, 0.5), bevel=0.008, seg=2)
    for sy in (0.0, L):
        for sx in (-1, 1):
            G.box(R, 'post', (0.07, 0.07, (hb if sy else 0.55)), m, (sx * (w / 2 + 0.035), sy, (hb if sy else 0.55) / 2), bevel=0.006)
    for sx in (-1, 1):
        G.box(R, 'rail', (0.04, L, 0.16), m, (sx * (w / 2 + 0.02), L / 2, 0.24), bevel=0.004)
    mat = MT.matte('#f2ead8', 0.85, 0.03)
    G.box(R, 'mattress', (w, L - 0.06, 0.2), mat, (0, L / 2, 0.42), bevel=0.03, seg=3)
    if pattern == 'gingham':
        qm = MT.gingham(quilt2, quilt, freq=18.0, name=name + '_quilt')
    elif pattern == 'plaid':
        qm = MT.tartan(quilt, name=name + '_quilt')
    elif pattern == 'knit':
        qm = MT.knit(quilt, name=name + '_quilt')
    else:
        qm = MT.weave(quilt)
    qL = L - 0.45 if tucked else L * 0.68; qz0, qz1 = 0.51, (0.76 if tucked else 0.56)
    G.box(R, 'quilt', (w + 0.1, qL, qz1 - qz0), qm, (0, qL / 2, (qz0 + qz1) / 2), bevel=0.04 if tucked else 0.02, seg=3)
    G.box(R, 'quilt_drop_l', (0.03, qL, 0.22), qm, (-(w / 2 + 0.06), qL / 2, 0.43), bevel=0.012, seg=2)
    G.box(R, 'quilt_drop_r', (0.03, qL, 0.22), qm, ((w / 2 + 0.06), qL / 2, 0.43), bevel=0.012, seg=2)
    G.box(R, 'quilt_fold', (w + 0.1, 0.18, 0.07), MT.matte(quilt2, 0.85, 0.03), (0, qL + 0.05, qz1 - 0.01), bevel=0.025, seg=3)
    G.box(R, 'pillow', (w * 0.7, 0.36, 0.13), MT.weave(pillow), (0, L - 0.26, 0.6), rot=(math.radians(-12), 0, 0), bevel=0.05, seg=3)
    G.box(R, 'pillow_seam', (w * 0.7 + 0.004, 0.37, 0.006), MT.matte('#d9cfbc', 0.85), (0, L - 0.26, 0.6), rot=(math.radians(-12), 0, 0))
    return R


def nightstand2(name='nightstand', loc=(0, 0, 0), rot=0, coll=None, wood='#8a5530', lamp=True, on=False, power=20):
    R = _r(name, loc, rot, coll); m = MT.wood(wood, '#94592f', 14); brass = MT.metal('#c9a45a', 0.35)
    G.box(R, 'body', (0.45, 0.38, 0.5), m, (0, 0, 0.29), bevel=0.005)
    G.box(R, 'top', (0.48, 0.4, 0.025), m, (0, 0, 0.5525), bevel=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(R, 'leg', (0.035, 0.035, 0.05), m, (sx * 0.19, sy * 0.15, 0.025))
    for z in (0.42, 0.22):
        G.box(R, 'drawer', (0.41, 0.012, 0.17), MT.matte(wood, 0.6), (0, -0.195, z), bevel=0.003)
        G.cyl(R, 'knob', 0.012, 0.02, brass, (0, -0.205, z), rot=(math.radians(90), 0, 0), seg=10)
    if lamp:
        G.cyl(R, 'lamp_base', 0.07, 0.16, MT.matte('#c4532f', 0.5), (0.08, 0.05, 0.565), r2=0.045, seg=20)
        G.cyl(R, 'lamp_shade', 0.13, 0.15, MT.emission('#f4e2bc', 1.6) if on else MT.weave('#f4e2bc'), (0.08, 0.05, 0.74), r2=0.09, cap=False, seg=24)
        if on:
            G.point_light(R, name + '_light', (0.08, 0.05, 0.8), power, (1.0, 0.7, 0.42), 0.05)
    return R


def dresser2(name='dresser', loc=(0, 0, 0), rot=0, coll=None, colour='#efe6d2', w=0.9):
    """painted 3-drawer chest, wood top, round pulls"""
    R = _r(name, loc, rot, coll); body = MT.matte(colour, 0.8); top = MT.wood('#8a5530', '#a8693d', 5); brass = MT.metal('#c9a45a', 0.35)
    G.box(R, 'body', (w, 0.45, 0.8), body, (0, 0, 0.48), bevel=0.005)
    G.box(R, 'plinth', (w - 0.04, 0.4, 0.08), body, (0, 0.01, 0.04), bevel=0.003)
    G.box(R, 'top', (w + 0.03, 0.48, 0.03), top, (0, 0, 0.895), bevel=0.005)
    for i, z in enumerate((0.76, 0.5, 0.24)):
        G.box(R, 'drawer', (w - 0.06, 0.015, 0.22), body, (0, -0.228, z), bevel=0.004)
        for sx in (-1, 1):
            G.cyl(R, 'pull', 0.016, 0.022, brass, (sx * w * 0.25, -0.24, z), rot=(math.radians(90), 0, 0), seg=12)
    return R


def toy_box2(name='toy_box', loc=(0, 0, 0), rot=0, coll=None, colour='#3f6b9a'):
    """painted wood toy chest with the lid open and toys poking out"""
    R = _r(name, loc, rot, coll); m = MT.matte(colour, 0.8)
    G.box(R, 'box', (0.7, 0.4, 0.4), m, (0, 0, 0.2), bevel=0.006)
    G.box(R, 'lid', (0.72, 0.42, 0.03), m, (0, 0.2 + 0.015, 0.6), rot=(math.radians(85), 0, 0), bevel=0.006)
    G.box(R, 'trim', (0.72, 0.42, 0.04), MT.matte('#efe6d2', 0.7), (0, 0, 0.02), bevel=0.004)
    G.ball(R, 'ball', 0.08, MT.matte('#d9472f', 0.6), (-0.15, 0, 0.42), seg=16, rings=10)
    G.box(R, 'block', (0.08, 0.08, 0.08), MT.matte('#f2c94c', 0.7), (0.1, 0.05, 0.42), rot=(0.3, 0.2, 0.5), bevel=0.006)
    G.box(R, 'block', (0.08, 0.08, 0.08), MT.matte('#5fd36a', 0.7), (0.2, -0.06, 0.41), rot=(0.1, 0.4, 0.2), bevel=0.006)
    G.ball(R, 'bear_head', 0.07, MT.matte('#a8723f', 0.85), (0.0, -0.05, 0.49), seg=14, rings=10)
    for sx in (-1, 1):
        G.ball(R, 'bear_ear', 0.025, MT.matte('#a8723f', 0.85), (sx * 0.05, -0.05, 0.55), seg=10, rings=6)
    return R


def rug2(name='rug', loc=(0, 0, 0), rot=0, coll=None, w=1.6, d=1.1, colour='#c4532f', border='#efe6d2', round_=False):
    """flat-weave rug with a contrasting border (round_ = oval rug)"""
    R = _r(name, loc, rot, coll)
    if round_:
        G.cyl(R, 'rug', w / 2, 0.008, MT.weave(colour, 120.0, bump=0.2), (0, 0, 0), seg=48)
        G.torus(R, 'rug_border', w / 2 - 0.04, 0.012, MT.weave(border, 120.0, bump=0.2), (0, 0, 0.006), seg=48, rseg=4, scale=(1, d / w, 0.4))
        R.scale = (1, d / w, 1)
    else:
        G.box(R, 'rug_border', (w, d, 0.008), MT.weave(border, 120.0, bump=0.2), (0, 0, 0.004))
        G.box(R, 'rug', (w - 0.14, d - 0.14, 0.01), MT.weave(colour, 120.0, bump=0.2), (0, 0, 0.005))
    return R


# ============================================================ HALLWAY (Dec 4, no clay)
def height_marks2(R, x, wall_y, marks=((0.82, 'Mia 4'), (0.95, 'Mia 5'), (1.05, 'Leo 6'), (1.12, 'Mia 6'), (1.2, 'Leo 7'))):
    """pencil height marks on a door frame / wall: short graphite lines + tiny hand-written labels"""
    pen = MT.matte('#3a3836', 0.7)
    for z, label in marks:
        G.box(R, 'mark', (0.09, 0.002, 0.004), pen, (x, wall_y - 0.002, z))
        G.text(R, label, 0.022, pen, (x + 0.055, wall_y - 0.003, z - 0.008), font='C:/Windows/Fonts/segoepr.ttf', extrude=0.0)


def night_light2(R, x, z, wall_y, on=True, colour='#ffd27a'):
    G.box(R, 'nl_plate', (0.07, 0.012, 0.1), MT.matte('#f4efe4', 0.5), (x, wall_y - 0.006, z), bevel=0.002)
    G.ball(R, 'nl_dome', 0.03, MT.emission(colour, 6.0) if on else MT.matte(colour, 0.5), (x, wall_y - 0.02, z), scale=(1, 0.6, 1.1), seg=14, rings=8)
    if on:
        G.point_light(R, 'nl_light', (x, wall_y - 0.08, z), 3, (1.0, 0.7, 0.4), 0.02)


def coat_hooks2(name='hooks', loc=(0, 0, 0), rot=0, coll=None, w=0.8, coats=('#c4532f', '#3f6b9a'), wood='#8a5530'):
    """wall board with brass hooks, a couple of hanging coats and a backpack (loc = on the wall at board height)"""
    R = _r(name, loc, rot, coll); m = MT.wood(wood, '#94592f', 14); brass = MT.metal('#c9a45a', 0.35)
    G.box(R, 'board', (w, 0.025, 0.12), m, (0, -0.0125, 0), bevel=0.004)
    n = 4
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n
        G.tube(R, [(x, -0.025, 0.01), (x, -0.07, 0.0), (x, -0.08, 0.04)], 0.006, brass, 'hook')
    for i, c in enumerate(coats):
        x = -w / 2 + w * (i + 0.5) / n
        cm = MT.weave(c)
        G.box(R, 'coat', (0.36, 0.1, 0.75), cm, (x, -0.09, -0.4), bevel=0.04, seg=3)
        G.box(R, 'coat_placket', (0.012, 0.005, 0.7), MT.matte(c, 0.9, 0.0), (x, -0.142, -0.41))
        for z in (-0.15, -0.35, -0.55):
            G.cyl(R, 'button', 0.01, 0.006, MT.matte('#2b2522', 0.6), (x + 0.02, -0.143, z), rot=(math.radians(90), 0, 0), seg=10)
    x = -w / 2 + w * 3.5 / n
    G.box(R, 'backpack', (0.28, 0.14, 0.36), MT.weave('#f2c94c'), (x, -0.1, -0.22), bevel=0.05, seg=3)
    G.box(R, 'bp_pocket', (0.2, 0.04, 0.14), MT.weave('#e0b23c'), (x, -0.18, -0.3), bevel=0.02, seg=2)
    return R


def runner2(name='runner', loc=(0, 0, 0), rot=0, coll=None, w=0.8, L=3.0, colour='#c4532f', stripe='#efe6d2'):
    R = _r(name, loc, rot, coll)
    G.box(R, 'runner', (w, L, 0.008), MT.weave(colour, 120.0, bump=0.2), (0, 0, 0.004))
    for sx in (-1, 1):
        G.box(R, 'stripe', (0.05, L - 0.1, 0.009), MT.weave(stripe, 120.0, bump=0.2), (sx * (w / 2 - 0.08), 0, 0.0045))
    for sy in (-1, 1):
        for i in range(10):
            G.box(R, 'fringe', (0.008, 0.05, 0.004), MT.matte(stripe, 0.9), (-w / 2 + 0.06 + i * (w - 0.12) / 9, sy * (L / 2 + 0.025), 0.002))
    return R


def stairs2(name='stairs', loc=(0, 0, 0), rot=0, coll=None, w=0.9, n=8, rise=0.18, run=0.26, wood='#8a5530', riser='#efe6d2'):
    """straight stair going up towards +Y (loc = bottom step front centre) with a banister"""
    R = _r(name, loc, rot, coll); m = MT.wood(wood, '#94592f', 14); rm = MT.matte(riser, 0.7)
    for i in range(n):
        G.box(R, 'riser', (w, 0.02, rise), rm, (0, i * run, rise * (i + 0.5)))
        G.box(R, 'tread', (w + 0.03, run + 0.03, 0.03), m, (0, i * run + run / 2 - 0.01, rise * (i + 1)), bevel=0.005)
        G.box(R, 'block', (w, run, rise * (i + 1)), rm, (0, i * run + run / 2 + 0.01, rise * (i + 1) / 2))
    top = Vector((w / 2 - 0.04, (n - 1) * run + run / 2, rise * n + 0.9)); bot = Vector((w / 2 - 0.04, run / 2, rise + 0.9))
    G.box(R, 'newel', (0.09, 0.09, 1.1), m, (w / 2 - 0.04, 0.0, 0.55), bevel=0.008)
    G.ball(R, 'newel_cap', 0.06, m, (w / 2 - 0.04, 0.0, 1.13), seg=14, rings=8)
    G.rod(R, tuple(Vector((w / 2 - 0.04, 0.0, 1.0))), tuple(top), 0.025, m, 'handrail', seg=10)
    for i in range(1, n):
        y = i * run + run / 2; zt = 1.0 + (top.z - 1.0) * (y / top.y)
        G.rod(R, (w / 2 - 0.04, y, rise * (i + 1)), (w / 2 - 0.04, y, zt), 0.012, rm, 'baluster', seg=8)
    return R


# ============================================================ PORCH / FRONT DOOR (Dec 4, no clay)
def siding(h='#e9dcc0'):
    """horizontal clapboard look: painted wall + lap lines (world Z bands)"""
    return MT.stripes(h, '#cdbd9c', freq=6.0, axis='Z', width=0.9, name='siding_' + h.lstrip('#'))


def front_door2(R, x, wall_y, colour='#2f5a3a', w=0.95, h=2.1, open_=0.0, glass=True, trim='#f2ead8', inside_light=True):
    """panel front door with a half-moon window, brass knob + kick plate, casing; open_ 0..1 swings it inward"""
    tm = MT.matte(trim, 0.6); dm = MT.matte(colour, 0.6, 0.03); brass = MT.metal('#c9a45a', 0.35)
    for sx in (-1, 1):
        G.box(R, 'casing', (0.1, 0.035, h + 0.06), tm, (x + sx * (w / 2 + 0.05), wall_y - 0.07, (h + 0.06) / 2), bevel=0.004)
    G.box(R, 'pediment', (w + 0.34, 0.06, 0.14), tm, (x, wall_y - 0.08, h + 0.12), bevel=0.006, seg=2)
    G.box(R, 'threshold', (w + 0.1, 0.18, 0.025), MT.matte('#8a5530', 0.6), (x, wall_y - 0.04, 0.0125), bevel=0.003)
    hinge = G.root('door_hinge', (x - w / 2, wall_y, 0), -90 * open_)
    hinge.parent = R
    D = hinge
    G.box(D, 'slab', (w, 0.045, h), dm, (w / 2, 0, h / 2), bevel=0.004)
    for zc, ph in ((h * 0.27, h * 0.34), (h * 0.68, h * 0.3)):
        if glass and zc > h * 0.5:
            G.box(D, 'glass', (w * 0.56, 0.01, ph), MT.glass(), (w / 2, -0.024, zc))
            G.box(D, 'glass_glow', (w * 0.56, 0.004, ph), MT.emission('#ffd9a0', 1.2 if inside_light else 0.05), (w / 2, 0.0, zc))
            for sz in (-1, 1):
                G.box(D, 'glass_bead', (w * 0.62, 0.02, 0.03), dm, (w / 2, -0.03, zc + sz * ph / 2), bevel=0.003)
            for sx in (-1, 1):
                G.box(D, 'glass_bead', (0.03, 0.02, ph), dm, (w / 2 + sx * w * 0.295, -0.03, zc), bevel=0.003)
        else:
            for sx in (-1, 1):
                G.box(D, 'panel', (w * 0.3, 0.012, ph), dm, (w / 2 + sx * w * 0.2, -0.028, zc), bevel=0.01, seg=2)
    G.box(D, 'kick', (w * 0.9, 0.004, 0.18), brass, (w / 2, -0.024, 0.12), bevel=0.002)
    G.ball(D, 'knob', 0.03, brass, (w - 0.09, -0.06, 1.0), seg=14, rings=10)
    G.box(D, 'rose', (0.05, 0.012, 0.16), brass, (w - 0.09, -0.028, 1.02), bevel=0.004)
    G.box(D, 'mail_slot', (0.26, 0.012, 0.05), brass, (w / 2, -0.028, h * 0.47), bevel=0.004)
    G.box(D, 'number_plate', (0.12, 0.01, 0.08), brass, (w / 2, -0.028, h * 0.9), bevel=0.003)
    return D


def porch2(name='porch', loc=(0, 0, 0), rot=0, coll=None, w=3.2, d=1.6, deck_h=0.45, wood='#9a6a3e', rail='#f2ead8'):
    """raised wood porch deck (loc = front-centre at ground), front steps, railing with spindles, two posts + roof beam"""
    R = _r(name, loc, rot, coll); dk = MT.floor_planks(wood, '#b9844f', plank=0.11); rm = MT.matte(rail, 0.6)
    G.box(R, 'deck', (w, d, 0.05), dk, (0, d / 2, deck_h - 0.025), bevel=0.004)
    G.box(R, 'skirt', (w, 0.03, deck_h - 0.05), MT.matte('#e2d3b2', 0.75), (0, 0.015, (deck_h - 0.05) / 2))
    G.box(R, 'fascia', (w + 0.02, 0.04, 0.08), rm, (0, -0.0, deck_h - 0.04), bevel=0.004)
    n = 3; sw = 1.1
    for i in range(n):
        z = deck_h * (i + 1) / (n + 1)
        G.box(R, 'step', (sw, 0.3, 0.04), MT.wood(wood, '#b9844f', 14), (0, -0.3 * (n - i) + 0.15, z), bevel=0.005)
        G.box(R, 'riser', (sw - 0.02, 0.02, deck_h / (n + 1)), rm, (0, -0.3 * (n - i) + 0.0, z - deck_h / (n + 1) / 2))
    for sx in (-1, 1):
        G.box(R, 'stringer', (0.05, 0.95, 0.2), rm, (sx * (sw / 2 + 0.025), -0.45, deck_h / 2 - 0.05), rot=(math.atan2(deck_h, 0.9), 0, 0), bevel=0.004)
        x0, x1 = sx * (sw / 2 + 0.05), sx * (w / 2 - 0.05)
        G.box(R, 'post', (0.12, 0.12, 2.5), rm, (sx * (w / 2 - 0.06), 0.06, deck_h + 1.25), bevel=0.006)
        G.box(R, 'post_base', (0.16, 0.16, 0.12), rm, (sx * (w / 2 - 0.06), 0.06, deck_h + 0.06), bevel=0.006)
        for zz in (deck_h + 0.08, deck_h + 0.9):
            G.box(R, 'rail', (abs(x1 - x0), 0.05, 0.05), rm, ((x0 + x1) / 2, 0.06, zz), bevel=0.004)
        k = int(abs(x1 - x0) / 0.12)
        for i in range(1, k):
            xx = x0 + (x1 - x0) * i / k
            G.box(R, 'spindle', (0.03, 0.03, 0.8), rm, (xx, 0.06, deck_h + 0.49), bevel=0.003)
    G.box(R, 'beam', (w, 0.16, 0.2), rm, (0, 0.06, deck_h + 2.6), bevel=0.006)
    G.box(R, 'ceiling', (w, d, 0.03), MT.matte('#9fc4cf', 0.8), (0, d / 2, deck_h + 2.7))
    return R


def door_mat2(R, x, y, z, text_col='#2b2522'):
    G.box(R, 'mat', (0.75, 0.45, 0.015), MT.weave('#b98c52', 90.0, bump=0.4), (x, y, z + 0.0075), bevel=0.004)
    G.box(R, 'mat_border', (0.71, 0.41, 0.004), MT.weave('#7a5530', 90.0), (x, y, z + 0.016))
    G.box(R, 'mat_inner', (0.63, 0.33, 0.005), MT.weave('#b98c52', 90.0, bump=0.4), (x, y, z + 0.017))
    G.text(R, 'HELLO', 0.09, MT.matte(text_col, 0.9), (x - 0.15, y + 0.02, z + 0.02), rot=(0, 0, 0), extrude=0.0)


def porch_light2(R, x, z, wall_y, on=True, power=30):
    met = MT.metal('#2b2522', 0.45)
    G.box(R, 'pl_plate', (0.1, 0.02, 0.18), met, (x, wall_y - 0.01, z), bevel=0.004)
    G.rod(R, (x, wall_y - 0.02, z + 0.04), (x, wall_y - 0.12, z + 0.04), 0.008, met, 'pl_arm', seg=8)
    G.cyl(R, 'pl_glass', 0.055, 0.16, MT.emission('#ffd9a0', 4.0) if on else MT.glass(), (x, wall_y - 0.14, z - 0.06), r2=0.07, seg=6)
    G.cyl(R, 'pl_cap', 0.08, 0.04, met, (x, wall_y - 0.14, z + 0.1), r2=0.02, seg=6)
    if on:
        G.point_light(R, 'porch_light', (x, wall_y - 0.16, z - 0.02), power, (1.0, 0.72, 0.42), 0.04)


def planter2(name='planter', loc=(0, 0, 0), rot=0, coll=None, pot='#c4532f', leaf='#3f7a46', flower=None):
    R = _r(name, loc, rot, coll)
    G.cyl(R, 'pot', 0.17, 0.32, MT.matte(pot, 0.75), (0, 0, 0), r2=0.21, seg=24)
    G.torus(R, 'pot_rim', 0.21, 0.018, MT.matte(pot, 0.75), (0, 0, 0.32), seg=24, rseg=6)
    G.cyl(R, 'soil', 0.2, 0.01, MT.matte('#3a2a1c', 0.95), (0, 0, 0.3), seg=24)
    rnd = random.Random(hash(name) & 0xffff)
    for i in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.0, 0.14)
        G.ball(R, 'leaf', rnd.uniform(0.06, 0.09), MT.matte(leaf, 0.8, 0.08), (r * math.cos(a), r * math.sin(a), 0.36 + rnd.uniform(0.0, 0.22)), scale=(1, 0.6, 0.5), seg=8, rings=6, rot=(0, 0, a))
    if flower:
        for i in range(6):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0.03, 0.15)
            G.ball(R, 'flower', 0.03, MT.matte(flower, 0.7), (r * math.cos(a), r * math.sin(a), 0.55 + rnd.uniform(0, 0.08)), seg=8, rings=6)
    return R


def mailbox2(name='mailbox', loc=(0, 0, 0), rot=0, coll=None, colour='#2f4f6f', flag_up=True):
    R = _r(name, loc, rot, coll); m = MT.metal(colour, 0.5)
    G.box(R, 'post', (0.09, 0.09, 1.05), MT.wood('#8a5530', '#94592f', 14), (0, 0, 0.525), bevel=0.005)
    G.box(R, 'box', (0.2, 0.48, 0.16), m, (0, 0, 1.13), bevel=0.004)
    G.cyl(R, 'box_top', 0.1, 0.48, m, (0, -0.24, 1.21), rot=(math.radians(-90), 0, 0), seg=20)
    G.box(R, 'flag', (0.01, 0.03, 0.18 if flag_up else 0.03), MT.matte('#d9472f', 0.5), (0.105, 0.12, 1.24 if flag_up else 1.13), bevel=0.002)
    return R


# ============================================================ PHASE 2: bunk room, parents' room, bathroom (Dec 4)
def _wd(wood):
    return MT.wood(wood, '#94592f', 14)


def bunk_bed2(name='bunk', loc=(0, 0, 0), rot=0, coll=None, w=0.95, L=2.0, wood='#8a5530', quilts=('#3f6b9a', '#c4532f')):
    """bunk bed (loc = foot-end centre, head at +Y): 4 tall posts, two decks, guard rail, ladder at the foot end"""
    R = _r(name, loc, rot, coll); m = _wd(wood)
    for sx in (-1, 1):
        for sy in (0.0, L):
            G.box(R, 'post', (0.07, 0.07, 1.75), m, (sx * (w / 2 + 0.035), sy, 0.875), bevel=0.006)
    for z, q in ((0.3, quilts[0]), (1.25, quilts[1])):
        for sx in (-1, 1):
            G.box(R, 'side_rail', (0.04, L, 0.14), m, (sx * (w / 2 + 0.02), L / 2, z), bevel=0.004)
        for sy in (0.0, L):
            G.box(R, 'end_rail', (w, 0.04, 0.14), m, (0, sy, z), bevel=0.004)
        G.box(R, 'mattress', (w - 0.02, L - 0.06, 0.16), MT.matte('#f2ead8', 0.85, 0.03), (0, L / 2, z + 0.13), bevel=0.03, seg=3)
        G.box(R, 'quilt', (w + 0.04, L * 0.66, 0.05), MT.gingham('#f4efe4', q, freq=18.0, name=name + '_q' + q.lstrip('#')), (0, L * 0.33, z + 0.235), bevel=0.02, seg=3)
        G.box(R, 'pillow', (w * 0.66, 0.34, 0.12), MT.weave('#f4efe4'), (0, L - 0.25, z + 0.27), rot=(math.radians(-12), 0, 0), bevel=0.045, seg=3)
    for sy in (0.0, L):
        G.box(R, 'head_panel', (w, 0.03, 0.35), m, (0, sy, 1.55), bevel=0.004)
    G.box(R, 'guard', (0.04, L * 0.7, 0.05), m, (-(w / 2 + 0.02), L * 0.6, 1.62), bevel=0.004)
    for sx in (-1, 1):
        G.box(R, 'ladder_side', (0.035, 0.035, 1.65), m, (w / 2 - 0.08 + sx * 0.17, -0.06, 0.825), bevel=0.004)
    for i in range(5):
        G.rod(R, (w / 2 - 0.25, -0.06, 0.3 + i * 0.3), (w / 2 + 0.09, -0.06, 0.3 + i * 0.3), 0.014, m, 'rung', seg=10)
    return R


def desk2(name='desk', loc=(0, 0, 0), rot=0, coll=None, w=1.1, wood='#8a5530', colour='#efe6d2', lamp=True, on=False):
    """kid desk 0.72 h: painted drawer pedestal, wood top, pencil cup, notebook, desk lamp (loc = front centre at floor, against a wall at +Y)"""
    R = _r(name, loc, rot, coll); top = _wd(wood); body = MT.matte(colour, 0.8); brass = MT.metal('#c9a45a', 0.35)
    G.box(R, 'top', (w, 0.55, 0.03), top, (0, 0.275, 0.72), bevel=0.005)
    G.box(R, 'pedestal', (0.4, 0.52, 0.7), body, (w / 2 - 0.22, 0.27, 0.35), bevel=0.004)
    for i, z in enumerate((0.6, 0.38, 0.15)):
        G.box(R, 'drawer', (0.36, 0.012, 0.19), body, (w / 2 - 0.22, -0.002, z), bevel=0.003)
        G.cyl(R, 'knob', 0.013, 0.02, brass, (w / 2 - 0.22, -0.014, z), rot=(math.radians(90), 0, 0), seg=10)
    for sy in (0.04, 0.5):
        G.box(R, 'leg', (0.04, 0.04, 0.7), body, (-w / 2 + 0.03, sy, 0.35), bevel=0.003)
    G.box(R, 'modesty', (w - 0.4, 0.02, 0.3), body, (-0.2, 0.53, 0.55))
    G.box(R, 'notebook', (0.21, 0.28, 0.012), MT.matte('#3f6b9a', 0.7), (-0.15, 0.22, 0.741), rot=(0, 0, 0.15), bevel=0.002)
    G.box(R, 'pages', (0.2, 0.27, 0.006), MT.matte('#f4efe4', 0.8), (-0.15, 0.22, 0.75), rot=(0, 0, 0.15))
    G.cyl(R, 'pencil_cup', 0.035, 0.1, MT.matte('#c4532f', 0.6), (0.22, 0.42, 0.735), seg=16)
    for i, c in enumerate(('#f2c94c', '#3f6b9a', '#5fd36a')):
        G.rod(R, (0.22 + (i - 1) * 0.012, 0.42, 0.75), (0.22 + (i - 1) * 0.02, 0.42 + (i - 1) * 0.01, 0.89), 0.005, MT.matte(c, 0.6), 'pencil', seg=6)
    if lamp:
        met = MT.metal('#2f5a3a', 0.4)
        G.cyl(R, 'lamp_base', 0.07, 0.02, met, (-0.38, 0.4, 0.735), seg=20)
        G.rod(R, (-0.38, 0.4, 0.755), (-0.33, 0.36, 1.05), 0.008, met, 'lamp_arm', seg=8)
        G.rod(R, (-0.33, 0.36, 1.05), (-0.2, 0.25, 1.02), 0.008, met, 'lamp_arm', seg=8)
        G.cyl(R, 'lamp_head', 0.065, 0.1, met, (-0.18, 0.23, 0.94), r2=0.03, cap=False, seg=20)
        if on:
            G.point_light(R, name + '_light', (-0.18, 0.23, 0.95), 18, (1.0, 0.72, 0.45), 0.03)
    return R


def wardrobe2(name='wardrobe', loc=(0, 0, 0), rot=0, coll=None, w=1.0, h=1.95, colour='#efe6d2'):
    R = _r(name, loc, rot, coll); body = MT.matte(colour, 0.8); brass = MT.metal('#c9a45a', 0.35)
    G.box(R, 'body', (w, 0.58, h - 0.1), body, (0, 0, (h - 0.1) / 2 + 0.1), bevel=0.004)
    G.box(R, 'plinth', (w - 0.04, 0.54, 0.1), body, (0, 0.01, 0.05))
    G.box(R, 'crown', (w + 0.06, 0.64, 0.05), body, (0, -0.01, h + 0.025), bevel=0.008, seg=3)
    for sx in (-1, 1):
        _door_panel(R, sx * w / 4, 0.1 + (h - 0.1) / 2, w / 2, h - 0.12, -0.29, body, body)
        _handle(R, sx * 0.05, -0.32, 1.05, brass, vertical=True, L=0.16)
    return R


def mirror2(R, x, z, wall_y, w=0.5, h=0.8, frame='#c9a45a', oval=False):
    """wall mirror: metal/wood frame + reflective glass (shine allowed: glass)"""
    fm = MT.metal(frame, 0.35) if frame.startswith('#c9') else _wd(frame)
    mg = MT.solid('#d8e2e6', 0.04, metal=1.0, name='mirror_glass')
    if oval:
        G.torus(R, 'mirror_frame', 1.0, 0.04, fm, (x, wall_y - 0.02, z), rot=(math.radians(90), 0, 0), seg=40, rseg=8, scale=(w / 2, h / 2, 1))
        G.cyl(R, 'mirror', 1.0, 0.006, mg, (x, wall_y - 0.01, z), rot=(math.radians(90), 0, 0), seg=40).scale = (w / 2, h / 2, 1)
    else:
        G.box(R, 'mirror_frame', (w + 0.08, 0.03, h + 0.08), fm, (x, wall_y - 0.015, z), bevel=0.006)
        G.box(R, 'mirror', (w, 0.004, h), mg, (x, wall_y - 0.032, z))


def armchair2(name='armchair', loc=(0, 0, 0), rot=0, coll=None, colour='#c4532f', leg_wood='#5a3a22'):
    """one-seat version of couch2 (crisp, piping, wood legs)"""
    return couch2(name, loc, rot, coll, colour=colour, width=0.95, seats=1, leg_wood=leg_wood, ribs=False)


def tub2(name='tub', loc=(0, 0, 0), rot=0, coll=None, colour='#f4efe4', L=1.6, feet=True, water=False):
    """clawfoot-style tub: rolled rim, inner basin, brass feet + tap (loc = centre at floor)"""
    R = _r(name, loc, rot, coll); m = MT.matte(colour, 0.35, 0.02); brass = MT.metal('#c9a45a', 0.3)
    z0 = 0.12 if feet else 0.0
    G.box(R, 'shell', (L, 0.75, 0.5), m, (0, 0, z0 + 0.25), bevel=0.12, seg=5)
    G.box(R, 'inner', (L - 0.14, 0.6, 0.05), MT.matte('#e9e2d4', 0.35), (0, 0, z0 + 0.48), bevel=0.04, seg=3)
    G.torus(R, 'rim', 1.0, 0.025, m, (0, 0, z0 + 0.5), seg=40, rseg=8, scale=(L / 2 - 0.03, 0.36, 1))
    if feet:
        for sx in (-1, 1):
            for sy in (-1, 1):
                G.ball(R, 'foot', 0.05, brass, (sx * (L / 2 - 0.2), sy * 0.25, 0.06), scale=(1, 1, 1.3), seg=12, rings=8)
    G.rod(R, (L / 2 - 0.1, 0, z0 + 0.5), (L / 2 - 0.1, 0, z0 + 0.72), 0.016, brass, 'tap_riser', seg=12)
    G.tube(R, [(L / 2 - 0.1, 0, z0 + 0.72), (L / 2 - 0.16, 0, z0 + 0.76), (L / 2 - 0.22, 0, z0 + 0.7)], 0.013, brass, 'tap')
    if water:
        G.box(R, 'water', (L - 0.2, 0.55, 0.01), MT.glass(), (0, 0, z0 + 0.43), bevel=0.04)
        for i in range(9):
            G.ball(R, 'bubble', 0.04 + 0.02 * (i % 3), MT.matte('#ffffff', 0.6), (-0.4 + i * 0.1, 0.1 * ((i * 7) % 3 - 1), z0 + 0.47), seg=10, rings=6)
    return R


def toilet2(name='toilet', loc=(0, 0, 0), rot=0, coll=None, colour='#f4efe4'):
    """toilet against a wall at +Y (loc = front of bowl at floor)"""
    R = _r(name, loc, rot, coll); m = MT.matte(colour, 0.35, 0.02); chrome = MT.metal('#c7cacd', 0.25)
    G.cyl(R, 'pedestal', 0.13, 0.3, m, (0, 0.3, 0), r2=0.17, seg=24)
    G.cyl(R, 'bowl', 0.19, 0.1, m, (0, 0.27, 0.3), r2=0.2, seg=24).scale = (1, 1.25, 1)
    G.cyl(R, 'seat', 0.2, 0.03, m, (0, 0.27, 0.4), seg=24).scale = (1, 1.25, 1)
    G.box(R, 'lid', (0.36, 0.04, 0.45), m, (0, 0.56, 0.62), rot=(math.radians(-8), 0, 0), bevel=0.05, seg=3)
    G.box(R, 'tank', (0.44, 0.2, 0.36), m, (0, 0.62, 0.6), bevel=0.03, seg=3)
    G.box(R, 'tank_lid', (0.47, 0.22, 0.04), m, (0, 0.62, 0.8), bevel=0.012, seg=2)
    G.box(R, 'flush', (0.06, 0.02, 0.015), chrome, (-0.16, 0.51, 0.74), bevel=0.003)
    return R


def vanity2(name='vanity', loc=(0, 0, 0), rot=0, coll=None, w=0.8, colour='#3f6b9a', top='#f4efe4'):
    """bathroom vanity: shaker cabinet, basin, tap, toothbrush cup, soap (against a wall at +Y; loc = front centre)"""
    R = _r(name, loc, rot, coll); cab = MT.matte(colour, 0.8); brass = MT.metal('#c9a45a', 0.3)
    G.box(R, 'carcass', (w, 0.48, 0.78), cab, (0, 0.25, 0.43), bevel=0.003)
    G.box(R, 'toe_kick', (w - 0.04, 0.42, 0.06), MT.matte('#2b2522', 0.7), (0, 0.28, 0.03))
    for sx in (-1, 1):
        _door_panel(R, sx * w / 4, 0.43, w / 2, 0.72, 0.01, cab, cab)
        _handle(R, sx * 0.06, -0.02, 0.66, brass, vertical=True, L=0.08)
    G.box(R, 'counter', (w + 0.03, 0.52, 0.035), MT.matte(top, 0.4, 0.02), (0, 0.25, 0.8375), bevel=0.004)
    G.cyl(R, 'basin', 0.19, 0.11, MT.matte('#f8f4ec', 0.35), (0, 0.22, 0.855), r2=0.15, seg=28)
    G.cyl(R, 'basin_in', 0.16, 0.005, MT.matte('#d9d2c4', 0.4), (0, 0.22, 0.962), seg=28)
    G.tube(R, [(0, 0.45, 0.86), (0, 0.45, 1.05), (0, 0.38, 1.08), (0, 0.33, 1.03)], 0.012, brass, 'tap')
    G.cyl(R, 'cup', 0.03, 0.09, MT.matte('#f2c94c', 0.5), (w / 2 - 0.12, 0.38, 0.855), seg=14)
    for i, c in enumerate(('#e8475f', '#5fb0e8')):
        G.rod(R, (w / 2 - 0.12 + (i - 0.5) * 0.015, 0.38, 0.9), (w / 2 - 0.12 + (i - 0.5) * 0.03, 0.38, 1.02), 0.005, MT.matte(c, 0.5), 'toothbrush', seg=6)
    G.box(R, 'soap', (0.08, 0.05, 0.03), MT.matte('#efb6c0', 0.6), (-w / 2 + 0.12, 0.35, 0.87), bevel=0.012, seg=2)
    return R


def towel_rail2(R, x, z, wall_y, w=0.55, towels=('#efb6c0',)):
    met = MT.metal('#c9a45a', 0.3)
    G.rod(R, (x - w / 2, wall_y - 0.08, z), (x + w / 2, wall_y - 0.08, z), 0.01, met, 'towel_rail', seg=10)
    for sx in (-1, 1):
        G.rod(R, (x + sx * w / 2, wall_y, z), (x + sx * w / 2, wall_y - 0.08, z), 0.008, met, 'rail_bracket', seg=8)
    for i, c in enumerate(towels):
        G.box(R, 'towel', (w * 0.7, 0.03, 0.5), MT.weave(c, 90.0, bump=0.5), (x + i * 0.05, wall_y - 0.08, z - 0.24), bevel=0.012, seg=2)
        G.box(R, 'towel_band', (w * 0.7 + 0.002, 0.032, 0.04), MT.weave('#f4efe4', 90.0), (x + i * 0.05, wall_y - 0.08, z - 0.4))


def room_shell2(R, wall, floor, WY=1.4, left_x=-1.9, height=2.9, wainscot=None, base=True):
    """back wall + left wall + ceiling + floor (+ optional wainscot with chair rail) for a corner-view room"""
    G.box(R, 'wall_back', (7, 0.1, height + 0.3), wall, (0, WY + 0.05, (height + 0.3) / 2))
    G.box(R, 'wall_left', (0.1, 6, height + 0.3), wall, (left_x - 0.05, WY - 3.0, (height + 0.3) / 2))
    G.box(R, 'ceiling', (8, 7, 0.05), MT.matte('#efe6d2', 0.9), (0, 0, height + 0.025))
    G.box(R, 'floor', (8, 7, 0.02), floor, (0, 0, -0.01))
    if wainscot:
        G.box(R, 'wainscot', (7, 0.02, 0.9), MT.matte(wainscot, 0.75), (0, WY - 0.01, 0.45))
        G.box(R, 'wainscot_l', (0.02, 6, 0.9), MT.matte(wainscot, 0.75), (left_x + 0.01, WY - 3.0, 0.45))
        G.box(R, 'chair_rail', (7, 0.035, 0.04), MT.matte('#efe6d2', 0.6), (0, WY - 0.02, 0.91), bevel=0.004)
    if base:
        baseboard2(R, -3.5, 3.5, WY - (0.02 if wainscot else 0.0))
