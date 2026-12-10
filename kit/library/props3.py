"""Dec 8: HAND-HELD items for the new moves. Same rules as props2 (no clay: crisp small bevels, matte materials).
Every fn(name, loc, rot, coll, **opts) -> root Empty. The root sits where the item is GRABBED unless noted, so
motions.hold_item(...) snaps it straight into the hand_prop socket.
book, laptop, bowl, spoon, toothbrush, box, ball, sandwich, ice_cream, apple, gift, backpack, umbrella, wooden_spoon"""
import math
import bpy
from mathutils import Vector
import geo as G
import mats as MT

S = MT.solid


def _r(name, loc, rot, coll):
    return G.root(name, loc, rot, coll)


def book(name='book', loc=(0, 0, 0), rot=0, coll=None, col='#3f6f8f', open_=True, w=0.15, h=0.21, spread=150):
    """open_=True: open book, spine on Z at the root, pages face -Y (the reader), the halves `spread` deg apart
    (they come a little toward the reader). open_=False: a closed book standing up (spine on -X)."""
    R = _r(name, loc, rot, coll); cov = MT.matte(col, 0.7, 0.04); pg = MT.matte('#f4ecda', 0.85, 0.02); ln = S('#8a8173', 0.9)
    if not open_:
        G.box(R, 'cover', (0.028, w, h), cov, (0, 0, h / 2), bevel=0.003)
        G.box(R, 'pages', (0.024, w - 0.006, h - 0.01), pg, (0.0015, 0.004, h / 2), bevel=0.001)
        return R
    hh = math.radians(spread) / 2
    for sx in (-1, 1):
        d = Vector((sx * math.sin(hh), -math.cos(hh), 0))            # along this half, away from the spine
        n = Vector((sx * d.y, -sx * d.x, 0))                          # page side (toward the reader)
        c = d * (w / 2); rz = math.atan2(d.y, d.x)
        G.box(R, 'cover', (w, 0.004, h), cov, tuple(c - n * 0.002), rot=(0, 0, rz), bevel=0.0015)
        G.box(R, 'pages', (w - 0.01, 0.012, h - 0.014), pg, tuple(c * 0.96 + n * 0.006), rot=(0, 0, rz), bevel=0.002)
        for i in range(6):
            G.box(R, 'line', (w * 0.6, 0.0008, 0.0035), ln, tuple(c * 0.96 + n * 0.0124 + Vector((0, 0, h * 0.3 - i * 0.028))), rot=(0, 0, rz))
    return R


def laptop(name='laptop', loc=(0, 0, 0), rot=0, coll=None, col='#b9bcc0', open_deg=105, screen='#9cc7e6'):
    """laptop on its base (root = middle of the base bottom), keyboard faces +Z, hinge at +Y, screen faces -Y."""
    R = _r(name, loc, rot, coll); m = MT.matte(col, 0.4, 0.02); dk = S('#2a2c30', 0.6)
    W, D, T = 0.32, 0.22, 0.016
    G.box(R, 'base', (W, D, T), m, (0, 0, T / 2), bevel=0.004)
    G.box(R, 'keys', (W * 0.86, D * 0.5, 0.002), dk, (0, D * 0.12, T + 0.0005))
    G.box(R, 'pad', (W * 0.3, D * 0.22, 0.001), S('#a3a6aa', 0.5), (0, -D * 0.3, T + 0.0003))
    a = math.radians(open_deg)
    hinge = Vector((0, D / 2, T))
    u = Vector((0, -math.cos(a), math.sin(a)))                 # lid direction from the hinge (open_deg from closed)
    n = Vector((0, -math.sin(a), -math.cos(a)))                # screen side (toward the user)
    c = hinge + u * (D / 2); rx = math.pi - a
    G.box(R, 'lid', (W, D, 0.008), m, tuple(c), rot=(rx, 0, 0), bevel=0.003)
    G.box(R, 'screen', (W * 0.9, D * 0.82, 0.001), MT.emission(screen, 1.2, name=name + '_scr'), tuple(c + n * 0.0045), rot=(rx, 0, 0))
    return R


def bowl(name='bowl', loc=(0, 0, 0), rot=0, coll=None, col='#f2efe6', food='cereal', r=0.075):
    """bowl standing on its foot (root = bottom middle)"""
    R = _r(name, loc, rot, coll); m = MT.matte(col, 0.35, 0.02)
    G.cyl(R, 'foot', r * 0.5, 0.008, m, (0, 0, 0), seg=28)
    G.cyl(R, 'body', r * 0.62, r * 0.62, m, (0, 0, 0.006), r2=r, seg=36, cap=False)          # open top: the food shows
    G.cyl(R, 'inside', r * 0.6, 0.002, m, (0, 0, 0.008), seg=28)
    G.torus(R, 'rim', r * 0.98, 0.004, m, (0, 0, 0.006 + r * 0.62), seg=36, rseg=6)
    if food == 'cereal':
        G.cyl(R, 'milk', r * 0.9, 0.002, S('#fbf8f0', 0.3), (0, 0, r * 0.5), seg=32)
        for i in range(14):
            a = i * 2.4; rr = r * 0.7 * math.sqrt((i + 0.5) / 14)
            G.torus(R, 'o', 0.007, 0.0028, S('#e3a14a', 0.6), (rr * math.cos(a), rr * math.sin(a), r * 0.5 + 0.003), seg=10, rseg=4)
    elif food == 'soup':
        G.cyl(R, 'soup', r * 0.9, 0.002, S('#d9823a', 0.35), (0, 0, r * 0.5), seg=32)
    return R


def spoon(name='spoon', loc=(0, 0, 0), rot=0, coll=None, col='#c9ccd0', big=False):
    """spoon along +Z (handle bottom at root, bowl at the top, bowl opens toward -Y)"""
    k = 1.6 if big else 1.0
    R = _r(name, loc, rot, coll); m = MT.matte(col, 0.6, 0.02) if not big else MT.wood('#b98a55', '#d1a46c', name=name + '_wd')
    G.box(R, 'handle', (0.012 * k, 0.004 * k, 0.11 * k), m, (0, 0, 0.055 * k), bevel=0.0018)
    G.ball(R, 'bowl', 0.02 * k, m, (0, -0.002, 0.128 * k), scale=(0.85, 0.35, 1.25), seg=16, rings=8)
    return R


def wooden_spoon(name='wooden_spoon', loc=(0, 0, 0), rot=0, coll=None):
    return spoon(name, loc, rot, coll, big=True)


def toothbrush(name='toothbrush', loc=(0, 0, 0), rot=0, coll=None, col='#5fb0e8'):
    """toothbrush along +Z, bristles face -Y at the top"""
    R = _r(name, loc, rot, coll); m = MT.matte(col, 0.35, 0.02)
    G.box(R, 'handle', (0.013, 0.009, 0.15), m, (0, 0, 0.075), bevel=0.003)
    G.box(R, 'head', (0.012, 0.006, 0.028), m, (0, 0, 0.163), bevel=0.002)
    G.box(R, 'bristles', (0.011, 0.012, 0.024), S('#fbfbfb', 0.8), (0, -0.009, 0.163), bevel=0.002)
    G.box(R, 'stripe', (0.0135, 0.0095, 0.012), S('#ffffff', 0.4), (0, 0, 0.05), bevel=0.002)
    return R


def box(name='box', loc=(0, 0, 0), rot=0, coll=None, size=(0.42, 0.3, 0.3), col='#c79a62'):
    """cardboard moving box (root = bottom middle)"""
    R = _r(name, loc, rot, coll); x, y, z = size
    G.box(R, 'box', (x, y, z), MT.matte(col, 0.9, 0.05), (0, 0, z / 2), bevel=0.004)
    G.box(R, 'tape', (0.06, y + 0.002, 0.0015), S('#e3c58f', 0.5), (0, 0, z + 0.0005))
    G.box(R, 'tape_f', (0.06, 0.0015, z * 0.25), S('#e3c58f', 0.5), (0, -y / 2 - 0.0005, z * 0.875))
    G.box(R, 'flap', (x, 0.0015, 0.004), S('#9a7444', 0.9), (0, 0, z + 0.0008))
    G.text(R, 'THIS SIDE UP', 0.022, S('#5a4028', 0.9), (0, -y / 2 - 0.002, z * 0.55))
    return R


def ball(name='ball', loc=(0, 0, 0), rot=0, coll=None, r=0.09, c1='#e9573f', c2='#f6e7c8'):
    """beach-style ball (root = centre)"""
    R = _r(name, loc, rot, coll)
    G.ball(R, 'ball', r, S(c1, 0.45), (0, 0, 0), seg=24, rings=14)
    G.torus(R, 'band', r * 1.0, r * 0.12, S(c2, 0.45), (0, 0, 0), rot=(math.pi / 2, 0, 0), seg=32, rseg=6)
    return R


def sandwich(name='sandwich', loc=(0, 0, 0), rot=0, coll=None):
    """triangle sandwich standing on its long edge (root = bottom middle)"""
    R = _r(name, loc, rot, coll)
    for i, (c, t) in enumerate((('#e8c48a', 0.012), ('#7fb04a', 0.004), ('#e26b5a', 0.005), ('#f2d27a', 0.004), ('#e8c48a', 0.012))):
        y = -0.018 + sum((0.012, 0.004, 0.005, 0.004)[:i])
        me = bpy.data.meshes.new(name + '_tri')
        w, h = 0.11, 0.1
        vs = [(-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, h), (-w / 2, t, 0), (w / 2, t, 0), (0, t, h)]
        me.from_pydata(vs, [], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
        ob = bpy.data.objects.new(name + '_layer', me); G.coll_link(ob, R.users_collection[0] if R.users_collection else None)
        ob.parent = R; ob.location = (0, y, 0); ob.data.materials.append(MT.matte(c, 0.8, 0.04))
        bv = ob.modifiers.new('b', 'BEVEL'); bv.width = 0.002 if t > 0.006 else 0.0008; bv.segments = 2
    return R


def ice_cream(name='ice_cream', loc=(0, 0, 0), rot=0, coll=None, scoop='#f2b8c6'):
    """cone along +Z (tip at the root), scoop on top"""
    R = _r(name, loc, rot, coll)
    G.cyl(R, 'cone', 0.004, 0.12, MT.matte('#d9a35a', 0.8, 0.06), (0, 0, 0), r2=0.032, seg=20)
    G.torus(R, 'lip', 0.032, 0.004, MT.matte('#c98f48', 0.8), (0, 0, 0.12), seg=20, rseg=5)
    G.ball(R, 'scoop', 0.038, MT.matte(scoop, 0.6, 0.03), (0, 0, 0.142), seg=20, rings=12)
    G.ball(R, 'cherry', 0.009, S('#c9342f', 0.3), (0, 0, 0.184), seg=10, rings=6)
    return R


def apple(name='apple', loc=(0, 0, 0), rot=0, coll=None, col='#c9342f'):
    R = _r(name, loc, rot, coll)
    G.ball(R, 'apple', 0.037, MT.matte(col, 0.45, 0.04), (0, 0, 0.034), scale=(1, 1, 0.92), seg=20, rings=12)
    G.cyl(R, 'stem', 0.0025, 0.016, S('#5a3a22', 0.8), (0, 0, 0.064), seg=6)
    G.ball(R, 'leaf', 0.01, S('#5c8f55', 0.6), (0.008, 0, 0.074), scale=(1.4, 0.3, 0.6), seg=8, rings=5)
    return R


def gift(name='gift', loc=(0, 0, 0), rot=0, coll=None, size=(0.22, 0.18, 0.16), col='#3f8fc8', ribbon='#f2c94c'):
    R = _r(name, loc, rot, coll); x, y, z = size; rb = S(ribbon, 0.4)
    G.box(R, 'box', (x, y, z), MT.matte(col, 0.55, 0.03), (0, 0, z / 2), bevel=0.004)
    G.box(R, 'rib_x', (x + 0.002, 0.024, z + 0.002), rb, (0, 0, z / 2))
    G.box(R, 'rib_y', (0.024, y + 0.002, z + 0.002), rb, (0, 0, z / 2))
    for sx in (-1, 1):
        G.torus(R, 'bow', 0.026, 0.008, rb, (sx * 0.024, 0, z + 0.014), rot=(math.pi / 2, sx * 0.5, 0), seg=14, rseg=5, scale=(1, 0.6, 1))
    return R


def backpack(name='backpack', loc=(0, 0, 0), rot=0, coll=None, col='#d9453a'):
    """kid backpack standing up, straps on +Y (the wearer side). Root = bottom middle. Top handle at the top."""
    R = _r(name, loc, rot, coll); m = MT.weave(col) if hasattr(MT, 'weave') else MT.matte(col)
    G.box(R, 'body', (0.26, 0.12, 0.32), m, (0, 0, 0.16), bevel=0.03, seg=3)
    G.box(R, 'pocket', (0.18, 0.04, 0.13), MT.matte(col, 0.8, 0.06), (0, -0.07, 0.1), bevel=0.015, seg=3)
    G.box(R, 'zip', (0.2, 0.004, 0.006), S('#2a2420', 0.5), (0, -0.091, 0.165))
    dk = S('#2a2420', 0.7)
    for sx in (-1, 1):
        G.box(R, 'strap', (0.035, 0.012, 0.28), dk, (sx * 0.07, 0.066, 0.16), bevel=0.004)
    G.torus(R, 'handle', 0.03, 0.006, dk, (0, 0, 0.33), rot=(math.pi / 2, 0, 0), seg=14, rseg=5, arc=math.pi)
    return R


def umbrella(name='umbrella', loc=(0, 0, 0), rot=0, coll=None, col='#f2c94c', r=0.48):
    """open umbrella along +Z (handle bottom at the root)"""
    R = _r(name, loc, rot, coll); dk = S('#2a2420', 0.5)
    G.cyl(R, 'shaft', 0.006, 0.8, MT.matte('#8f9296', 0.6, 0.02), (0, 0, 0), seg=8)
    G.torus(R, 'hook', 0.03, 0.008, dk, (0.03, 0, 0.0), rot=(math.pi / 2, 0, 0), seg=14, rseg=5, arc=math.pi)
    G.cyl(R, 'grip', 0.012, 0.1, dk, (0, 0, 0.0), seg=10)
    can = G.ball(R, 'canopy', r, MT.matte(col, 0.6, 0.03), (0, 0, 0.62), scale=(1, 1, 0.42), seg=8, rings=8)
    can.data = can.data.copy(); me = can.data                  # own mesh (balls share a cached one)
    for v in me.vertices:                                     # cut the lower half off: a dome
        if v.co.z < 0:
            v.co.z = 0
    G.cyl(R, 'tip', 0.006, 0.05, dk, (0, 0, 0.62 + r * 0.42), seg=8)
    return R


def baby_bottle(name='bottle', loc=(0, 0, 0), rot=0, coll=None, milk='#f4efe2', cap='#7fb3d5', h=0.15, r=0.03):
    """Dec 9: baby bottle standing up, root at the base; teat (nipple) on top (+Z). Matte plastic, milk inside."""
    R = _r(name, loc, rot, coll)
    G.cyl(R, 'body', r, h * 0.7, MT.matte('#eef2f4', 0.45, 0.02), (0, 0, 0), seg=24)
    G.cyl(R, 'milk', r * 0.92, h * 0.5, S(milk, 0.8), (0, 0, 0.004), seg=24)
    G.cyl(R, 'collar', r * 1.08, h * 0.12, S(cap, 0.5), (0, 0, h * 0.7), seg=24)
    G.cyl(R, 'teat', r * 0.5, h * 0.14, S('#e9c99a', 0.6), (0, 0, h * 0.82), r2=r * 0.25, seg=16)
    for k in range(4):
        G.box(R, 'tick', (r * 0.5, 0.002, 0.003), S('#8a9aa6', 0.8), (r * 0.2, -r, h * 0.15 + k * h * 0.12))
    return R


def hairbrush(name='brush', loc=(0, 0, 0), rot=0, coll=None, col='#c4532f'):
    """Dec 9: paddle hairbrush lying along +Z (handle at the root, head at the top), bristles on the -Y face"""
    R = _r(name, loc, rot, coll); m = S(col, 0.55)
    G.box(R, 'handle', (0.026, 0.016, 0.12), m, (0, 0, 0.06), bevel=0.006)
    G.box(R, 'head', (0.07, 0.018, 0.095), m, (0, 0, 0.165), bevel=0.012)
    G.box(R, 'pad', (0.058, 0.006, 0.08), S('#2b2522', 0.8), (0, -0.011, 0.165), bevel=0.004)
    for i in range(5):
        for j in range(6):
            G.cyl(R, 'bristle', 0.0022, 0.012, S('#f2ead8', 0.6), (-0.022 + i * 0.011, -0.014, 0.135 + j * 0.012),
                  rot=(math.radians(90), 0, 0), seg=6)
    return R
