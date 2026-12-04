"""Maybeville prop library. Every prop: fn(name, loc=(x,y,z), rot=deg_z, coll=None, **options) -> root Empty.
Props face -Y (towards the camera) by default; lamps carry their own light. Sizes in metres.
Groups: LIGHTS (floor_lamp, table_lamp, wall_lamp, ceiling_lamp, string_lights, fluorescent_tube)
        FURNITURE (couch, armchair, bed, crib, rocking_chair, table_set, shelves, tv_stand)
        DECOR (picture_frame, wall_clock, plant, rug_braided, curtains, books, door, window)
        SMALL (phone, controller, tv, toys, plate_food, mug, cake, shopping_cart, groceries, bike, tools_pegboard)"""
import math, random
import numpy as np
import bpy
from mathutils import Vector
import geo as G
import mats as MT

S = MT.solid


def _r(name, loc, rot, coll):
    return G.root(name, loc, rot, coll)


# ============================================================ LIGHTS
def floor_lamp(name='floor_lamp', loc=(0, 0, 0), rot=0, coll=None, shade='#efe2c4', metal='#3a3330', on=True, power=45):
    R = _r(name, loc, rot, coll); m = S(metal, 0.4, metal=0.6)
    G.cyl(R, 'base', 0.16, 0.03, m, (0, 0, 0))
    G.rod(R, (0, 0, 0.03), (0, 0, 1.45), 0.012, m)
    sh = MT.emission(shade, 1.6) if on else S(shade, 0.8)
    G.cyl(R, 'shade', 0.21, 0.3, sh, (0, 0, 1.35), r2=0.13, cap=False)
    if on:
        G.point_light(R, name + '_light', (0, 0, 1.45), power, (1.0, 0.72, 0.42), 0.08)
    return R


def table_lamp(name='table_lamp', loc=(0, 0, 0), rot=0, coll=None, body='#7fa08a', shade='#f3e6c9', on=True, power=18):
    R = _r(name, loc, rot, coll)
    G.ball(R, 'body', 0.075, S(body, 0.35), (0, 0, 0.08), scale=(1, 1, 1.1))
    G.rod(R, (0, 0, 0.15), (0, 0, 0.27), 0.008, S('#c9a45a', 0.3, metal=0.8))
    G.cyl(R, 'shade', 0.13, 0.15, MT.emission(shade, 1.4) if on else S(shade), (0, 0, 0.22), r2=0.085, cap=False)
    if on:
        G.point_light(R, name + '_light', (0, 0, 0.27), power, (1.0, 0.72, 0.42), 0.04)
    return R


def wall_lamp(name='wall_lamp', loc=(0, 0, 0), rot=0, coll=None, shade='#f0dfbd', on=True, power=12):
    """sconce: loc is ON the wall, lamp sticks out towards -Y"""
    R = _r(name, loc, rot, coll); m = S('#b38b4a', 0.3, metal=0.8)
    G.cyl(R, 'plate', 0.05, 0.015, m, (0, 0, 0), rot=(math.radians(90), 0, 0))
    G.rod(R, (0, 0, 0), (0, -0.14, 0.04), 0.008, m)
    G.cyl(R, 'shade', 0.08, 0.12, MT.emission(shade, 1.5) if on else S(shade), (0, -0.16, 0.0), r2=0.05, cap=False)
    if on:
        G.point_light(R, name + '_light', (0, -0.16, 0.08), power, (1.0, 0.72, 0.42), 0.03)
    return R


def ceiling_lamp(name='ceiling_lamp', loc=(0, 0, 2.6), rot=0, coll=None, shade='#e8c46a', drop=0.6, on=True, power=60):
    """pendant: loc = ceiling point"""
    R = _r(name, loc, rot, coll)
    G.rod(R, (0, 0, 0), (0, 0, -drop), 0.004, S('#222222', 0.5))
    dome = G.ball(R, 'dome', 0.2, S(shade, 0.45), (0, 0, -drop - 0.02), scale=(1, 1, 0.6))
    G.ball(R, 'bulb', 0.05, MT.emission('#fff0cf', 8 if on else 0), (0, 0, -drop - 0.1))
    if on:
        G.point_light(R, name + '_light', (0, 0, -drop - 0.14), power, (1.0, 0.76, 0.48), 0.05)
    return R


def string_lights(name='string_lights', p0=(0, 0, 2), p1=(2, 0, 2), loc=(0, 0, 0), rot=0, coll=None, n=14, droop=0.18,
                  cols=('#ffd27a', '#ffb05c', '#ff8a6a', '#fff1c4'), glow=6.0, lights=2):
    R = _r(name, loc, rot, coll)
    pts = G.sag(p0, p1, 12, droop)
    G.tube(R, pts, 0.003, S('#2b2a28', 0.6), 'wire')
    full = G.sag(p0, p1, n + 1, droop)
    for i, p in enumerate(full[1:-1]):
        G.ball(R, 'bulb', 0.018, MT.emission(cols[i % len(cols)], glow), Vector(p) - Vector((0, 0, 0.025)), scale=(1, 1, 1.3), seg=12, rings=6)
    for k in range(lights):
        p = full[int((k + 0.5) * len(full) / lights)]
        G.point_light(R, name + '_l', Vector(p) - Vector((0, 0, 0.05)), 8, (1.0, 0.72, 0.45), 0.2)
    return R


def fluorescent_tube(name='fluorescent', loc=(0, 0, 2.7), rot=0, coll=None, length=1.2, power=160):
    R = _r(name, loc, rot, coll)
    G.box(R, 'fixture', (length + 0.1, 0.16, 0.05), S('#efe9dc', 0.6), (0, 0, 0.0))
    G.cyl(R, 'tube', 0.02, length, MT.emission('#fff1dc', 6), (-length / 2, 0, -0.04), rot=(0, math.radians(90), 0))
    G.area_light(R, name + '_light', (0, 0, -0.07), power, length, (1.0, 0.92, 0.8), sy=0.2)
    return R


# ============================================================ FURNITURE
def couch(name='couch', loc=(0, 0, 0), rot=0, coll=None, color='#3f7a4f', width=2.0, legs='#5a3a22', pillows=('#e9c46a', '#d96c4e'), throw='#e9dcc4'):
    """the green couch from the controller reel: deep seat cushions, rolled arms, two pillows, a throw"""
    R = _r(name, loc, rot, coll); m = S(color, 0.85, 0.35); lg = S(legs, 0.5)
    d = 0.9; w = width
    G.box(R, 'base', (w, d, 0.22), m, (0, 0, 0.2), bevel=0.04)
    G.box(R, 'back', (w, 0.24, 0.5), m, (0, d / 2 - 0.12, 0.55), bevel=0.08, seg=4)
    for sx in (-1, 1):
        G.box(R, 'arm', (0.2, d, 0.36), m, (sx * (w / 2 - 0.1), 0, 0.45), bevel=0.09, seg=4)
    n = 3 if w > 1.6 else 2; cw = (w - 0.4) / n
    for i in range(n):
        x = -w / 2 + 0.2 + cw * (i + 0.5)
        G.box(R, 'seat', (cw - 0.02, d - 0.26, 0.14), m, (x, -0.1, 0.38), bevel=0.06, seg=4)
        G.box(R, 'backc', (cw - 0.02, 0.18, 0.4), m, (x, d / 2 - 0.28, 0.66), rot=(math.radians(-10), 0, 0), bevel=0.08, seg=4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.cyl(R, 'leg', 0.025, 0.1, lg, (sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), 0), r2=0.018)
    for i, pc in enumerate(pillows):
        sx = -1 if i == 0 else 1
        G.box(R, 'pillow', (0.36, 0.14, 0.34), S(pc, 0.9, 0.3), (sx * (w / 2 - 0.42), d / 2 - 0.38, 0.62), rot=(math.radians(-14), 0, math.radians(sx * 8)), bevel=0.06, seg=4)
    if throw:
        G.box(R, 'throw', (0.5, 0.6, 0.04), MT.stripes(throw, '#b9583e', None, 10, 'X', 0.15, 'throw'), (w / 2 - 0.35, 0.05, 0.47), rot=(0.05, 0, 0.2), bevel=0.02)
    return R


def armchair(name='armchair', loc=(0, 0, 0), rot=0, coll=None, color='#c96f4a'):
    R = couch(name, loc, rot, coll, color, width=0.95, pillows=('#efe2c8',), throw=None)
    return R


def bed(name='bed', loc=(0, 0, 0), rot=0, coll=None, width=1.0, length=2.0, quilt='#7fa6d6', quilt2='#ffffff', wood='#a8743f', kid=False):
    """head of the bed at +Y (against the wall), foot towards the camera"""
    R = _r(name, loc, rot, coll); wd = MT.wood(wood, '#c48a50', 6)
    G.box(R, 'frame', (width + 0.08, length + 0.08, 0.22), wd, (0, 0, 0.2), bevel=0.02)
    G.box(R, 'mattress', (width, length, 0.18), S('#f6f1e7', 0.9), (0, 0, 0.38), bevel=0.05, seg=4)
    G.box(R, 'quilt', (width + 0.1, length * 0.66, 0.06), MT.gingham(quilt2, quilt, None, 6.0, name + '_quilt'), (0, -length * 0.17, 0.5), bevel=0.03, seg=3)
    G.box(R, 'fold', (width + 0.1, 0.18, 0.08), S(quilt2, 0.9, 0.3), (0, length * 0.15, 0.51), bevel=0.04)
    G.box(R, 'pillow', (width * 0.7, 0.36, 0.13), S('#ffffff', 0.9, 0.3), (0, length / 2 - 0.28, 0.53), bevel=0.06, seg=4)
    G.box(R, 'headboard', (width + 0.1, 0.07, 0.75 if not kid else 0.6), wd, (0, length / 2 + 0.03, 0.55), bevel=0.03)
    G.box(R, 'footboard', (width + 0.1, 0.06, 0.35), wd, (0, -length / 2 - 0.03, 0.35), bevel=0.03)
    return R


def crib(name='crib', loc=(0, 0, 0), rot=0, coll=None, wood='#f2eadb', blanket='#f2b8b0', mobile=True):
    R = _r(name, loc, rot, coll); w, d, h = 1.25, 0.68, 0.95
    m = S(wood, 0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(R, 'post', (0.05, 0.05, h), m, (sx * w / 2, sy * d / 2, h / 2), bevel=0.01)
    for sy in (-1, 1):
        for z in (0.32, h - 0.03):
            G.box(R, 'rail', (w, 0.045, 0.045), m, (0, sy * d / 2, z), bevel=0.012)
        for i in range(13):
            x = -w / 2 + 0.09 + i * (w - 0.18) / 12
            G.cyl(R, 'slat', 0.011, h - 0.38, m, (x, sy * d / 2, 0.34))
    for sx in (-1, 1):
        G.box(R, 'end', (0.04, d, h - 0.33), m, (sx * w / 2, 0, (h + 0.33) / 2), bevel=0.01)
    G.box(R, 'mattress', (w - 0.06, d - 0.06, 0.1), S('#fbf8f2', 0.9), (0, 0, 0.36), bevel=0.03)
    G.box(R, 'blanket', (w * 0.45, d * 0.8, 0.04), MT.stripes('#fbf3e6', blanket, None, 18, 'X', 0.5, name + '_bl'), (-0.15, 0, 0.43), bevel=0.02)
    if mobile:
        G.rod(R, (w / 2, 0, h), (w / 2 - 0.05, 0, h + 0.55), 0.01, m)
        G.rod(R, (w / 2 - 0.05, 0, h + 0.55), (0.1, 0, h + 0.55), 0.008, m)
        for i, c in enumerate(('#f2c94c', '#8fc6ee', '#f28f8f', '#9fd6a5')):
            a = i * math.pi / 2; p = Vector((0.1 + 0.16 * math.cos(a), 0.16 * math.sin(a), h + 0.32))
            G.rod(R, (0.1, 0, h + 0.55), p + Vector((0, 0, 0.06)), 0.002, S('#ffffff'))
            G.ball(R, 'toy', 0.04, S(c, 0.6), p, scale=(1, 1, 0.8) if i % 2 else (1, 1, 1))
    return R


def rocking_chair(name='rocking_chair', loc=(0, 0, 0), rot=0, coll=None, wood='#8a5a34', cushion='#d98c6a'):
    R = _r(name, loc, rot, coll); wd = MT.wood(wood, '#a8743f', 8)
    for sx in (-1, 1):
        arc_pts = [(sx * 0.24, 0.9 * math.sin(a), 0.92 - 0.9 * math.cos(a)) for a in [math.radians(-24 + 48 * k / 8) for k in range(9)]]
        G.tube(R, arc_pts, 0.02, wd, 'runner')
        for y in (-0.22, 0.2):
            G.rod(R, (sx * 0.24, y, 0.05), (sx * 0.24, y, 0.45), 0.018, wd)
        G.rod(R, (sx * 0.24, 0.2, 0.45), (sx * 0.24, 0.32, 1.05), 0.02, wd)
        G.rod(R, (sx * 0.24, -0.22, 0.65), (sx * 0.24, 0.22, 0.68), 0.018, wd)
    G.box(R, 'seat', (0.52, 0.48, 0.04), wd, (0, 0, 0.46), bevel=0.01)
    G.box(R, 'cushion', (0.46, 0.42, 0.06), S(cushion, 0.9, 0.3), (0, -0.01, 0.51), bevel=0.025)
    for i in range(5):
        x = -0.16 + i * 0.08
        G.rod(R, (x, 0.22, 0.48), (x, 0.32, 1.0), 0.01, wd)
    G.box(R, 'top', (0.56, 0.05, 0.08), wd, (0, 0.32, 1.04), rot=(math.radians(-12), 0, 0), bevel=0.015)
    return R


def table_set(name='table', loc=(0, 0, 0), rot=0, coll=None, round_=True, cloth='gingham', cloth_col='#8fb3d9', chairs=2, wood='#a8743f'):
    R = _r(name, loc, rot, coll); wd = MT.wood(wood, '#c48a50', 6)
    top_z = 0.75
    if round_:
        G.cyl(R, 'top', 0.55, 0.04, wd, (0, 0, top_z - 0.04), seg=48)
        G.cyl(R, 'pedestal', 0.06, top_z - 0.04, wd, (0, 0, 0))
        G.cyl(R, 'foot', 0.25, 0.04, wd, (0, 0, 0), seg=32)
        if cloth:
            cm = MT.gingham('#ffffff', cloth_col, None, 10, name + '_cloth') if cloth == 'gingham' else S(cloth_col, 0.9)
            G.cyl(R, 'cloth', 0.6, 0.22, cm, (0, 0, top_z - 0.215), r2=0.6, seg=48)
            G.cyl(R, 'cloth_top', 0.6, 0.01, cm, (0, 0, top_z), seg=48)
    else:
        G.box(R, 'top', (1.4, 0.85, 0.05), wd, (0, 0, top_z - 0.025), bevel=0.01)
        for sx in (-1, 1):
            for sy in (-1, 1):
                G.box(R, 'leg', (0.06, 0.06, top_z - 0.05), wd, (sx * 0.62, sy * 0.36, (top_z - 0.05) / 2))
    for i in range(chairs):
        a = math.pi / 2 + i * 2 * math.pi / max(chairs, 1)
        chair(name + '_chair', (math.cos(a) * 0.75, math.sin(a) * 0.75, 0), math.degrees(a) - 90 + 180, coll, wood).parent = R
    return R


def chair(name='chair', loc=(0, 0, 0), rot=0, coll=None, wood='#a8743f'):
    R = _r(name, loc, rot, coll); wd = MT.wood(wood, '#c48a50', 7)
    G.box(R, 'seat', (0.42, 0.4, 0.04), wd, (0, 0, 0.45), bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(R, 'leg', (0.035, 0.035, 0.45), wd, (sx * 0.18, sy * 0.17, 0.225))
        G.box(R, 'post', (0.035, 0.035, 0.45), wd, (sx * 0.18, 0.17, 0.67))
    for z in (0.75, 0.86):
        G.box(R, 'slat', (0.38, 0.025, 0.06), wd, (0, 0.17, z), bevel=0.008)
    return R


def shelves(name='shelves', loc=(0, 0, 0), rot=0, coll=None, w=0.9, h=1.6, wood='#b98552', fill=True, seed=1):
    R = _r(name, loc, rot, coll); wd = MT.wood(wood, '#cf9a62', 6); d = 0.3
    for sx in (-1, 1):
        G.box(R, 'side', (0.03, d, h), wd, (sx * w / 2, 0, h / 2))
    G.box(R, 'back', (w, 0.015, h), wd, (0, d / 2, h / 2))
    n = 4
    for i in range(n + 1):
        G.box(R, 'board', (w, d, 0.025), wd, (0, 0, 0.02 + i * (h - 0.04) / n))
    if fill:
        rnd = random.Random(seed)
        for i in range(n):
            z0 = 0.035 + i * (h - 0.04) / n
            if i % 2 == 0:
                books(name + '_books', (-w / 2 + 0.05, 0, z0), 0, coll, count=rnd.randint(7, 12), seed=seed + i).parent = R
                G.ball(R, 'deco', 0.05, S(rnd.choice(['#e9c46a', '#8fc6ee', '#f28f8f']), 0.5), (w / 2 - 0.12, 0, z0 + 0.05))
            else:
                plant(name + '_plant', (-w / 4, 0, z0), 0, coll, size=0.5).parent = R
                picture_frame(name + '_ph', (w / 4, 0.06, z0 + 0.11), 0, coll, w_=0.14, h_=0.18, standing=True, seed=seed + i).parent = R
    return R


def tv_stand(name='tv_stand', loc=(0, 0, 0), rot=0, coll=None, wood='#8a5a34', screen='cartoon', console=True):
    R = _r(name, loc, rot, coll); wd = MT.wood(wood, '#a8743f', 6)
    G.box(R, 'cabinet', (1.3, 0.42, 0.5), wd, (0, 0, 0.27), bevel=0.015)
    for sx in (-1, 1):
        G.box(R, 'door', (0.6, 0.01, 0.38), wd, (sx * 0.32, -0.215, 0.27), bevel=0.005)
        G.ball(R, 'knob', 0.012, S('#c9a45a', 0.3, metal=0.8), (sx * 0.06, -0.225, 0.3))
    for sx in (-1, 1):
        G.cyl(R, 'leg', 0.02, 0.04, wd, (sx * 0.58, 0, 0))
    tv(name + '_tv', (0, 0.02, 0.52), 0, coll, screen=screen).parent = R
    if console:
        G.box(R, 'console', (0.3, 0.2, 0.06), S('#2a2a2c', 0.4), (0.38, -0.05, 0.55), bevel=0.01)
        G.ball(R, 'console_led', 0.005, MT.emission('#5fd36a', 6), (0.25, -0.151, 0.56))
    return R


# ============================================================ DECOR
def _paint(kind, w=256, h=192, seed=0):
    """small painted pictures for frames / screens: landscape, sunset, family, cartoon, chat, flowers"""
    v, u = np.mgrid[0:h, 0:w]; u = u / (w - 1); v = v / (h - 1)
    img = np.ones((h, w, 4))
    def col(c): return np.array(MT.hexc(c))
    if kind in ('landscape', 'sunset'):
        top, bot = (col('#8fc1e3'), col('#fbe3b0')) if kind == 'landscape' else (col('#f29a76'), col('#fde0a6'))
        img[..., :3] = bot * (1 - v[..., None]) + top * v[..., None]
        sun = ((u - 0.68) ** 2 + (v - 0.62) ** 2) < 0.012
        img[sun, :3] = col('#fff3c4' if kind == 'landscape' else '#ffd27a')
        hill1 = v < 0.32 + 0.1 * np.sin(u * 5.0 + seed)
        hill2 = v < 0.2 + 0.08 * np.sin(u * 7.0 + 2 + seed)
        img[hill1, :3] = col('#7fae6a'); img[hill2, :3] = col('#5c8f55')
    elif kind == 'family':
        img[..., :3] = col('#cfe3ef')
        for i, (x, s, c) in enumerate(((0.3, 1.0, '#d9453a'), (0.5, 0.75, '#f2c94c'), (0.7, 1.0, '#3f7a4f'))):
            body = ((u - x) ** 2 / 0.006 + (v - 0.25 * s) ** 2 / (0.04 * s) < 1)
            head = ((u - x) ** 2 + (v - 0.55 * s) ** 2) < 0.008 * s
            img[body, :3] = col(c); img[head, :3] = col('#eab08c')
    elif kind == 'cartoon':
        img[..., :3] = col('#7cc6f2') * (0.7 + 0.3 * v[..., None])
        img[v < 0.3, :3] = col('#8ed27a')
        blob = ((u - 0.45) ** 2 / 0.02 + (v - 0.45) ** 2 / 0.04) < 1
        img[blob, :3] = col('#f2c94c')
        eye = ((u - 0.48) ** 2 + (v - 0.55) ** 2) < 0.0006
        img[eye, :3] = col('#222222')
    elif kind == 'chat':
        img[..., :3] = col('#f4f1ea')
        for i in range(5):
            y0 = 0.85 - i * 0.17; left = i % 2 == 0
            x0, x1 = (0.08, 0.62) if left else (0.38, 0.92)
            bub = (u > x0) & (u < x1) & (v < y0) & (v > y0 - 0.11)
            img[bub, :3] = col('#e3e0d8' if left else '#6fb3f2')
        heart = ((u - 0.75) ** 2 + (v - 0.15) ** 2) < 0.002
        img[heart, :3] = col('#e8475f')
    elif kind == 'flowers':
        img[..., :3] = col('#f3e6cf')
        rnd = np.random.default_rng(seed)
        for _ in range(9):
            cx, cy = rnd.uniform(0.15, 0.85), rnd.uniform(0.3, 0.85)
            img[((u - cx) ** 2 + (v - cy) ** 2) < 0.004, :3] = col(rnd.choice(['#e8475f', '#f2c94c', '#8fb3d9', '#f28f8f']))
        img[(np.abs(u - 0.5) < 0.012) & (v < 0.5), :3] = col('#5c8f55')
    return img


def picture_frame(name='frame', loc=(0, 0, 0), rot=0, coll=None, w_=0.4, h_=0.3, picture='landscape', frame='#7a5230', standing=False, seed=0):
    """hangs on a wall: loc on the wall surface, picture faces -Y"""
    R = _r(name, loc, rot, coll)
    fm = S(frame, 0.5); t = 0.03
    for (sx, sz, ww, hh) in ((0, 1, w_ + 2 * t, t), (0, -1, w_ + 2 * t, t), (1, 0, t, h_), (-1, 0, t, h_)):
        G.box(R, 'bar', (ww, 0.025, hh), fm, (sx * (w_ / 2 + t / 2), -0.0125, sz * (h_ / 2 + t / 2)), bevel=0.004)
    pics = ('landscape', 'sunset', 'family', 'flowers')
    pk = picture if picture != 'random' else pics[seed % len(pics)]
    if standing:
        pk = pics[seed % len(pics)]
    img = _paint(pk, 192, int(192 * h_ / w_), seed)
    G.plane(R, 'pic', w_, h_, MT.image_mat(name + '_pic_' + pk + str(seed), img, img.shape[1], img.shape[0], 0.8, alpha=False), (0, -0.006, 0))
    if standing:
        G.box(R, 'stand', (0.02, 0.08, h_ * 0.8), fm, (0, 0.05, -h_ * 0.05), rot=(math.radians(-15), 0, 0))
    return R


def wall_clock(name='clock', loc=(0, 0, 0), rot=0, coll=None, r=0.16, time=(9, 13), rim='#b9583e'):
    R = _r(name, loc, rot, coll)
    G.cyl(R, 'rim', r, 0.04, S(rim, 0.4), (0, 0, 0), rot=(math.radians(90), 0, 0), seg=48)
    G.cyl(R, 'face', r * 0.88, 0.042, S('#fbf6ea', 0.6), (0, 0.001, 0), rot=(math.radians(90), 0, 0), seg=48)
    dk = S('#2a2522', 0.5)
    for i in range(12):
        a = i * math.pi / 6
        G.box(R, 'tick', (0.008, 0.01, 0.025 if i % 3 else 0.04), dk, (math.sin(a) * r * 0.72, -0.045, math.cos(a) * r * 0.72), rot=(0, a, 0))
    hh, mm = time
    for L, a, wdt in ((r * 0.45, (hh % 12 + mm / 60) * math.pi / 6, 0.014), (r * 0.68, mm * math.pi / 30, 0.009)):
        G.box(R, 'hand', (wdt, 0.008, L), dk, (math.sin(a) * L / 2, -0.05, math.cos(a) * L / 2), rot=(0, a, 0))
    G.cyl(R, 'pin', 0.012, 0.012, dk, (0, -0.045, 0), rot=(math.radians(90), 0, 0))
    return R


def plant(name='plant', loc=(0, 0, 0), rot=0, coll=None, size=1.0, pot='#c96f4a', leaf='#5c8f55', seed=2):
    R = _r(name, loc, rot, coll); rnd = random.Random(seed)
    G.cyl(R, 'pot', 0.11 * size, 0.2 * size, S(pot, 0.6), (0, 0, 0), r2=0.14 * size)
    G.cyl(R, 'soil', 0.13 * size, 0.01, S('#4a3222', 0.9), (0, 0, 0.19 * size))
    lm = [S(leaf, 0.6, 0.2), S('#6fa363', 0.6, 0.2), S('#4b7a46', 0.6, 0.2)]
    for i in range(11):
        a = rnd.uniform(0, 2 * math.pi); tilt = rnd.uniform(0.2, 0.9); L = rnd.uniform(0.22, 0.38) * size
        p = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt))) * L * 0.6 + Vector((0, 0, 0.2 * size))
        G.ball(R, 'leaf', 0.1 * size, lm[i % 3], p, scale=(0.45, 0.18, 1.0) if True else None,
               rot=(tilt * math.cos(a), tilt * math.sin(a) * -1, a))
    return R


def rug_braided(name='rug', loc=(0, 0, 0), rot=0, coll=None, rx=1.0, ry=0.65, cols=('#c96f4a', '#e9c46a', '#7fa6d6', '#efe2c8', '#9fbf8a'), coil=0.045):
    """oval braided rug: many thin touching coils (about 4.5 cm each), colours repeating in bands"""
    R = _r(name, loc, rot, coll); n = max(4, int(rx / coil))
    mats_ = [S(c, 0.95, 0.3) for c in cols]
    for i in range(n):
        a_, b_ = coil * (i + 0.7), (ry / rx) * coil * (i + 0.7)
        pts = [(a_ * math.cos(t), b_ * math.sin(t), 0.008) for t in [2 * math.pi * k / 40 for k in range(41)]]
        tb = G.tube(R, pts, coil * 0.52, mats_[(i // 2) % len(mats_)], 'coil', res=1)
        tb.scale = (1, 1, 0.38)
    G.cyl(R, 'centre', coil * 0.9, 0.012, mats_[0], (0, 0, 0)).scale = (1, ry / rx, 1)
    return R


def curtains(name='curtains', loc=(0, 0, 0), rot=0, coll=None, width=1.2, height=1.4, col='#d96c4e', pattern='gingham', open_=0.6):
    """two wavy panels on a rod; loc = rod centre (rod is at the top). open_ 0 = closed, 1 = fully open"""
    import bmesh
    R = _r(name, loc, rot, coll)
    G.rod(R, (-width / 2 - 0.1, 0, 0), (width / 2 + 0.1, 0, 0), 0.012, S('#7a5230', 0.4))
    cm = MT.gingham('#ffffff', col, None, 12, name + '_g') if pattern == 'gingham' else S(col, 0.9, 0.3)
    pw = width / 2 * (1 - open_ * 0.65)
    for sx in (-1, 1):
        me = bpy.data.meshes.new('panel'); bm = bmesh.new(); cols_, rows_ = 24, 8; vs = []
        for j in range(rows_ + 1):
            z = -height * j / rows_
            row = []
            for i in range(cols_ + 1):
                x = pw * i / cols_
                gather = 1.0 - 0.35 * (j / rows_) * open_
                row.append(bm.verts.new((x * gather, 0.035 * math.sin(i / cols_ * 6 * math.pi), z)))
            vs.append(row)
        for j in range(rows_):
            for i in range(cols_):
                bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
        uvl = bm.loops.layers.uv.new()
        for f in bm.faces:
            for l in f.loops:
                l[uvl].uv = (l.vert.co.x, l.vert.co.z)
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = G._obj(R, 'panel', me, cm, (sx * width / 2, -0.03, -0.02), scale=(-sx, 1, 1))
        sol = ob.modifiers.new('t', 'SOLIDIFY'); sol.thickness = 0.008
    return R


def books(name='books', loc=(0, 0, 0), rot=0, coll=None, count=8, seed=0, lying=False):
    R = _r(name, loc, rot, coll); rnd = random.Random(seed); x = 0
    cols = ['#b9583e', '#3f6f8f', '#e9c46a', '#5c8f55', '#8a5a9a', '#d98c6a', '#2f4f6f', '#c9b36a']
    for i in range(count):
        t = rnd.uniform(0.025, 0.05); h = rnd.uniform(0.18, 0.26); d = rnd.uniform(0.15, 0.2)
        if lying:
            G.box(R, 'book', (h, d, t), S(rnd.choice(cols), 0.7), (0, 0, x + t / 2), rot=(0, 0, rnd.uniform(-0.2, 0.2)), bevel=0.004)
        else:
            G.box(R, 'book', (t, d, h), S(rnd.choice(cols), 0.7), (x + t / 2, 0, h / 2), rot=(0, rnd.uniform(-0.06, 0.06) if i == count - 1 else 0, 0), bevel=0.004)
        x += t + 0.002
    return R


def door(name='door', loc=(0, 0, 0), rot=0, coll=None, col='#f2ead8', frame='#e6dcc6', open_deg=0, window=True):
    """front/room door in a wall at y=loc; hinge on the left (x=-0.45). open_deg swings it inwards (+Y)"""
    R = _r(name, loc, rot, coll); fm = S(frame, 0.6)
    G.box(R, 'jamb_l', (0.08, 0.14, 2.1), fm, (-0.49, 0, 1.05)); G.box(R, 'jamb_r', (0.08, 0.14, 2.1), fm, (0.49, 0, 1.05))
    G.box(R, 'jamb_t', (1.06, 0.14, 0.08), fm, (0, 0, 2.14))
    hinge = G.root(name + '_hinge', (-0.45, 0, 0), 0, coll); hinge.parent = R; hinge.rotation_euler = (0, 0, math.radians(-open_deg))
    dm = S(col, 0.6)
    G.box(hinge, 'panel', (0.9, 0.05, 2.05), dm, (0.45, 0, 1.03), bevel=0.01)
    for z in (0.5, 1.45):
        G.box(hinge, 'inset', (0.62, 0.012, 0.6 if z < 1 else 0.7), S(col, 0.55), (0.45, -0.03, z), bevel=0.02)
    if window:
        G.box(hinge, 'glass', (0.32, 0.012, 0.32), MT.emission('#fde7c0', 1.2), (0.45, -0.031, 1.72), bevel=0.01)
    G.ball(hinge, 'knob', 0.03, S('#c9a45a', 0.3, metal=0.85), (0.8, -0.06, 1.0))
    return R


def window(name='window', loc=(0, 0, 0), rot=0, coll=None, w=1.0, h=1.2, sky='day', frame='#f4efe4', sill=True, power=None):
    """window set INTO a wall at loc (centre). Sky = 'day' | 'golden' | 'night' (emissive backdrop + optional area light)"""
    R = _r(name, loc, rot, coll); fm = S(frame, 0.55)
    skies = {'day': ('#cfe6f5', '#fff4dc', 2.2), 'golden': ('#f6b37a', '#ffe2b0', 2.6), 'night': ('#1d2f55', '#3d5a8a', 0.6)}
    top, bot, st = skies[sky]
    img = np.ones((64, 16, 4)); v = np.linspace(0, 1, 64)[:, None]
    img[..., :3] = np.array(MT.hexc(bot)) * (1 - v)[..., None] + np.array(MT.hexc(top)) * v[..., None]
    G.plane(R, 'sky', w * 1.6, h * 1.6, MT.image_mat(name + '_sky_' + sky, img, 16, 64, 1.0, alpha=False, emit=st), (0, 0.4, 0))
    t = 0.07
    for (sx, sz, ww, hh) in ((0, 1, w + 2 * t, t), (0, -1, w + 2 * t, t), (1, 0, t, h), (-1, 0, t, h)):
        G.box(R, 'frame', (ww, 0.12, hh), fm, (sx * (w / 2 + t / 2), 0, sz * (h / 2 + t / 2)))
    G.box(R, 'mullion_v', (0.035, 0.06, h), fm, (0, 0, 0)); G.box(R, 'mullion_h', (w, 0.06, 0.035), fm, (0, 0, 0))
    if sill:
        G.box(R, 'sill', (w + 0.26, 0.2, 0.04), fm, (0, -0.08, -h / 2 - t - 0.02), bevel=0.008)
    if power:
        col = {'day': (0.95, 0.97, 1.0), 'golden': (1.0, 0.78, 0.52), 'night': (0.55, 0.65, 1.0)}[sky]
        G.area_light(R, name + '_light', (0, 0.05, 0), power, max(w, h), col, rot=(math.radians(-90), 0, 0))
    return R


# ============================================================ SMALL PROPS
def phone(name='phone', loc=(0, 0, 0), rot=0, coll=None, screen='chat', case='#2b2b2e', glow=1.6):
    """phone standing upright, screen faces -Y. Parent it to a hand with people.bone_child."""
    R = _r(name, loc, rot, coll)
    G.box(R, 'body', (0.075, 0.011, 0.155), S(case, 0.35), (0, 0, 0), bevel=0.008, seg=4)
    img = _paint(screen, 120, 248)
    G.plane(R, 'screen', 0.066, 0.142, MT.image_mat(name + '_scr_' + screen, img, 120, 248, 0.3, alpha=False, emit=glow), (0, -0.0062, 0))
    return R


def controller(name='controller', loc=(0, 0, 0), rot=0, coll=None, col='#ececec', cable_to=None, plugged=True):
    """game controller (held flat, face up). cable_to = world point of the console; plugged False leaves the plug on the floor"""
    R = _r(name, loc, rot, coll); m = S(col, 0.45)
    G.box(R, 'body', (0.13, 0.06, 0.03), m, (0, 0, 0), bevel=0.014, seg=4)
    for sx in (-1, 1):
        G.ball(R, 'grip', 0.028, m, (sx * 0.055, 0.02, -0.004), scale=(1, 1.3, 0.8))
    dk = S('#2a2a2a', 0.5)
    G.cyl(R, 'stick', 0.009, 0.012, dk, (-0.025, -0.008, 0.012)); G.cyl(R, 'stick', 0.009, 0.012, dk, (0.025, 0.008, 0.012))
    for i, c in enumerate(('#e8475f', '#5fb0e8', '#5fd36a', '#f2c94c')):
        a = i * math.pi / 2
        G.cyl(R, 'btn', 0.006, 0.008, S(c, 0.4), (0.045 + 0.01 * math.cos(a), -0.008 + 0.01 * math.sin(a), 0.013))
    if cable_to is not None:
        start = Vector(loc) + Vector((0, -0.035, 0))
        end = Vector(cable_to)
        mid = start.lerp(end, 0.5); floor_z = 0.01
        pts = [start, start + Vector((0, -0.05, -0.12)), Vector((mid.x, mid.y, floor_z)), Vector((mid.x + 0.25, mid.y + 0.1, floor_z)),
               end + Vector((0, -0.2, floor_z - end.z)), end if plugged else end + Vector((0.1, -0.3, floor_z - end.z))]
        cab = G.tube(None, [tuple(p) for p in pts], 0.004, S('#3a9ad9' if col != '#ececec' else '#2f3640', 0.5), name + '_cable')
        if not plugged:
            G.box(None, name + '_plug', (0.02, 0.04, 0.012), S('#888888', 0.4), pts[-1])
    return R


def tv(name='tv', loc=(0, 0, 0), rot=0, coll=None, screen='cartoon', w=0.9, glow=2.2, crt=False):
    R = _r(name, loc, rot, coll); h = w * 0.58
    G.box(R, 'bezel', (w, 0.05, h), S('#1e1e20', 0.35), (0, 0, h / 2 + 0.06), bevel=0.01)
    if screen:
        img = _paint(screen, 192, 112)
        G.plane(R, 'screen', w * 0.94, h * 0.9, MT.image_mat(name + '_scr_' + screen, img, 192, 112, 0.3, alpha=False, emit=glow), (0, -0.026, h / 2 + 0.06))
    G.box(R, 'stand', (0.25, 0.15, 0.02), S('#1e1e20', 0.4), (0, 0, 0.01)); G.box(R, 'neck', (0.05, 0.03, 0.06), S('#1e1e20', 0.4), (0, 0, 0.04))
    return R


def toys(name='toys', loc=(0, 0, 0), rot=0, coll=None, which=('truck', 'bear', 'ball', 'blocks', 'duck')):
    R = _r(name, loc, rot, coll); x = 0
    for k in which:
        if k == 'truck':
            red = S('#d9453a', 0.35); dk = S('#222222', 0.6)
            G.box(R, 'cab', (0.1, 0.1, 0.09), red, (x, 0, 0.075), bevel=0.012)
            G.box(R, 'bed', (0.16, 0.11, 0.05), red, (x + 0.13, 0, 0.055), bevel=0.01)
            G.box(R, 'win', (0.06, 0.102, 0.04), S('#bfe3f2', 0.2), (x - 0.01, 0, 0.095), bevel=0.005)
            for wx in (x - 0.02, x + 0.15):
                for wy in (-0.055, 0.055):
                    G.cyl(R, 'wheel', 0.028, 0.02, dk, (wx, wy - 0.01 * (1 if wy > 0 else -1), 0.028), rot=(math.radians(90), 0, 0))
            x += 0.38
        elif k == 'bear':
            b = S('#b07a4a', 0.95, 0.4); lt = S('#e0b98a', 0.9)
            G.ball(R, 'b_body', 0.08, b, (x, 0, 0.08), scale=(1, 0.9, 1.1)); G.ball(R, 'b_head', 0.06, b, (x, 0, 0.2))
            for sx in (-1, 1):
                G.ball(R, 'b_ear', 0.022, b, (x + sx * 0.045, 0, 0.25)); G.ball(R, 'b_arm', 0.03, b, (x + sx * 0.08, -0.01, 0.1), scale=(1, 1, 1.4))
                G.ball(R, 'b_leg', 0.033, b, (x + sx * 0.045, -0.04, 0.03))
            G.ball(R, 'b_snout', 0.025, lt, (x, -0.05, 0.19)); G.ball(R, 'b_nose', 0.008, S('#2a1d16'), (x, -0.073, 0.2))
            for sx in (-1, 1):
                G.ball(R, 'b_eye', 0.007, S('#2a1d16', 0.3), (x + sx * 0.022, -0.052, 0.22))
            x += 0.3
        elif k == 'ball':
            G.ball(R, 'ball', 0.09, MT.stripes('#f2c94c', '#d9453a', None, 6, 'X', 0.5, 'beachball'), (x, 0, 0.09)); x += 0.28
        elif k == 'blocks':
            for i, (c, L) in enumerate((('#d9453a', 'A'), ('#3f6f8f', 'B'), ('#5c8f55', 'C'))):
                G.box(R, 'block', (0.06, 0.06, 0.06), S(c, 0.5), (x + (i % 2) * 0.065, 0, 0.03 + (i // 2) * 0.06), bevel=0.006)
                G.text(R, L, 0.04, S('#fbf6ea', 0.6), (x + (i % 2) * 0.065, -0.031, 0.03 + (i // 2) * 0.06))
            x += 0.25
        elif k == 'duck':
            y = S('#f2c94c', 0.3)
            G.ball(R, 'd_body', 0.05, y, (x, 0, 0.04), scale=(1.2, 1, 0.8)); G.ball(R, 'd_head', 0.032, y, (x - 0.03, 0, 0.09))
            G.ball(R, 'd_beak', 0.014, S('#e8812f', 0.4), (x - 0.06, 0, 0.088), scale=(1.4, 1, 0.6)); x += 0.2
    return R


def plate_food(name='plate', loc=(0, 0, 0), rot=0, coll=None, food='pancakes'):
    R = _r(name, loc, rot, coll)
    G.cyl(R, 'plate', 0.13, 0.015, S('#fbf8f2', 0.25), (0, 0, 0), seg=40)
    if food == 'pancakes':
        for i in range(3):
            G.cyl(R, 'pancake', 0.085 - i * 0.004, 0.016, S('#d9a35a', 0.6), (0, 0, 0.016 + i * 0.016), seg=32).modifiers.new('b', 'BEVEL').width = 0.006
        G.box(R, 'butter', (0.03, 0.03, 0.015), S('#fbe9a0', 0.4), (0, 0, 0.07), bevel=0.003)
    elif food == 'eggs':
        for sx in (-1, 1):
            G.cyl(R, 'white', 0.04, 0.006, S('#ffffff', 0.3), (sx * 0.035, 0, 0.016), seg=24); G.ball(R, 'yolk', 0.016, S('#f2b134', 0.3), (sx * 0.035, 0, 0.022), scale=(1, 1, 0.6))
    elif food == 'cookies':
        for i in range(4):
            a = i * 1.6
            G.cyl(R, 'cookie', 0.035, 0.012, S('#c98a4a', 0.7), (0.05 * math.cos(a), 0.05 * math.sin(a), 0.016 + i * 0.004), seg=24)
    return R


def mug(name='mug', loc=(0, 0, 0), rot=0, coll=None, col='#d96c4e', drink='#5a3a22'):
    R = _r(name, loc, rot, coll); m = S(col, 0.3)
    G.cyl(R, 'cup', 0.04, 0.09, m, (0, 0, 0), seg=28)
    G.cyl(R, 'drink', 0.036, 0.002, S(drink, 0.2), (0, 0, 0.082), seg=28)
    G.torus(R, 'handle', 0.025, 0.007, m, (0.045, 0, 0.045), rot=(math.radians(90), 0, 0), seg=16, rseg=6)
    return R


def cake(name='cake', loc=(0, 0, 0), rot=0, coll=None, col='#bfe1f0', candles=7, lit=True, power=6):
    """birthday cake from the 'one more picture' reel: pastel frosting, dot border, striped candles"""
    R = _r(name, loc, rot, coll)
    G.cyl(R, 'stand', 0.2, 0.02, S('#f6efe3', 0.3), (0, 0, 0), seg=48)
    G.cyl(R, 'cake', 0.16, 0.12, S(col, 0.55), (0, 0, 0.02), seg=48)
    G.cyl(R, 'top', 0.16, 0.012, S('#ffffff', 0.5), (0, 0, 0.14), seg=48)
    wm = S('#ffffff', 0.5)
    for i in range(36):
        a = i * 2 * math.pi / 36
        G.ball(R, 'dot', 0.011, wm, (0.162 * math.cos(a), 0.162 * math.sin(a), 0.03), seg=10, rings=5)
        G.ball(R, 'dot', 0.01, wm, (0.155 * math.cos(a), 0.155 * math.sin(a), 0.152), seg=10, rings=5)
    cc = ['#e8475f', '#f2c94c', '#5fb0e8', '#9fd6a5']
    for i in range(candles):
        a = i * 2 * math.pi / candles; p = Vector((0.09 * math.cos(a), 0.09 * math.sin(a), 0.152))
        G.cyl(R, 'candle', 0.007, 0.08, MT.stripes('#ffffff', cc[i % 4], None, 60, 'Z', 0.5, 'candle%d' % (i % 4)), p, seg=10)
        if lit:
            G.ball(R, 'flame', 0.009, MT.emission('#ffc35a', 12), p + Vector((0, 0, 0.098)), scale=(1, 1, 1.8), seg=10, rings=6)
    if lit:
        G.point_light(R, name + '_glow', (0, 0, 0.3), power, (1.0, 0.7, 0.4), 0.1)
    return R


def shopping_cart(name='cart', loc=(0, 0, 0), rot=0, coll=None, col='#c9ced3'):
    R = _r(name, loc, rot, coll); m = S(col, 0.3, metal=0.7); red = S('#d9453a', 0.4)
    L, W, z0, z1 = 0.85, 0.52, 0.45, 0.95
    for i in range(8):
        x = -L / 2 + i * L / 7
        for sy in (-1, 1):
            G.rod(R, (x, sy * W / 2, z0), (x * 1.05, sy * W / 2 * 1.05, z1), 0.004, m)
    for i in range(6):
        y = -W / 2 + i * W / 5
        for sx in (-1, 1):
            G.rod(R, (sx * L / 2, y, z0), (sx * L / 2 * 1.05, y * 1.05, z1), 0.004, m)
    for z in (z0, (z0 + z1) / 2, z1):
        s = 1 + 0.05 * (z - z0) / (z1 - z0)
        pts = [(-L / 2 * s, -W / 2 * s), (L / 2 * s, -W / 2 * s), (L / 2 * s, W / 2 * s), (-L / 2 * s, W / 2 * s), (-L / 2 * s, -W / 2 * s)]
        for a, b in zip(pts, pts[1:]):
            G.rod(R, (*a, z), (*b, z), 0.006, m)
    G.rod(R, (-L / 2 - 0.05, -W / 2 - 0.02, z1 + 0.08), (-L / 2 - 0.05, W / 2 + 0.02, z1 + 0.08), 0.016, red)
    for sy in (-1, 1):
        G.rod(R, (-L / 2 * 1.05, sy * W / 2, z1), (-L / 2 - 0.05, sy * W / 2, z1 + 0.08), 0.008, m)
        G.rod(R, (-L / 2, sy * W / 2, z0), (-L / 2 + 0.05, sy * 0.22, 0.08), 0.01, m)
        G.rod(R, (L / 2, sy * W / 2, z0), (L / 2 - 0.05, sy * 0.22, 0.08), 0.01, m)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.cyl(R, 'wheel', 0.04, 0.025, S('#2a2a2a', 0.6), (sx * (L / 2 - 0.06), sy * 0.22 - 0.0125, 0.04), rot=(math.radians(90), 0, 0))
    return R


def groceries(name='groceries', loc=(0, 0, 0), rot=0, coll=None, n=10, seed=4, spread=(0.6, 0.3)):
    """a loose pile / shelf row of packaged food: boxes, cans, bottles, fruit"""
    R = _r(name, loc, rot, coll); rnd = random.Random(seed)
    pal = ['#d9453a', '#f2c94c', '#3f6f8f', '#5c8f55', '#e8812f', '#8a5a9a', '#fbf6ea', '#6fb3f2']
    for i in range(n):
        k = rnd.choice(['box', 'box', 'can', 'bottle', 'fruit'])
        x = rnd.uniform(-spread[0] / 2, spread[0] / 2); y = rnd.uniform(-spread[1] / 2, spread[1] / 2)
        c = S(rnd.choice(pal), 0.5)
        if k == 'box':
            h = rnd.uniform(0.16, 0.28)
            G.box(R, 'box', (rnd.uniform(0.1, 0.16), 0.06, h), c, (x, y, h / 2), rot=(0, 0, rnd.uniform(-0.3, 0.3)), bevel=0.004)
            G.box(R, 'label', (0.07, 0.061, 0.05), S('#fbf6ea', 0.6), (x, y, h * 0.55), rot=(0, 0, 0))
        elif k == 'can':
            G.cyl(R, 'can', 0.035, 0.11, c, (x, y, 0), seg=20); G.cyl(R, 'lid', 0.034, 0.004, S('#c9ced3', 0.3, metal=0.8), (x, y, 0.11), seg=20)
        elif k == 'bottle':
            G.cyl(R, 'bottle', 0.035, 0.18, S('#f4f8fb', 0.2), (x, y, 0), seg=20); G.cyl(R, 'cap', 0.016, 0.03, c, (x, y, 0.24), seg=12)
            G.cyl(R, 'neck', 0.035, 0.06, S('#f4f8fb', 0.2), (x, y, 0.18), r2=0.016, seg=20)
        else:
            fc = rnd.choice(['#d9453a', '#f2c94c', '#e8812f', '#8ec26a'])
            G.ball(R, 'fruit', 0.04, S(fc, 0.4), (x, y, 0.04), seg=16, rings=8)
    return R


def bike(name='bike', loc=(0, 0, 0), rot=0, coll=None, paint='#2e6fb0', R_=0.33):
    """the bike from the garage test (side along X)"""
    R = _r(name, loc, rot, coll); r = R_
    TIRE, RIM, PAINT = S('#1d1c1b', 0.7), S('#a7a9ab', 0.35, metal=0.7), S(paint, 0.35)
    XR, XF = -0.36, 0.72
    for x in (XR, XF):
        G.torus(R, 'tire', r - 0.025, 0.026, TIRE, (x, 0, r), rot=(math.radians(90), 0, 0), seg=48)
        G.torus(R, 'rim', r - 0.055, 0.011, RIM, (x, 0, r), rot=(math.radians(90), 0, 0), seg=48)
        G.cyl(R, 'hub', 0.03, 0.09, RIM, (x, 0.045, r), rot=(math.radians(90), 0, 0))
        for i in range(18):
            a = 2 * math.pi * i / 18; side = 0.025 if i % 2 else -0.025
            G.rod(R, (x, side, r), (x + (r - 0.06) * math.cos(a), 0, r + (r - 0.06) * math.sin(a)), 0.0022, RIM, 'spoke', seg=6)
    BB = Vector((0.05, 0, 0.30)); SEAT = Vector((-0.1, 0, 0.78)); HT = Vector((0.56, 0, 0.84)); HB = Vector((0.61, 0, 0.66))
    RA = Vector((XR, 0, r)); FA = Vector((XF, 0, r))
    for a_, b_, rr in ((BB, SEAT, 0.02), (SEAT, HT, 0.02), (BB, HB, 0.022), (HB, HT, 0.025)):
        G.rod(R, a_, b_, rr, PAINT, 'frame')
    for s in (-0.04, 0.04):
        G.rod(R, BB + Vector((0, s, 0)), RA + Vector((0, s, 0)), 0.012, PAINT, 'stay'); G.rod(R, SEAT + Vector((0, s * 0.5, 0)), RA + Vector((0, s, 0)), 0.012, PAINT, 'stay')
        G.rod(R, HB + Vector((0, s * 0.5, 0)), FA + Vector((0, s, 0)), 0.013, PAINT, 'fork')
    G.rod(R, SEAT, SEAT + Vector((-0.03, 0, 0.12)), 0.012, RIM)
    G.box(R, 'saddle', (0.24, 0.1, 0.05), S('#3a2a22', 0.55), SEAT + Vector((-0.04, 0, 0.14)), bevel=0.02)
    G.rod(R, HT, HT + Vector((-0.03, 0, 0.12)), 0.014, RIM)
    G.rod(R, HT + Vector((-0.03, -0.26, 0.12)), HT + Vector((-0.03, 0.26, 0.12)), 0.012, RIM)
    for s in (-1, 1):
        G.rod(R, HT + Vector((-0.03, s * 0.2, 0.12)), HT + Vector((-0.03, s * 0.27, 0.12)), 0.018, S('#2a2a2a', 0.8))
    G.cyl(R, 'chainring', 0.1, 0.008, RIM, BB + Vector((0, -0.051, 0)), rot=(math.radians(90), 0, 0), seg=32)
    G.cyl(R, 'cog', 0.045, 0.008, RIM, RA + Vector((0, -0.046, 0)), rot=(math.radians(90), 0, 0))
    for dz in (0.1, -0.1):
        G.rod(R, BB + Vector((0, -0.058, dz)), RA + Vector((0, -0.058, dz * 0.45)), 0.006, S('#4a4640', 0.4), 'chain')
    for s, ang in ((-1, 0.6), (1, 0.6 + math.pi)):
        end = BB + Vector((0.17 * math.cos(ang), s * 0.08, 0.17 * math.sin(ang)))
        G.rod(R, BB + Vector((0, s * 0.07, 0)), end, 0.011, S('#2b2a29', 0.6))
        G.box(R, 'pedal', (0.1, 0.07, 0.02), S('#2b2a29', 0.6), end + Vector((0, s * 0.04, 0)))
    G.rod(R, BB + Vector((-0.1, 0.05, 0)), Vector((-0.2, 0.18, 0.0)), 0.009, S('#2b2a29', 0.6))
    G.box(R, 'bell', (0.03, 0.03, 0.03), S('#e2b23a', 0.5), HT + Vector((-0.03, -0.17, 0.15)))
    return R


def tools_pegboard(name='pegboard', loc=(0, 0, 0), rot=0, coll=None, w=1.9, h=1.05):
    """pegboard with tools; loc = centre of the board on the wall, board faces -Y"""
    R = _r(name, loc, rot, coll)
    pm = bpy.data.materials.get('pegboard_m') or _pegboard_mat()
    G.box(R, 'board', (w, 0.02, h), pm, (0, 0, 0))
    wf = MT.wood('#8a5e36', '#a8764a', 6)
    for x in (-w / 2, w / 2):
        G.box(R, 'frame', (0.04, 0.03, h + 0.05), wf, (x, -0.005, 0))
    TY = -0.03; met = S('#a7a9ab', 0.35, metal=0.7)
    G.rod(R, (-0.7, TY, -0.35), (-0.7, TY, -0.1), 0.013, MT.wood('#a0703f', '#c08a52', 12, axis='Z'))
    G.box(R, 'hammer', (0.12, 0.03, 0.035), met, (-0.7, TY, -0.09))
    for i, c in enumerate(('#b8322a', '#e2b23a', '#2f5f9e', '#4c7a4a')):
        x = -0.45 + i * 0.08
        G.rod(R, (x, TY, 0.02), (x, TY, 0.12), 0.014, S(c, 0.45)); G.rod(R, (x, TY, -0.13), (x, TY, 0.02), 0.004, met)
    for i, L in enumerate((0.22, 0.19, 0.16)):
        x = -0.05 + i * 0.1
        G.box(R, 'wrench', (0.025, 0.012, L), met, (x, TY, 0.02))
        G.torus(R, 'wrench_ring', 0.022, 0.008, met, (x, TY, 0.02 + L / 2 + 0.015), rot=(math.radians(90), 0, 0), seg=16, rseg=6)
    G.torus(R, 'cord', 0.13, 0.018, S('#d9752c', 0.6), (0.55, TY - 0.01, -0.05), rot=(math.radians(90), 0, 0), seg=40)
    G.box(R, 'saw', (0.42, 0.01, 0.12), met, (0.0, TY + 0.005, 0.35)); G.box(R, 'saw_h', (0.11, 0.025, 0.12), S('#b8322a', 0.45), (0.24, TY, 0.36))
    G.box(R, 'tape', (0.07, 0.04, 0.07), S('#e2b23a', 0.5), (0.75, TY, 0.25))
    return R


def _pegboard_mat():
    m = bpy.data.materials.new('pegboard_m'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.75
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    parts = []
    for ax in ('X', 'Z'):
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 40.0
        fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
        su = nt.nodes.new('ShaderNodeMath'); su.operation = 'SUBTRACT'; su.inputs[1].default_value = 0.5
        sq = nt.nodes.new('ShaderNodeMath'); sq.operation = 'MULTIPLY'
        nt.links.new(sp.outputs[ax], mu.inputs[0]); nt.links.new(mu.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], su.inputs[0])
        nt.links.new(su.outputs[0], sq.inputs[0]); nt.links.new(su.outputs[0], sq.inputs[1]); parts.append(sq.outputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(parts[0], ad.inputs[0]); nt.links.new(parts[1], ad.inputs[1])
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.025
    nt.links.new(ad.outputs[0], lt.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*MT.lin('#b98c5e'), 1); mx.inputs[7].default_value = (*MT.lin('#3a2a1c'), 1)
    nt.links.new(lt.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    return m


def workbench(name='workbench', loc=(0, 0, 0), rot=0, coll=None, w=1.5):
    R = _r(name, loc, rot, coll); wb = MT.wood('#a0703f', '#c79358', 5)
    G.box(R, 'top', (w, 0.6, 0.06), wb, (0, 0, 0.92), bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(R, 'leg', (0.07, 0.07, 0.9), wb, (sx * (w / 2 - 0.05), sy * 0.25, 0.45))
    G.box(R, 'shelf', (w - 0.05, 0.55, 0.03), wb, (0, 0, 0.2))
    G.box(R, 'toolbox', (0.42, 0.22, 0.2), S('#b8322a', 0.45), (-w / 2 + 0.35, 0, 1.05), bevel=0.01)
    for i in range(3):
        G.cyl(R, 'jar', 0.045, 0.12, S('#efe3c8' if i != 1 else '#e2b23a', 0.5), (0.0 + i * 0.12, 0.12, 0.95))
    G.box(R, 'box1', (0.4, 0.4, 0.3), S('#b48a5a', 0.9), (-w / 2 + 0.35, 0, 0.37))
    return R


GROUPS = {
    'lights': ['floor_lamp', 'table_lamp', 'wall_lamp', 'ceiling_lamp', 'string_lights', 'fluorescent_tube'],
    'furniture': ['couch', 'armchair', 'bed', 'crib', 'rocking_chair', 'table_set', 'chair', 'shelves', 'tv_stand', 'workbench'],
    'decor': ['picture_frame', 'wall_clock', 'plant', 'rug_braided', 'curtains', 'books', 'door', 'window'],
    'small': ['phone', 'controller', 'tv', 'toys', 'plate_food', 'mug', 'cake', 'shopping_cart', 'groceries', 'bike', 'tools_pegboard'],
}
