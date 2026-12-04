"""Maybeville set library. build(name, light=None, coll=None, **opts) -> dict(cam=(loc, look, lens), anchors={...}, room=...)
Sets: living_room, nursery, kid_bedroom, kitchen, hallway, garage, supermarket, car, porch, fair
Rooms: back wall at +Y, left wall at -X, right wall at +X, open front (camera side, -Y). Floor z = 0.
Each set has a default portrait camera (540x960) and anchor points for placing people."""
import math, random
import bpy
from mathutils import Vector
import geo as G
import mats as MT
import props as P
import lights as L

S = MT.solid


# ------------------------------------------------------------------ room shell with openings
def _wall(R, name, axis, at, L_, H, t, m, openings, base_m=None):
    """axis 'x' = wall along X at y=at (back wall); 'y' = wall along Y at x=at (side walls).
    openings: list of (u0, u1, v0, v1) in wall coords (u along the wall, v = height)"""
    ops = sorted(openings)
    cuts = [-L_ / 2]
    for (u0, u1, v0, v1) in ops:
        cuts += [u0, u1]
    cuts.append(L_ / 2)

    def piece(u0, u1, v0, v1):
        if u1 - u0 < 1e-4 or v1 - v0 < 1e-4:
            return
        uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
        if axis == 'x':
            G.box(R, name, (u1 - u0, t, v1 - v0), m, (uc, at, vc))
        else:
            G.box(R, name, (t, u1 - u0, v1 - v0), m, (at, uc, vc))
    for i in range(0, len(cuts), 2):
        piece(cuts[i], cuts[i + 1], 0, H)
    for (u0, u1, v0, v1) in ops:
        piece(u0, u1, 0, v0); piece(u0, u1, v1, H)
    if base_m:
        if axis == 'x':
            G.box(R, 'skirting', (L_, 0.03, 0.1), base_m, (0, at - t / 2 - 0.015, 0.05))
        else:
            sgn = 1 if at < 0 else -1
            G.box(R, 'skirting', (0.03, L_, 0.1), base_m, (at + sgn * (t / 2 + 0.015), 0, 0.05))


def room(name, w, d, h, wall_m, floor_m, back=(), left=(), right=(), ceiling=True, coll=None, trim='#f4efe4', right_wall=True):
    R = G.root(name, (0, 0, 0), 0, coll)
    G.box(R, 'floor', (w + 2, d + 2, 0.02), floor_m, (0, 0, -0.01))
    tm = S(trim, 0.6)
    _wall(R, 'wall_back', 'x', d / 2 + 0.05, w + 0.2, h, 0.1, wall_m, back, tm)
    _wall(R, 'wall_left', 'y', -w / 2 - 0.05, d + 0.2, h, 0.1, wall_m, left, tm)
    if right_wall:
        _wall(R, 'wall_right', 'y', w / 2 + 0.05, d + 0.2, h, 0.1, wall_m, right, tm)
    if ceiling:
        G.box(R, 'ceiling', (w + 0.4, d + 0.4, 0.05), S('#f4efe4', 0.9), (0, 0, h + 0.025))
    return R


def _done(R, light, roomd, cam, anchors, coll):
    if light:
        L.apply(light, roomd, coll)
    return dict(root=R, cam=cam, anchors=anchors, room=roomd)


# ------------------------------------------------------------------ sets
def living_room(light='golden_hour', coll=None, wall=('#f2dfc0', '#e8cfa8'), couch='#3f7a4f', tv=False):
    w, d, h = 5.0, 4.0, 2.7
    R = room('living_room', w, d, h, MT.wallpaper(*wall, 'stripes', 7), MT.planks(), left=[(-0.35, 0.95, 0.9, 2.05)], coll=coll)
    P.couch('couch', (0, 1.45, 0), 0, coll, couch)
    P.rug_braided('rug', (0, 0.2, 0), 0, coll, rx=1.5, ry=0.9)
    P.floor_lamp('floor_lamp', (-1.45, 1.6, 0), 0, coll)
    G.box(R, 'side_table', (0.45, 0.45, 0.55), MT.wood('#8a5a34', '#a8743f'), (1.45, 1.6, 0.275), bevel=0.01)
    P.table_lamp('table_lamp', (1.45, 1.6, 0.55), 0, coll)
    P.mug('mug', (1.33, 1.5, 0.55), 0, coll)
    for i, (x, z, pk) in enumerate(((-0.55, 1.62, 'landscape'), (0.05, 1.7, 'family'), (0.6, 1.58, 'sunset'))):
        P.picture_frame('frame%d' % i, (x, d / 2, z), 0, coll, w_=0.38 if i != 1 else 0.3, h_=0.28 if i != 1 else 0.36, picture=pk)
    P.wall_clock('clock', (1.75, d / 2, 1.95), 0, coll)
    P.window('window', (-w / 2 - 0.05, 0.3, 1.475), 90, coll, w=1.3, h=1.15, sky={'night': 'night', 'golden_hour': 'golden'}.get(light, 'day'))
    P.curtains('curtains', (-w / 2 + 0.02, 0.3, 2.2), 90, coll, width=1.5, height=1.35, col='#d96c4e')
    P.plant('plant', (-2.0, 1.55, 0), 0, coll, size=1.3)
    P.shelves('shelves', (w / 2 - 0.2, 0.4, 0), -90, coll)
    P.ceiling_lamp('ceiling_lamp', (0, 0.2, h), 0, coll, power=35 if light == 'night' else 0.0, on=light == 'night')
    P.toys('toys', (-0.5, 0.0, 0), 20, coll, which=('blocks', 'ball'))
    if tv:
        P.tv_stand('tv_stand', (0.9, -1.7, 0), 180, coll)
    anchors = dict(couch_seats=[(-0.6, 1.3, 0.45), (0, 1.3, 0.45), (0.6, 1.3, 0.45)], rug=(0, 0.2, 0), window=(-2.2, 0.3, 0), door_side=(2.0, -1.0, 0))
    return _done(R, light, dict(c=(0, 0.3, 1.2), size=(w, d, h), window=((-w / 2, 0.3, 1.5), (1, 0, 0))),
                 ((0.35, -2.15, 1.12), (0, 1.1, 0.78), 30), anchors, coll)


def nursery(light='night', coll=None, wall=('#e3eef3', '#d2e3ec'), kid=False):
    w, d, h = 4.2, 3.6, 2.6
    R = room('kid_bedroom' if kid else 'nursery', w, d, h, MT.wallpaper(*wall, 'stripes', 9), MT.planks('#b98552', '#d09c62'),
             back=[(0.45, 1.45, 0.95, 2.0)], coll=coll)
    if kid:
        P.bed('bed', (-1.1, 0.75, 0), 0, coll, width=0.95, length=1.9, quilt='#e8475f', kid=True)
        P.toys('toys', (0.3, -0.3, 0), -15, coll, which=('truck', 'bear', 'ball'))
    else:
        P.crib('crib', (-1.0, 1.25, 0), 0, coll)
        P.toys('toys', (0.5, -0.4, 0), -20, coll, which=('bear', 'blocks', 'duck'))
    P.rocking_chair('rocking_chair', (1.35, 0.9, 0), -25, coll)
    P.rug_braided('rug', (0.1, 0.0, 0), 0, coll, rx=1.1, ry=0.75, cols=('#f2b8b0', '#fbf3e6', '#8fc6ee', '#f2d16b'))
    P.window('window', (0.95, d / 2 + 0.05, 1.475), 0, coll, w=0.95, h=1.0, sky='night' if light == 'night' else 'day')
    P.curtains('curtains', (0.95, d / 2 - 0.04, 2.15), 0, coll, width=1.25, height=1.2, col='#8fb3d9', open_=0.55)
    P.string_lights('string_lights', (-1.9, d / 2 - 0.05, 2.15), (-0.2, d / 2 - 0.05, 2.2), (0, 0, 0), 0, coll, n=12, droop=0.22)
    G.box(R, 'dresser', (0.9, 0.45, 0.8), S('#f2eadb', 0.6), (w / 2 - 0.5, -0.4, 0.4), bevel=0.01)
    for z in (0.22, 0.5):
        G.box(R, 'drawer', (0.82, 0.01, 0.22), S('#efe4d0', 0.6), (w / 2 - 0.5, -0.63, z), bevel=0.005)
    P.table_lamp('lamp', (w / 2 - 0.65, -0.4, 0.8), 0, coll, body='#f2c94c', power=14)
    P.picture_frame('frame', (-1.0, d / 2, 2.0) if not kid else (-1.1, d / 2, 1.6), 0, coll, w_=0.32, h_=0.25, picture='flowers')
    P.wall_clock('clock', (w / 2 - 0.5, d / 2, 1.9), 0, coll, r=0.13, time=(3, 20), rim='#8fb3d9')
    P.shelves('shelves', (-w / 2 + 0.2, -0.3, 0), 90, coll, h=1.2)
    anchors = dict(crib_side=(-1.0, 0.75, 0), rocking_chair=(1.35, 0.9, 0.5), rug=(0.1, 0.0, 0), window=(0.95, 1.4, 0))
    return _done(R, light, dict(c=(0, 0.4, 1.1), size=(w, d, h), window=((0.95, d / 2, 1.5), (0, -1, 0))),
                 ((0.4, -2.2, 1.2), (-0.1, 1.0, 0.75), 30), anchors, coll)


def kid_bedroom(light='sunny_window', coll=None):
    return nursery(light, coll, wall=('#f6e3c6', '#efd3a8'), kid=True)


def kitchen(light='sunny_window', coll=None):
    w, d, h = 5.0, 4.0, 2.7
    R = room('kitchen', w, d, h, MT.wallpaper('#f3ead6', '#f3ead6', 'plain'), MT.tiles('#f1ebe0', '#c9bfae', 0.4),
             back=[(-1.3, -0.3, 1.2, 2.1)], coll=coll)
    cab = S('#9fbf8a', 0.55); top = MT.wood('#c79358', '#dca86c', 4)
    for x0, x1 in ((-2.4, 0.9),):
        n = int((x1 - x0) / 0.6)
        for i in range(n):
            x = x0 + 0.3 + i * 0.6
            G.box(R, 'cabinet', (0.58, 0.6, 0.86), cab, (x, d / 2 - 0.3, 0.45), bevel=0.01)
            G.ball(R, 'knob', 0.015, S('#c9a45a', 0.3, metal=0.8), (x + 0.2, d / 2 - 0.61, 0.75))
            if not (-1.3 < x < -0.3):
                G.box(R, 'upper', (0.58, 0.35, 0.7), cab, (x, d / 2 - 0.18, 1.95), bevel=0.01)
        G.box(R, 'counter', (x1 - x0, 0.64, 0.04), top, ((x0 + x1) / 2, d / 2 - 0.31, 0.9))
    G.box(R, 'backsplash', (3.3, 0.02, 0.3), MT.gingham('#ffffff', '#8fb3d9', None, 14, 'splash'), (-0.75, d / 2 - 0.005, 1.07))
    G.box(R, 'sink', (0.6, 0.45, 0.05), S('#c9ced3', 0.25, metal=0.8), (-0.8, d / 2 - 0.32, 0.905))
    G.rod(R, (-0.8, d / 2 - 0.08, 0.92), (-0.8, d / 2 - 0.2, 1.18), 0.012, S('#c9ced3', 0.25, metal=0.8))
    for i, x in enumerate((0.25, 0.55)):
        G.torus(R, 'burner', 0.08, 0.008, S('#2a2a2a', 0.4), (x, d / 2 - 0.3, 0.925), seg=24, rseg=6)
    G.box(R, 'fridge', (0.75, 0.7, 1.85), S('#f4f1ea', 0.35), (1.5, d / 2 - 0.36, 0.925), bevel=0.04, seg=4)
    G.box(R, 'fridge_handle', (0.03, 0.04, 0.5), S('#c9ced3', 0.3, metal=0.8), (1.2, d / 2 - 0.73, 1.2))
    P.window('window', (-0.8, d / 2 + 0.05, 1.65), 0, coll, w=0.95, h=0.85, sky='day' if light != 'golden_hour' else 'golden')
    P.curtains('curtains', (-0.8, d / 2 - 0.03, 2.15), 0, coll, width=1.1, height=0.6, col='#e8475f', open_=0.7)
    P.plant('sill_plant', (-0.45, d / 2 - 0.1, 1.2), 0, coll, size=0.55)
    P.table_set('table', (0.2, -0.1, 0), 0, coll, round_=True, cloth='gingham', cloth_col='#d96c4e', chairs=2)
    P.plate_food('plate1', (0.0, -0.25, 0.76), 0, coll, food='pancakes'); P.mug('mug1', (0.35, -0.35, 0.76), 0, coll)
    P.plate_food('plate2', (0.4, 0.15, 0.76), 0, coll, food='eggs')
    P.ceiling_lamp('pendant', (0.2, -0.1, h), 0, coll, drop=0.75, on=light == 'night')
    P.wall_clock('clock', (2.45, 0.3, 1.9), -90, coll, time=(7, 45))
    P.groceries('counter_food', (0.6, d / 2 - 0.3, 0.92), 0, coll, n=4, spread=(0.5, 0.2), seed=9)
    anchors = dict(table_seats=[(0.2, 0.65, 0.45), (0.2, -0.85, 0.45)], stove=(0.4, 1.3, 0), sink=(-0.8, 1.3, 0), fridge=(1.5, 1.1, 0))
    return _done(R, light, dict(c=(0, 0.3, 1.2), size=(w, d, h), window=((-0.8, d / 2, 1.6), (0, -1, 0))),
                 ((0.9, -2.2, 1.2), (0, 0.6, 0.85), 30), anchors, coll)


def hallway(light='night', coll=None):
    w, d, h = 2.2, 6.0, 2.6
    R = room('hallway', w, d, h, MT.wallpaper('#e9dcc2', '#dcc9a6', 'dots', 10), MT.planks('#9a6a3e', '#b9844f'),
             back=[(-0.5, 0.5, 0.0, 2.1)], coll=coll)
    P.door('front_door', (0, d / 2 + 0.05, 0), 0, coll, col='#3f6f8f', open_deg=0)
    G.box(R, 'runner', (0.9, 4.5, 0.01), MT.stripes('#b9583e', '#e9c46a', None, 6, 'Y', 0.2, 'runner'), (0, 0.2, 0.005))
    for i, y in enumerate((-1.2, 0.0, 1.2)):
        P.picture_frame('frame%d' % i, (-w / 2, y, 1.55), 90, coll, w_=0.36, h_=0.28, picture=('landscape', 'family', 'sunset')[i])
    P.wall_lamp('lamp_l', (-w / 2, 2.2, 1.85), 90, coll); P.wall_lamp('lamp_r', (w / 2, 2.2, 1.85), -90, coll)
    G.box(R, 'hook_rail', (0.04, 1.0, 0.1), MT.wood('#8a5a34', '#a8743f'), (w / 2 - 0.02, 0.8, 1.7))
    for i, (y, c) in enumerate(((0.5, '#b9583e'), (0.85, '#3f7a4f'), (1.15, '#e9c46a'))):
        G.ball(R, 'coat', 0.16, S(c, 0.9, 0.3), (w / 2 - 0.15, y, 1.35), scale=(0.6, 0.9, 2.0))
    G.box(R, 'bench', (0.4, 1.0, 0.45), MT.wood('#8a5a34', '#a8743f'), (w / 2 - 0.25, 0.8, 0.225), bevel=0.01)
    for i in range(3):
        G.box(R, 'shoe', (0.1, 0.25, 0.08), S(('#5b3b28', '#d9453a', '#2f4f6f')[i], 0.6), (w / 2 - 0.25 - 0.08 + i * 0.08, 0.6 + i * 0.25, 0.04), bevel=0.02)
    G.box(R, 'console', (0.35, 0.8, 0.8), MT.wood('#8a5a34', '#a8743f'), (-w / 2 + 0.2, 2.2, 0.4), bevel=0.01)
    P.table_lamp('table_lamp', (-w / 2 + 0.2, 2.45, 0.8), 0, coll)
    P.plant('plant', (-w / 2 + 0.2, 1.95, 0.8), 0, coll, size=0.6)
    for y in (-1.0, 1.2):
        P.ceiling_lamp('ceil', (0, y, h), 0, coll, drop=0.25, shade='#f3e6c9', on=light == 'night', power=30)
    anchors = dict(door_inside=(0, 2.5, 0), middle=(0, 0.5, 0), coats=(0.7, 0.8, 0))
    return _done(R, light, dict(c=(0, 0.5, 1.2), size=(w, d, h), window=None),
                 ((0.15, -2.8, 1.25), (0, 2.5, 1.0), 28), anchors, coll)


def garage(light='garage_fluorescent', coll=None):
    w, d, h = 5.0, 4.0, 2.8
    R = room('garage', w, d, h, MT.wallpaper('#d8c9a8', '#d8c9a8', 'plain'), MT.noisy('#a89b89', '#c4b8a5', 3.0),
             left=[(-0.3, 0.7, 1.2, 2.0)], right=[(-1.4, 1.2, 0.0, 2.3)], coll=coll)
    G.box(R, 'garage_door', (0.05, 2.6, 2.3), MT.stripes('#e9e3d6', '#cfc7b6', None, 2.2, 'Z', 0.08, 'gdoor'), (w / 2 + 0.06, -0.1, 1.15))
    P.tools_pegboard('pegboard', (-0.05, d / 2 - 0.02, 1.6), 0, coll)
    G.box(R, 'shelf', (1.9, 0.25, 0.03), MT.wood('#9a6a3e', '#b9844f'), (-0.05, d / 2 - 0.13, 2.2))
    rnd = random.Random(3)
    for i in range(8):
        G.cyl(R, 'can', 0.07, 0.16 + 0.03 * (i % 3), S(['#2f5f9e', '#b8322a', '#efe3c8', '#4c7a4a'][i % 4], 0.5), (-0.9 + i * 0.24, d / 2 - 0.13, 2.215))
    P.workbench('workbench', (1.65, d / 2 - 0.35, 0), 0, coll, w=1.4)
    P.table_lamp('bench_lamp', (2.05, d / 2 - 0.45, 0.95), 0, coll, body='#4c7a4a', shade='#4c7a4a', power=16)
    P.bike('bike', (0, 0.0, 0), 0, coll)
    P.window('window', (-w / 2 - 0.05, 0.2, 1.6), 90, coll, w=0.95, h=0.75, sky='day')
    P.fluorescent_tube('tube', (0.2, 0.3, h - 0.03), 0, coll)
    for (x, y, s) in ((-2.1, 1.6, 0.5), (-2.1, 1.6, 0.4)):
        pass
    G.box(R, 'boxes1', (0.5, 0.45, 0.4), S('#b48a5a', 0.9), (-2.1, 1.55, 0.2)); G.box(R, 'boxes2', (0.42, 0.4, 0.35), S('#b48a5a', 0.9), (-2.08, 1.53, 0.58), rot=(0, 0, 0.15))
    G.torus(R, 'spare_tire', 0.25, 0.03, S('#1d1c1b', 0.7), (-1.3, d / 2 - 0.04, 1.32), rot=(math.radians(90), 0, 0))
    G.box(R, 'toolbox', (0.38, 0.22, 0.16), S('#b8322a', 0.45), (0.65, -0.75, 0.08), rot=(0, 0, -0.35), bevel=0.01)
    G.box(R, 'rag', (0.22, 0.18, 0.01), S('#c94a3c', 0.95), (-0.75, -0.45, 0.006), rot=(0, 0, 0.3))
    anchors = dict(bike_rear=(-0.55, 0.45, 0), bike_front=(0.8, 0.45, 0), bench=(1.6, 1.2, 0), door=(2.2, -0.1, 0))
    return _done(R, light, dict(c=(0, 0.3, 1.3), size=(w, d, h), window=((-w / 2, 0.2, 1.6), (1, 0, 0))),
                 ((0.1, -2.7, 0.95), (-0.1, 0.4, 0.75), 35), anchors, coll)


def supermarket(light='store', coll=None):
    w, d, h = 3.2, 9.0, 3.2
    R = G.root('supermarket', (0, 0, 0), 0, coll)
    G.box(R, 'floor', (w + 6, d + 4, 0.02), MT.tiles('#f4f1ea', '#d9d4c8', 0.5), (0, 0, -0.01))
    G.box(R, 'ceiling', (w + 6, d + 4, 0.05), S('#efece6', 0.9), (0, 0, h))
    G.box(R, 'back', (w + 6, 0.1, h), S('#e9e3d6', 0.9), (0, d / 2 + 1, h / 2))
    rnd = random.Random(11)
    pal = ['#d9453a', '#f2c94c', '#3f6f8f', '#5c8f55', '#e8812f', '#8a5a9a', '#fbf6ea', '#6fb3f2', '#f28f8f']
    for sx in (-1, 1):
        x = sx * w / 2
        for k in range(3):
            y0 = -d / 2 + 1.0 + k * 2.6
            G.box(R, 'unit', (0.5, 2.5, 1.9), S('#e6e1d8', 0.6), (x + sx * 0.25, y0 + 1.25, 0.95))
            for j in range(4):
                z = 0.15 + j * 0.45
                G.box(R, 'shelf', (0.55, 2.5, 0.03), S('#cfc9bf', 0.5), (x + sx * 0.02, y0 + 1.25, z))
                G.box(R, 'price', (0.01, 2.5, 0.04), S('#f2c94c', 0.5), (x - sx * 0.26, y0 + 1.25, z - 0.01))
                yy = y0 + 0.06
                while yy < y0 + 2.45:
                    c = S(rnd.choice(pal), 0.55); kind = rnd.random()
                    if kind < 0.5:
                        bw, bh = rnd.uniform(0.1, 0.16), rnd.uniform(0.18, 0.3)
                        for q in range(2):
                            G.box(R, 'pkg', (0.07, bw - 0.01, bh), c, (x - sx * (0.18 - q * 0.08), yy + bw / 2, z + 0.015 + bh / 2), bevel=0.004)
                        yy += bw
                    elif kind < 0.8:
                        for q in range(3):
                            G.cyl(R, 'can', 0.035, 0.11, c, (x - sx * (0.2 - q * 0.08), yy + 0.04, z + 0.015), seg=14)
                        yy += 0.085
                    else:
                        for q in range(2):
                            G.cyl(R, 'bottle', 0.035, 0.24, c, (x - sx * (0.2 - q * 0.1), yy + 0.04, z + 0.015), seg=14, r2=0.02)
                        yy += 0.09
    for y in (-2.5, 0.5, 3.5):
        P.fluorescent_tube('lights', (0, y, h - 0.03), 90, coll, length=1.6, power=0)
    sign = G.root('aisle_sign', (0, 1.5, 2.55), 0, coll); sign.parent = R
    G.box(sign, 'board', (1.1, 0.04, 0.38), S('#2f5f9e', 0.5), (0, 0, 0), bevel=0.02)
    G.text(sign, 'AISLE 4  SNACKS', 0.12, S('#fbf6ea', 0.5), (0, -0.03, 0))
    for sx in (-1, 1):
        G.rod(sign, (sx * 0.45, 0, 0.19), (sx * 0.45, 0, 0.62), 0.006, S('#888888', 0.4))
    P.shopping_cart('cart', (0.35, -1.6, 0), 15, coll)
    anchors = dict(aisle_front=(0, -2.5, 0), aisle_mid=(0, 0.5, 0), cart=(0.35, -1.6, 0))
    return _done(R, light, dict(c=(0, 0, 1.5), size=(w, d, h), window=None), ((0.2, -4.3, 1.4), (0, 2.0, 1.0), 30), anchors, coll)


def car(light='golden_hour', coll=None, col='#c94a3c'):
    """car interior seen from the back seat. Car faces +Y. Driver seat at x = -0.38"""
    R = G.root('car', (0, 0, 0), 0, coll)
    up = S('#5a5650', 0.9, 0.3); dash = S('#3b3835', 0.6); trim = S(col, 0.4)
    G.box(R, 'floor', (1.5, 3.0, 0.05), S('#3b3835', 0.9), (0, 0, 0.25))
    for sx in (-1, 1):
        x = sx * 0.38
        G.box(R, 'seat', (0.5, 0.5, 0.14), up, (x, 0.3, 0.5), bevel=0.05, seg=3)
        G.box(R, 'seatback', (0.5, 0.14, 0.62), up, (x, 0.05, 0.85), rot=(math.radians(-12), 0, 0), bevel=0.06, seg=3)
        G.box(R, 'headrest', (0.26, 0.1, 0.16), up, (x, -0.02, 1.27), bevel=0.04, seg=3)
        G.rod(R, (x - 0.07, 0.0, 1.16), (x - 0.07, 0.0, 1.2), 0.006, S('#888888', 0.3, metal=0.7))
        G.box(R, 'door_panel', (0.06, 2.4, 0.55), trim, (sx * 0.74, 0.1, 0.7), bevel=0.02)
        G.box(R, 'door_top', (0.08, 2.4, 0.06), dash, (sx * 0.74, 0.1, 1.0))
    G.box(R, 'back_seat', (1.4, 0.5, 0.16), up, (0, -0.9, 0.5), bevel=0.05, seg=3)
    G.box(R, 'back_rest', (1.4, 0.16, 0.6), up, (0, -1.15, 0.85), rot=(math.radians(-10), 0, 0), bevel=0.06, seg=3)
    G.box(R, 'dashboard', (1.45, 0.5, 0.3), dash, (0, 1.05, 0.95), bevel=0.06, seg=3)
    G.torus(R, 'wheel', 0.17, 0.018, S('#2a2826', 0.5), (-0.38, 0.75, 1.08), rot=(math.radians(65), 0, 0), seg=32, rseg=8)
    G.rod(R, (-0.38, 0.8, 1.06), (-0.38, 0.95, 0.98), 0.025, S('#2a2826', 0.5))
    G.box(R, 'roof', (1.5, 2.6, 0.05), S('#d9d2c4', 0.9), (0, 0.0, 1.55))
    for x in (-0.6, 0.6):
        G.rod(R, (x, 1.25, 1.1), (x, 0.85, 1.55), 0.035, dash)
    sky = 'golden' if light == 'golden_hour' else ('night' if light == 'night' else 'day')
    win = P.window('windshield', (0, 1.35, 1.3), 0, coll, w=1.3, h=0.42, sky=sky, sill=False); win.parent = R
    for sx in (-1, 1):
        sw = P.window('side', (sx * 0.78, 0.2, 1.25), -90 * sx, coll, w=1.6, h=0.45, sky=sky, sill=False); sw.parent = R
    G.box(R, 'mirror', (0.2, 0.03, 0.07), dash, (0, 1.1, 1.45), bevel=0.01)
    G.ball(R, 'air_freshener', 0.03, S('#5c8f55', 0.6), (0, 1.08, 1.33), scale=(1, 0.3, 1.4))
    G.area_light(R, 'cabin_fill', (0.1, -0.3, 1.45), 60, 0.8, (1.0, 0.82, 0.62), rot=(0, 0, 0))
    G.area_light(R, 'dash_bounce', (0, 0.9, 1.4), 40, 0.6, (1.0, 0.8, 0.6), rot=(math.radians(-60), 0, 0))
    anchors = dict(driver=(-0.38, 0.3, 0.55), passenger=(0.38, 0.3, 0.55), back_left=(-0.4, -0.9, 0.55), back_right=(0.4, -0.9, 0.55))
    return _done(R, light, dict(c=(0, 0.3, 1.0), size=(1.6, 3.0, 1.5), window=((0, 1.6, 1.3), (0, -1, 0))),
                 ((0.18, -1.0, 1.22), (-0.1, 1.2, 1.0), 24), anchors, coll)


def porch(light='outdoor_dusk', coll=None):
    R = G.root('porch', (0, 0, 0), 0, coll)
    G.box(R, 'ground', (30, 30, 0.02), MT.noisy('#7fae6a', '#94c27a', 1.5, 0.95, 'grass'), (0, 0, -0.01))
    siding = MT.stripes('#f4efe4', '#dcd6ca', None, 6.5, 'Z', 0.12, 'siding')
    G.box(R, 'house', (7, 0.2, 3.2), siding, (0, 2.1, 1.6))
    P.door('door', (0.9, 2.0, 0.32), 0, coll, col='#3f7a4f')
    P.window('window', (-1.1, 2.0, 1.75), 0, coll, w=1.0, h=1.0, sky='golden')
    G.box(R, 'deck', (5.0, 2.0, 0.3), MT.planks('#b98552', '#d09c62', '#6a4a2a', 0.12), (0, 1.0, 0.15))
    for i in range(2):
        G.box(R, 'step', (1.2, 0.3, 0.15), MT.wood('#b98552', '#d09c62'), (0, -0.15 - i * 0.3, 0.075 + 0.075 * (1 - i) - 0.0))
    G.box(R, 'roof', (5.4, 2.4, 0.12), S('#8a5a34', 0.7), (0, 1.0, 2.75))
    wt = S('#f4efe4', 0.6)
    for x in (-2.4, -0.7, 0.7, 2.4):
        G.box(R, 'post', (0.12, 0.12, 2.4), wt, (x, 0.05, 1.5))
    for sx in (-1, 1):
        x0, x1 = (sx * 2.4, sx * 0.7)
        G.box(R, 'rail', (abs(x1 - x0), 0.06, 0.06), wt, ((x0 + x1) / 2, 0.05, 1.15))
        for k in range(8):
            G.box(R, 'baluster', (0.03, 0.03, 0.8), wt, (x0 + (x1 - x0) * (k + 0.5) / 8, 0.05, 0.7))
    P.string_lights('string_lights', (-2.4, 0.05, 2.6), (2.4, 0.05, 2.6), (0, 0, 0), 0, coll, n=18, droop=0.25, lights=3)
    P.rocking_chair('rocker', (-1.6, 1.2, 0.3), 20, coll)
    P.plant('pot1', (-0.45, 1.75, 0.3), 0, coll, size=0.9); P.plant('pot2', (2.1, 1.7, 0.3), 0, coll, size=1.1, pot='#5b7fa8')
    for k in range(14):
        x = -7 + k * 0.5
        if -3 < x < 3:
            continue
        G.box(R, 'picket', (0.1, 0.03, 0.9), wt, (x, -1.5, 0.45))
    tr = G.root('tree', (-4.2, 0.5, 0), 0, coll); tr.parent = R
    G.cyl(tr, 'trunk', 0.14, 2.2, MT.wood('#6a4a2a', '#8a5a34', 10, axis='Z'), (0, 0, 0), r2=0.1)
    for (dx, dy, dz, r) in ((0, 0, 2.6, 0.9), (0.5, 0.2, 2.2, 0.7), (-0.5, -0.1, 2.3, 0.7), (0.1, 0.3, 3.1, 0.6)):
        G.ball(tr, 'leaves', r, S('#5c8f55', 0.8, 0.2), (dx, dy, dz))
    anchors = dict(porch_front=(0, 0.6, 0.3), steps=(0, -0.3, 0), rocker=(-1.6, 1.2, 0.3), lawn=(0, -1.0, 0))
    return _done(R, light, dict(c=(0, 0.5, 1.3), size=(6, 4, 3), window=None), ((0.4, -4.6, 1.3), (0, 0.8, 1.15), 30), anchors, coll)


def fair(light='outdoor_dusk', coll=None):
    R = G.root('fair', (0, 0, 0), 0, coll)
    G.box(R, 'ground', (40, 40, 0.02), MT.noisy('#c9a27a', '#dcb98f', 2.0, 0.95, 'dirt'), (0, 0, -0.01))
    names = (('CORN DOGS', '#d9453a'), ('LEMONADE', '#f2c94c'), ('TICKETS', '#3f6f8f'))
    for i, (txt, col) in enumerate(names):
        x = -3.2 + i * 3.2
        b = G.root('booth_%d' % i, (x, 3.0 + (i % 2) * 0.6, 0), 0, coll); b.parent = R
        G.box(b, 'counter', (2.2, 0.8, 1.0), MT.wood('#b98552', '#d09c62'), (0, 0, 0.5), bevel=0.01)
        G.box(b, 'back', (2.4, 0.1, 2.6), S('#efe2c8', 0.8), (0, 0.6, 1.3))
        for sx in (-1, 1):
            G.box(b, 'post', (0.1, 0.1, 2.6), S('#efe2c8', 0.6), (sx * 1.15, -0.4, 1.3))
        G.box(b, 'awning', (2.5, 1.3, 0.04), MT.stripes('#ffffff', col, None, 5, 'X', 0.5, 'awning%d' % i), (0, -0.1, 2.6), rot=(math.radians(-14), 0, 0))
        G.box(b, 'sign', (1.7, 0.06, 0.38), S('#fbf6ea', 0.6), (0, -0.45, 2.15), bevel=0.02)
        G.text(b, txt, 0.2, S(col, 0.5), (0, -0.49, 2.15))
        P.groceries('booth_goods', (0, -0.1, 1.0), 0, coll, n=6, spread=(1.6, 0.3), seed=20 + i).parent = b
    for k in range(3):
        P.string_lights('lights%d' % k, (-5 + k * 3.3, 1.5, 3.2), (-1.7 + k * 3.3, 1.5, 3.2), (0, 0, 0), 0, coll, n=10, droop=0.35, lights=1)
    fw = G.root('ferris', (5.5, 12, 0), 0, coll); fw.parent = R
    wm = S('#f4efe4', 0.5)
    G.torus(fw, 'wheel', 4.0, 0.06, wm, (0, 0, 5.0), rot=(math.radians(90), 0, 0), seg=64)
    G.torus(fw, 'wheel2', 3.6, 0.04, wm, (0, 0, 5.0), rot=(math.radians(90), 0, 0), seg=64)
    for k in range(12):
        a = k * math.pi / 6
        G.rod(fw, (0, 0, 5.0), (4 * math.cos(a), 0, 5.0 + 4 * math.sin(a)), 0.03, wm)
        G.box(fw, 'gondola', (0.5, 0.5, 0.45), S(['#d9453a', '#f2c94c', '#3f6f8f', '#5c8f55'][k % 4], 0.5), (4 * math.cos(a), 0, 5.0 + 4 * math.sin(a) - 0.4), bevel=0.06)
        G.ball(fw, 'bulb', 0.08, MT.emission('#ffd27a', 6), (4 * math.cos(a + 0.26), -0.06, 5.0 + 4 * math.sin(a + 0.26)), seg=8, rings=4)
    for sx in (-1, 1):
        G.rod(fw, (sx * 2.2, 0, 0), (0, 0, 5.0), 0.12, wm)
    for (x, y) in ((-4.3, 0.8), (4.2, 0.4)):
        G.box(R, 'hay', (1.0, 0.6, 0.5), MT.noisy('#d9b65a', '#e8c873', 18, 0.95, 'hay'), (x, y, 0.25), rot=(0, 0, 0.3), bevel=0.05)
    anchors = dict(alley_front=(0, -0.5, 0), booth_mid=(0, 2.2, 0), alley_back=(0, 5.0, 0))
    return _done(R, light, dict(c=(0, 2.0, 1.5), size=(10, 8, 4), window=None), ((0.4, -4.2, 1.5), (0, 3.0, 1.4), 30), anchors, coll)


SETS = dict(living_room=living_room, nursery=nursery, kid_bedroom=kid_bedroom, kitchen=kitchen, hallway=hallway,
            garage=garage, supermarket=supermarket, car=car, porch=porch, fair=fair)


def build(name, light=None, coll=None, **kw):
    fn = SETS[name]
    return fn(light, coll, **kw) if light else fn(coll=coll, **kw)
