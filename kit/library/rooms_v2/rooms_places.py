"""PLACES (36-50): car seats, supermarket, checkout, diner, fast food, doctor, hospital, school rooms, kindergarten,
ice cream shop, fair, station. Rooms only, own layouts, reel style + light."""
import math, random
import bpy
from mathutils import Vector
import rk
from rk import m, wood
import geo as G, mats as MT, tex2 as TX, props as P, props2 as P2, props3 as P3


def _L(r, cam, **kw):
    d = dict(c=(0, r.WY - r.D / 2, 1.2), size=(r.W, r.D, r.H), cam=cam, window=r.window_info, lamps=r.lamps)
    d.update(kw)
    return d


def _Lout(cam, c=(0, 1.5, 1.0), size=(8, 8, 4), **kw):
    d = dict(c=c, size=size, cam=cam, window=None, lamps=[])
    d.update(kw)
    return d


# ------------------------------------------------------------------ shared car cabin (kid's view, looking forward)
def _car(night):
    """cabin seen from the back seat: front seat backs + headrests, dashboard with gauges, steering wheel, windshield
    frame, rear-view mirror with an air freshener, side windows; the road outside is real geometry."""
    W = 1.5
    seat = MT.weave('#5a4a42', 140.0); trimm = m('#3a3532', 0.7); liner = MT.weave('#d9cdb8', 160.0, bump=0.1); paint = m('#2f5f6a', 0.5)
    G.box(None, 'car_floor', (W, 3.0, 0.04), MT.weave('#3a3532', 120.0), (0, 0, 0.0))
    # roof liner with an open sunroof (sky + passing branches overhead), visors, dome light, grab handles
    for (sx_, sy_, cx_, cy_) in (((W + 0.1), 0.42, 0, -0.84), ((W + 0.1), 1.3, 0, 0.95), (0.33, 0.93, -0.635, -0.165), (0.33, 0.93, 0.635, -0.165)):
        G.box(None, 'roof', (sx_, sy_, 0.05), liner, (cx_, cy_, 1.28), bevel=0.02)
    for (a, b, c, d) in ((0.96, 0.05, 0, -0.62), (0.96, 0.05, 0, 0.29), (0.05, 0.93, -0.47, -0.165), (0.05, 0.93, 0.47, -0.165)):
        G.box(None, 'sunroof_trim', (a, b, 0.07), m('#2f2a28', 0.7), (c, d, 1.27), bevel=0.01)
    G.box(None, 'sunroof_glass_slid', (0.92, 0.9, 0.012), MT.matte('#2c3a48', 0.6), (0, 0.72, 1.31))
    for sx in (-1, 1):
        G.box(None, 'visor', (0.55, 0.2, 0.025), MT.weave('#cfc2aa', 160.0, bump=0.1), (sx * 0.38, -0.98, 1.22), rot=(math.radians(-20), 0, 0), bevel=0.01)
        G.box(None, 'visor_mirror', (0.18, 0.08, 0.004), m('#3a3532', 0.6), (sx * 0.38, -0.97, 1.205), rot=(math.radians(-20), 0, 0))
        G.tube(None, [(sx * (W / 2 - 0.03), 0.55, 1.12), (sx * (W / 2 - 0.08), 0.62, 1.2), (sx * (W / 2 - 0.08), 0.88, 1.2), (sx * (W / 2 - 0.03), 0.95, 1.12)], 0.014, m('#bfb39c', 0.7), 'grab_handle')
    G.box(None, 'dome_light', (0.26, 0.12, 0.04), m('#cfc2aa', 0.7), (0, 0.42, 1.25), bevel=0.01)
    G.box(None, 'dome_lens', (0.18, 0.08, 0.01), MT.emission('#ffe2b0', 3.0 if night else 0.2), (0, 0.42, 1.228))
    if not night:
        for k in range(5):
            rk.clump(None, 'overhead_leaves', 1.6, rk.leaf_mat('#5f8a44'), ((k - 2) * 2.6, 1.0 - k * 3.0, 6.0 + (k % 2)), seed=k + 70, lumpy=0.2, sub=3)
    else:
        rs = random.Random(11)
        for k in range(85):
            G.ball(None, 'star', rs.uniform(0.02, 0.042), MT.emission('#fff2d6', rs.uniform(12, 25)), (rs.uniform(-4.5, 4.5), rs.uniform(-13.0, -2.5), rs.uniform(4.5, 7.0)), seg=6, rings=4)
        G.area_light(None, 'rear_glow', (0, 1.25, 1.05), 18, 0.8, (1.0, 0.7, 0.45), rot=(math.radians(-90), 0, 0))
    # seat-back details: stitched panels, a book poking out of the pocket, tablet on the passenger headrest
    for sx in (-1, 1):
        G.box(None, 'seat_seam', (0.5, 0.005, 0.012), m('#4a3c35', 0.8), (sx * 0.38, -0.454, 0.82), rot=(math.radians(-10), 0, 0))
    G.box(None, 'colouring_book', (0.22, 0.012, 0.2), m('#e9c46a', 0.7), (0.4, -0.43, 0.6), rot=(math.radians(-10), 0, math.radians(4)), bevel=0.004)
    G.box(None, 'colouring_band', (0.222, 0.013, 0.05), m('#c4322a', 0.7), (0.4, -0.43, 0.66), rot=(math.radians(-10), 0, math.radians(4)))
    for k, c in enumerate(('#2f6b9a', '#3f7a46', '#c4322a')):
        G.rod(None, (-0.3 + k * 0.03, -0.43, 0.6), (-0.29 + k * 0.03, -0.43, 0.72), 0.006, m(c, 0.6), 'crayon', seg=6)
    G.box(None, 'tablet', (0.26, 0.02, 0.18), m('#1f1c1a', 0.6), (-0.38, -0.53, 1.06), bevel=0.012)
    G.plane(None, 'tablet_screen', 0.23, 0.15, MT.image_mat('tab_screen', rk.poster_image('dino', 5), 192, 264, 0.9, alpha=False, emit=1.2 if night else 0.35), (-0.38, -0.519, 1.06), rot=(0, 0, math.radians(180)))
    for sx in (-1, 1):
        G.box(None, 'door_panel', (0.06, 2.8, 0.58), trimm, (sx * (W / 2 + 0.03), 0.1, 0.46), bevel=0.02)
        G.box(None, 'door_pocket', (0.05, 0.5, 0.12), m('#2b2826', 0.7), (sx * (W / 2 - 0.0), -0.6, 0.38), bevel=0.01)
        G.box(None, 'sill', (0.08, 2.8, 0.04), paint, (sx * (W / 2 + 0.03), 0.1, 0.76), bevel=0.01)
        G.box(None, 'a_pillar', (0.07, 0.08, 0.6), paint, (sx * (W / 2 - 0.02), -1.3, 1.0), rot=(math.radians(-30), 0, 0), bevel=0.01)
        G.box(None, 'b_pillar', (0.08, 0.12, 0.5), paint, (sx * (W / 2 + 0.03), -0.1, 1.02), bevel=0.01)
        # front seat back + headrest
        G.box(None, 'front_back', (0.56, 0.18, 0.72), seat, (sx * 0.38, -0.55, 0.62), rot=(math.radians(-10), 0, 0), bevel=0.07, seg=3)
        G.box(None, 'front_headrest', (0.3, 0.13, 0.2), seat, (sx * 0.38, -0.62, 1.1), bevel=0.05, seg=3)
        G.rod(None, (sx * 0.38 - 0.08, -0.6, 0.98), (sx * 0.38 - 0.08, -0.6, 1.02), 0.008, MT.metal('#9a9ea2'), 'hr_post', seg=6)
        G.box(None, 'seat_pocket', (0.42, 0.02, 0.28), trimm, (sx * 0.38, -0.45, 0.48), bevel=0.01)
    G.box(None, 'console', (0.22, 0.6, 0.35), trimm, (0, -0.8, 0.3), bevel=0.02)
    # dashboard + wheel (driver on the left)
    G.box(None, 'dash', (W + 0.05, 0.55, 0.3), m('#2f2a28', 0.7), (0, -1.35, 0.85), bevel=0.06, seg=2)
    G.box(None, 'dash_top', (W, 0.4, 0.06), m('#3a3532', 0.75), (0, -1.45, 1.02), rot=(math.radians(-8), 0, 0), bevel=0.02)
    for k, x in enumerate((0.48, 0.3)):
        G.cyl(None, 'gauge', 0.06, 0.01, MT.emission('#7fd0ff' if night else '#efe6d2', 2.5 if night else 0.3), (x, -1.08, 0.92), rot=(math.radians(75), 0, 0), seg=18)
    G.box(None, 'radio_screen', (0.18, 0.01, 0.08), MT.emission('#ffb86a' if night else '#9fc4cf', 2.0 if night else 0.4), (0.0, -1.07, 0.86), rot=(math.radians(75), 0, 0))
    G.torus(None, 'wheel', 0.17, 0.02, m('#1f1c1a', 0.6), (0.38, -1.02, 0.92), rot=(math.radians(70), 0, 0), seg=24, rseg=6)
    G.box(None, 'wheel_hub', (0.12, 0.05, 0.08), m('#1f1c1a', 0.6), (0.38, -1.01, 0.91), rot=(math.radians(70), 0, 0), bevel=0.02)
    G.box(None, 'windshield_frame', (W, 0.05, 0.06), paint, (0, -1.1, 1.26))
    G.box(None, 'mirror', (0.22, 0.03, 0.07), m('#1f1c1a', 0.5), (0, -1.12, 1.2), bevel=0.015)
    G.rod(None, (0.04, -1.13, 1.16), (0.04, -1.14, 1.02), 0.002, m('#efe6d2'), 'freshener_string', seg=4)
    me = bpy.data.meshes.new('pine_tree'); me.from_pydata([(-0.035, 0, 0), (0.035, 0, 0), (0, 0, 0.09)], [], [(0, 1, 2)])
    ob = bpy.data.objects.new('freshener', me); bpy.context.scene.collection.objects.link(ob); ob.location = (0.04, -1.14, 0.93); me.materials.append(m('#3f8a4a', 0.7))
    # back bench (camera sits on it) + kid clutter
    G.box(None, 'bench', (W - 0.08, 0.55, 0.16), seat, (0, 0.55, 0.38), bevel=0.05, seg=3)
    G.box(None, 'booster', (0.42, 0.42, 0.12), m('#c4322a', 0.6), (0.62, 0.45, 0.52), bevel=0.04, seg=2)
    G.box(None, 'juice_box', (0.06, 0.04, 0.1), m('#e9c46a', 0.6), (-0.1, 0.45, 0.51), bevel=0.005)
    G.ball(None, 'plush', 0.07, m('#b98a5a', 0.9), (-0.35, 0.5, 0.53), seg=10, rings=8)
    P3.book('car_book', (0.05, 0.6, 0.465), 15, None, col='#2f6b9a', open_=False)
    # outside: road, lines, trees / streetlights, sky
    road = MT.noisy('#4a4744', '#3d3a38', 5.0, 0.9, name='asphalt2')
    G.box(None, 'road', (10, 80, 0.02), road, (0.8, -40, -0.35))
    for k in range(14):
        G.box(None, 'lane_dash', (0.12, 1.6, 0.01), MT.emission('#efe6c8', 0.6 if night else 0.0) if night else m('#efe6c8', 0.8), (2.2, -4 - k * 5, -0.335))
    G.box(None, 'verge_l', (30, 80, 0.02), rk.lawn(False) if not night else m('#0d1410'), (-16, -40, -0.36))
    G.box(None, 'verge_r', (30, 80, 0.02), rk.lawn(False) if not night else m('#0d1410'), (19, -40, -0.36))
    rnd = random.Random(3)
    for k in range(10):
        y = -6 - k * 6
        if night:
            for sx in (-3.5, 5.2):
                G.rod(None, (sx, y, -0.35), (sx, y, 4.0), 0.06, m('#2f3a35'), 'pole', seg=8)
                G.ball(None, 'street_lamp', 0.18, MT.emission('#ffc47a', 14.0), (sx + (0.6 if sx < 0 else -0.6), y, 4.0), seg=10, rings=6)
        else:
            for sx in (-4.5, 6.0):
                rk.tree('road_tree%d_%d' % (k, sx), (sx + rnd.uniform(-1, 1), y, -0.35), 0, None, h=rnd.uniform(4, 6), leaf='#5a8a40')
    if night:
        G.box(None, 'tail_l', (0.25, 0.05, 0.1), MT.emission('#ff3a2a', 10.0), (0.0, -18, 0.55))
        G.box(None, 'tail_r', (0.25, 0.05, 0.1), MT.emission('#ff3a2a', 10.0), (1.4, -18, 0.55))
        G.box(None, 'car_ahead', (1.8, 3.8, 1.2), m('#1a1a20', 0.6), (0.7, -20, 0.3), bevel=0.15, seg=2)
        G.point_light(None, 'dash_glow', (0, -0.95, 1.05), 40, (0.5, 0.75, 1.0), 0.3)
        G.area_light(None, 'cabin_spill', (0, 0.4, 0.75), 12, 1.0, (1.0, 0.65, 0.4), rot=(math.radians(180), 0, 0))
        for k in range(4):
            G.point_light(None, 'road_lamp', (3.0 - (k % 2) * 6.5, -8 - k * 6, 3.6), 1500, (1.0, 0.7, 0.4), 0.2)
    else:
        G.box(None, 'car_ahead', (1.8, 3.8, 1.3), m('#c4532f', 0.5), (0.9, -16, 0.35), bevel=0.2, seg=2)


# ============================================================ 36. car back seat (kid's view)
def build_car_back(variant='sun'):
    night = variant == 'outnight'
    _car(night)
    cam = ((0.05, 0.78, 1.0), (0.0, -3.0, 0.78), 22)
    return dict(L=_Lout(cam[0], c=(0, -0.5, 0.8), size=(2, 3, 1.3), sun_az=160, sun_el=35, fill_k=2.5), cam=cam, focus=(0.0, -0.6, 0.9), fstop=5.0)


# ============================================================ 37. car front seats, driving at night
def build_car_front(variant='outnight'):
    night = variant == 'outnight'
    _car(night)
    cam = ((0.05, 0.5, 1.0), (-0.05, -3.0, 0.88), 22)
    return dict(L=_Lout(cam[0], c=(0, -0.5, 0.8), size=(2, 3, 1.3), sun_az=160, sun_el=35, fill_k=0.25), cam=cam, focus=(-0.2, -1.0, 0.9), fstop=5.0)


# ============================================================ shop helpers (Dec 9)
def _fruit_crate(name, loc, rot, col, n=(5, 4), r=0.055, scale=(1, 1, 1)):
    """wooden crate heaped with round fruit (two layers in the middle)"""
    R = G.root(name, loc, rot)
    G.box(R, 'crate', (n[0] * r * 2 + 0.06, n[1] * r * 2 + 0.06, 0.16), wood('#b98552', 5), (0, 0, 0.08), bevel=0.006)
    fm = m(col, 0.6)
    for i in range(n[0]):
        for j in range(n[1]):
            G.ball(R, 'fruit', r, fm, (-(n[0] - 1) * r + i * 2 * r, -(n[1] - 1) * r + j * 2 * r, 0.16 + r * 0.8), scale=scale, seg=10, rings=6)
            if 0 < i < n[0] - 1 and 0 < j < n[1] - 1:
                G.ball(R, 'fruit', r, fm, (-(n[0] - 2) * r + (i - 1) * 2 * r + r * 0.0, -(n[1] - 2) * r + (j - 1) * 2 * r, 0.16 + r * 2.2), scale=scale, seg=10, rings=6)
    return R


def _gumball(name, loc):
    R = G.root(name, loc); red = m('#c4322a', 0.5)
    G.cyl(R, 'gb_foot', 0.18, 0.06, red, (0, 0, 0), seg=18)
    G.cyl(R, 'gb_post', 0.06, 0.6, red, (0, 0, 0.05), seg=14)
    G.box(R, 'gb_box', (0.24, 0.24, 0.22), red, (0, 0, 0.75), bevel=0.03)
    G.box(R, 'gb_coin', (0.08, 0.02, 0.08), MT.metal('#c7cacd', 0.35), (0, -0.125, 0.75), bevel=0.01)
    G.torus(R, 'gb_ring', 0.19, 0.012, MT.metal('#c7cacd', 0.35), (0, 0, 1.05), seg=24, rseg=4)
    rg = random.Random(3)
    for k in range(70):
        a, e, rr = rg.uniform(0, 6.28), rg.uniform(-1.2, 1.2), rg.uniform(0.1, 0.17)
        G.ball(R, 'gumball', 0.035, m(('#e9573f', '#e9c46a', '#2f6b9a', '#3f7a46', '#f2b6c4', '#fbf8f1')[k % 6], 0.6),
               (math.cos(a) * math.cos(e) * rr, math.sin(a) * math.cos(e) * rr, 1.05 + math.sin(e) * rr), seg=8, rings=6)
    G.cyl(R, 'gb_cap', 0.08, 0.06, red, (0, 0, 1.24), seg=14)
    return R


def _hang_sign(name, loc, w, h, col, txt, tcol='#f6e7c8', size=0.16, drop=0.6, rot=0):
    R = G.root(name, loc, rot)
    for sx in (-w * 0.4, w * 0.4):
        G.rod(R, (sx, 0, h / 2), (sx, 0, h / 2 + drop), 0.005, MT.metal('#9a9ea2'), 'sign_wire', seg=4)
    G.box(R, 'sign', (w, 0.05, h), m(col, 0.6), (0, 0, 0), bevel=0.012)
    G.text(R, txt, size, m(tcol, 0.6), (0, -0.03, -size * 0.35))
    return R


def _aframe(name, loc, rot, lines):
    af = G.root(name, loc, rot)
    for s in (-1, 1):
        G.box(af, 'af_board', (0.5, 0.03, 0.8), wood('#8a5530', 2), (0, s * 0.12, 0.4), rot=(math.radians(s * 12), 0, 0), bevel=0.01)
    G.box(af, 'af_slate', (0.42, 0.01, 0.66), m('#2f3a36', 0.8), (0, -0.14, 0.42), rot=(math.radians(-12), 0, 0))
    for k, (txt, z, c) in enumerate(lines):
        G.text(af, txt, 0.07 if k else 0.06, m(c, 0.8), (0, -0.152 + (z - 0.42) * 0.212, z), rot=(math.radians(90 - 12), 0, 0), extrude=0.0)
    return af


# ============================================================ 38. supermarket (big store)
def build_supermarket(variant='store'):
    """a big neighbourhood supermarket, our own layout: wide main aisle running back to a full wall of glowing
    freezers under the store name, side aisles with hanging number signs, end caps with SALE toppers, produce
    tables with fruit crates up front, a pyramid of cans, a cart, red brand band on the walls, rows of ceiling panels."""
    r = rk.Room('market', W=12.0, D=19.0, H=4.6, WY=9.0, wall=m('#e6dfcc', 0.85), floor=rk.checker('#ece4d2', '#8fb3a2', 0.6), ceiling='#ebe6dc')
    r.build()
    red = m('#c4322a', 0.6)
    for w_ in ('left', 'right', 'back'):
        a, b = r.span(w_)
        G.box(r.F[w_], 'brand_band', (b - a, 0.02, 0.32), red, ((a + b) / 2, -0.011, 3.1))
    # freezer wall + store name
    fz = r.F['back']
    for k in range(12):
        u = -5.06 + k * 0.92
        G.box(fz, 'freezer_frame', (0.88, 0.1, 2.1), m('#c7cacd', 0.4), (u, -0.05, 1.05), bevel=0.01)
        G.box(fz, 'freezer_glow', (0.78, 0.02, 1.9), MT.emission('#d9ecf6', 1.6), (u, -0.02, 1.05))
        G.rod(fz, (u + 0.32, -0.12, 0.7), (u + 0.32, -0.12, 1.4), 0.012, MT.metal('#c7cacd'), 'freezer_handle', seg=8)
        for j in range(4):
            G.box(fz, 'frozen', (0.62, 0.04, 0.13), m(('#2f6b9a', '#c4322a', '#e9c46a', '#3f7a46', '#f2b6c4')[(j + k) % 5], 0.6), (u, -0.03, 0.42 + j * 0.43))
    G.box(fz, 'freezer_header', (11.2, 0.12, 0.42), m('#2f6b9a', 0.6), (0, -0.12, 2.35), bevel=0.01)
    for u, txt in ((-2.8, 'DAIRY'), (2.8, 'FROZEN')):
        G.text(fz, txt, 0.24, m('#f6e7c8', 0.6), (u, -0.19, 2.27))
    G.text(fz, 'MAYBE MART', 0.55, red, (0, -0.03, 3.55), font='C:/Windows/Fonts/arialbd.ttf')
    # gondola rows either side of the main aisle (faces toward the camera only; backs are plain panels)
    labels = (('1  BAKERY', '#e9a03a'), ('2  CEREAL', '#2f6b9a'), ('3  SNACKS', '#c4322a'),
              ('4  CANS', '#3f7a46'), ('5  DRINKS', '#2f6b9a'), ('6  PASTA', '#c4532f'))
    for s in (-1, 1):
        for i, y in enumerate((-2.6, 1.0, 4.6)):
            P2.aisle_shelf2('row%d_%d' % (s, i), (s * 3.7, y, 0), 0, None, L=4.2, h=2.0, seed=i * 5 + (s > 0) * 2)
            G.box(None, 'row_back', (4.2, 0.45, 2.0), m('#e9e6e0', 0.5), (s * 3.7, y + 0.42, 1.0), bevel=0.004)
            ec = P2.aisle_shelf2('endcap%d_%d' % (s, i), (s * 1.38, y + 0.2, 0), 90 if s < 0 else -90, None, L=0.9, h=1.6, seed=40 + i + (s > 0) * 3)
            G.box(None, 'endcap_top', (0.5, 0.9, 0.3), red, (s * 1.45, y + 0.2, 1.88), bevel=0.01)
            G.text(None, 'SALE', 0.14, m('#f6e7c8', 0.6), (s * 1.19, y + 0.2, 1.84), rot=(math.radians(90), 0, math.radians(90 if s < 0 else -90)))
        for i, y in enumerate((-0.8, 2.8, 6.6)):
            txt, c = labels[i + (3 if s > 0 else 0)]
            _hang_sign('aisle_sign%d_%d' % (s, i), (s * 3.7, y, 3.45), 1.5, 0.42, c, txt, size=0.15, drop=0.9)
    # produce up front: tables of fruit crates, watermelon bin, sign
    fruit = (('#c4322a', (1, 1, 1)), ('#e9a03a', (1, 1, 1)), ('#9fc43a', (1, 1, 1)), ('#f2d24c', (2.0, 0.75, 0.75)), ('#7a3b52', (1, 1, 1)), ('#e9c46a', (1, 1, 1)))
    for s in (-1, 1):
        for t, (tx, y) in enumerate(((-0.9 * s, -6.2 if s < 0 else -4.6),)):
            G.box(None, 'produce_table', (1.95, 0.95, 0.6), wood('#8a5530', 3), (tx, y, 0.3), bevel=0.01)
            G.box(None, 'produce_skirt', (1.97, 0.02, 0.5), m('#3f7a46', 0.6), (tx, y - 0.48, 0.3), bevel=0.004)
            for kk in range(9):
                G.box(None, 'skirt_stripe', (0.1, 0.022, 0.5), m('#efe4cc', 0.6), (tx - 0.88 + kk * 0.22, y - 0.482, 0.3))
            for c in range(3):
                col, sc = fruit[(c + (s > 0) * 3) % 6]
                _fruit_crate('crate%d_%d_%d' % (s, t, c), (tx - 0.62 + c * 0.62, y - 0.08, 0.66), 0, col, scale=sc).rotation_euler.x = math.radians(14)
        mx, my = (-2.3, -4.9) if s < 0 else (2.3, -6.4)
        G.box(None, 'melon_bin', (1.0, 1.0, 0.62), MT.weave('#c79a62', 60.0, bump=0.08), (mx, my, 0.31), bevel=0.01)
        for k in range(7):
            G.ball(None, 'melon', 0.17, MT.stripes('#2f6b3a', '#4f8a46', freq=14.0, axis='X', name='melon'), (mx + (k % 3 - 1) * 0.3, my + (k // 3 - 1) * 0.3, 0.72 + (k % 2) * 0.05), scale=(1.25, 1, 1), seg=14, rings=8)
        pass
    # can pyramid + cart
    _hang_sign('produce_sign', (0.0, -5.4, 3.75), 2.2, 0.46, '#3f7a46', 'FRESH PRODUCE', size=0.19, drop=0.4)
    pyr = G.root('can_pyramid', (-0.75, -2.7, 0))
    G.box(pyr, 'pallet', (0.8, 0.8, 0.12), wood('#b98552', 7), (0, 0, 0.06), bevel=0.005)
    for lvl, n in enumerate((4, 3, 2, 1)):
        for i in range(n):
            for j in range(n):
                p = ((i - (n - 1) / 2) * 0.17, (j - (n - 1) / 2) * 0.17, 0.12 + lvl * 0.13)
                G.cyl(pyr, 'pyr_can', 0.075, 0.13, MT.metal('#b9bcc0', 0.4), p, seg=14)
                G.cyl(pyr, 'pyr_label', 0.0755, 0.08, m('#c4322a' if (i + j + lvl) % 2 else '#e9c46a', 0.6), (p[0], p[1], p[2] + 0.025), seg=14, cap=False)
    G.box(pyr, 'pyr_sign', (0.5, 0.04, 0.3), m('#e9c46a', 0.6), (0, -0.45, 0.85), bevel=0.01)
    G.text(pyr, '2 FOR 1', 0.08, red, (0, -0.475, 0.82))
    P.shopping_cart('cart', (1.25, -7.4, 0), -20, None)
    P.groceries('cart_food', (1.25, -7.4, 0.55), -20, None, n=8, seed=4, spread=(0.4, 0.25))
    # ceiling: rows of light panels + a few big soft lights so the big room stays even but warm
    for x in (-3.7, 0.0, 3.7):
        for k in range(6):
            G.box(None, 'ceiling_panel', (0.7, 2.0, 0.03), MT.emission('#fbfaf5', 1.0), (x, -7.5 + k * 3.0, r.H - 0.02))
    for x, y in ((0, -5.5), (0, -0.5), (0, 4.5)):                     # 3 wide lights (was 7: render time)
        G.area_light(None, 'store_soft', (x, y, r.H - 0.15), 360, 3.0, (1.0, 0.96, 0.9), sy=4.5)
    cam = ((-0.35, -8.9, 1.65), (0.3, 6.0, 1.5), 20)
    return dict(L=_L(r, cam[0], panels=3, panel_w=40, fill_k=0.4, exposure=-0.9), cam=cam, focus=(0.5, -3.5, 1.0), fstop=7.0, preset='store')


# ============================================================ 39. supermarket checkout (MAYBE MART front end)
def build_checkout(variant='store'):
    """the front end of MAYBE MART (same store as 38), our own layout: one-point view down the front aisle. Five
    checkout lanes recede on the right with lit numbered signs and warm lamps; a wall of street windows runs down the
    left; the sliding-door entrance glows at the far end with a cart corral. Gumball machines, a rocket ride, flower
    buckets, balloons, an EXPRESS sign. Same cream walls, red brand band and mint checker floor as the aisles."""
    r = rk.Room('checkout', W=9.0, D=20.0, H=4.4, WY=10.0, wall=m('#e6dfcc', 0.85), floor=rk.checker('#ece4d2', '#8fb3a2', 0.6), ceiling='#ebe6dc')
    win_y = (-5.0, -1.8, 1.4, 4.6, 7.8)
    for k, y in enumerate(win_y):
        r.window('left', y, 1.65, w=2.5, h=2.7, view='street', panes=(2, 2), seed=60 + k, trim='#c7cacd', sill_props=False)
    r.holes['back'].append((-1.6, 2.4, -0.05, 2.7))
    r.build()
    red = m('#c4322a', 0.6); ch = MT.metal('#c7cacd', 0.35)
    for w_ in ('left', 'right', 'back'):
        a, b = r.span(w_)
        G.box(r.F[w_], 'brand_band', (b - a, 0.02, 0.32), red, ((a + b) / 2, -0.011, 3.35))
    F = r.F['back']
    pl = G.plane(F, 'door_view', 5.0, 4.0, rk.view_mat('street', False, 9), (-1.6, 1.4, 1.7)); rk.no_shadow(pl)
    for sx in (-1, 1):
        G.box(F, 'door_post', (0.12, 0.14, 2.75), ch, (-1.6 + sx * 1.22, 0.0, 1.37), bevel=0.006)
        G.box(F, 'door_slide', (0.07, 0.07, 2.6), ch, (-1.6 + sx * 0.6, 0.03, 1.3), bevel=0.004)
    G.box(F, 'door_head', (2.6, 0.16, 0.16), ch, (-1.6, 0.0, 2.78), bevel=0.006)
    G.box(F, 'entrance_sign', (1.6, 0.05, 0.36), m('#3f7a46', 0.6), (-1.6, -0.06, 3.0), bevel=0.01)
    G.text(F, 'WELCOME', 0.17, m('#f6e7c8', 0.6), (-1.6, -0.09, 2.94))
    G.text(F, 'MAYBE MART', 0.42, red, (1.9, -0.03, 2.5), font='C:/Windows/Fonts/arialbd.ttf')
    G.box(None, 'entry_mat', (2.4, 1.4, 0.012), MT.weave('#3a3a44', 90.0, bump=0.3), (-1.6, 9.2, 0.006), bevel=0.01)
    # lanes: counters run along X on the right, numbered light boxes at the aisle end, warm lamp over each
    for k, y in enumerate((-5.6, -3.0, -0.4, 2.2, 4.8)):
        col = ('#2f6b9a', '#c4322a', '#3f7a46', '#e9a03a', '#2f6b9a')[k]
        ln = P2.checkout2('lane%d' % k, (2.15, y, 0), 0, None, colour=col)
        for o in [o for o in ln.children_recursive if o.name.startswith('lane_sign') or o.type == 'FONT']:
            bpy.data.objects.remove(o)
        P.groceries('belt_food%d' % k, (1.75, y - 0.05, 0.92), 0, None, n=6, seed=20 + k, spread=(0.55, 0.15))
        lp = G.root('lane_light%d' % k, (0.75, y + 0.15, 0))
        G.rod(lp, (0, 0, 0), (0, 0, 2.45), 0.03, ch, 'lane_pole', seg=10)
        G.box(lp, 'lane_box', (0.44, 0.12, 0.44), m('#2b2522', 0.6), (0, 0, 2.45), bevel=0.02)
        G.box(lp, 'lane_num', (0.36, 0.01, 0.36), MT.emission('#f6e7c8', 1.6), (0, -0.062, 2.45))
        G.text(lp, str(k + 1), 0.26, red, (0, -0.075, 2.36), font='C:/Windows/Fonts/arialbd.ttf')
        P2.pendant2('lane_pendant%d' % k, (2.0, y, r.H), 0, None, shade=col, drop=1.6, power=65, on=True)
        mg = G.root('mag_rack%d' % k, (0.85, y - 0.45, 0))
        G.box(mg, 'mag_stand', (0.24, 0.45, 1.15), m('#2b2522', 0.6), (0, 0, 0.575), bevel=0.01)
        for i in range(6):
            G.box(mg, 'magazine', (0.02, 0.13, 0.18), m(('#e9573f', '#2f6b9a', '#e9c46a', '#f2b6c4', '#3f7a46', '#7a3b52')[(i + k) % 6], 0.6),
                  (-0.125, -0.14 + (i % 3) * 0.14, 0.68 + (i // 3) * 0.3), rot=(0, math.radians(10), 0))
    _hang_sign('express_sign', (1.6, -5.6, 3.55), 1.8, 0.4, '#e9c46a', 'EXPRESS  10 ITEMS', tcol='#c4322a', size=0.13, drop=0.45)
    # window side: gumballs, rocket ride, flower buckets, balloons by the door, cart corral
    _gumball('gumball', (-3.7, -3.4, 0)); _gumball('gumball2', (-3.7, -3.0, 0))
    rk_ = G.root('rocket_ride', (-3.5, 0.0, 0), -20)
    G.box(rk_, 'ride_base', (0.95, 0.95, 0.28), m('#e9c46a', 0.55), (0, 0, 0.14), bevel=0.03)
    G.cyl(rk_, 'rocket_body', 0.27, 1.0, m('#c4322a', 0.5), (0, 0, 0.28), seg=20)
    G.cyl(rk_, 'rocket_nose', 0.27, 0.45, m('#fbf8f1', 0.5), (0, 0, 1.28), r2=0.02, seg=20)
    G.cyl(rk_, 'porthole', 0.09, 0.02, m('#8ad0e8', 0.4), (0.27, 0, 0.95), rot=(0, math.radians(90), 0), seg=16)
    for a in range(3):
        G.box(rk_, 'fin', (0.04, 0.28, 0.4), m('#2f6b9a', 0.5), (math.cos(a * 2.09) * 0.3, math.sin(a * 2.09) * 0.3, 0.45), rot=(0, 0, a * 2.09 + math.pi / 2), bevel=0.01)
    G.box(rk_, 'ride_sign', (0.02, 0.3, 0.16), m('#fbf8f1', 0.6), (0.48, 0, 0.2))
    for k, (y, vc) in enumerate(((3.0, '#3f7a46'), (3.4, '#2f6b9a'), (3.8, '#3f7a46'), (4.2, '#e9a03a'))):
        rk.vase_flowers('bucket%d' % k, (-3.9, y, 0.0), vase=vc, flowers=(('#e9573f', '#f6c453', '#f2b6c4'), ('#fbf8f1', '#f2b6c4', '#c9a0e0'), ('#f6c453', '#e9573f', '#fbf8f1'), ('#f2b6c4', '#e9573f', '#fbf8f1'))[k], n=7, seed=k)
    for k, c in enumerate(('#c4322a', '#e9c46a', '#2f6b9a', '#f2b6c4', '#3f7a46')):
        P2.balloon2('co_balloon%d' % k, (0.0 + k * 0.13, 8.6 + (k % 2) * 0.12, 0), 0, None, colour=c, h=2.3 + k * 0.1)
    for k in range(4):
        P.shopping_cart('corral_cart%d' % k, (-3.6, 6.6 + k * 0.3, 0), 0, None)
    P.shopping_cart('near_cart', (-1.6, -7.2, 0), 25, None)
    P.groceries('near_cart_food', (-1.6, -7.2, 0.55), 25, None, n=9, seed=33, spread=(0.4, 0.25))
    # ceiling: two rows of panels; cool daylight from each window, soft store lights
    for x in (-2.0, 2.0):
        for k in range(6):
            G.box(None, 'ceiling_panel', (0.7, 2.0, 0.03), MT.emission('#fbfaf5', 1.0), (x, -7.5 + k * 3.2, r.H - 0.02))
    for k, y in enumerate(win_y):
        G.area_light(None, 'window_cool%d' % k, (r.x0 + 0.4, y, 1.7), 120, 2.2, (0.72, 0.83, 1.0), rot=(0, math.radians(-90), 0), sy=2.6)
    for y in (-5.5, 0.0, 5.5):
        G.area_light(None, 'store_soft', (-1.0, y, r.H - 0.15), 150, 2.4, (1.0, 0.96, 0.9))
    cam = ((-1.25, -9.3, 1.62), (-0.5, 8.0, 1.55), 20)
    return dict(L=_L(r, cam[0], panels=3, panel_w=40, fill_k=0.4, fill_col=(0.78, 0.86, 1.0), exposure=-0.85), cam=cam, focus=(0.5, -3.0, 1.2), fstop=7.0, preset='store')


# ============================================================ food helpers (Dec 9)
def _burger(parent, loc):
    x, y, z = loc
    G.cyl(parent, 'bun_bottom', 0.065, 0.025, m('#d9a35a', 0.8), (x, y, z), seg=14)
    G.cyl(parent, 'patty', 0.068, 0.022, m('#5a3424', 0.85), (x, y, z + 0.025), seg=14)
    G.box(parent, 'cheese', (0.11, 0.11, 0.006), m('#f2c94c', 0.6), (x, y, z + 0.05), rot=(0, 0, 0.78))
    G.cyl(parent, 'lettuce', 0.07, 0.008, m('#7aa64e', 0.8), (x, y, z + 0.054), seg=14)
    G.ball(parent, 'bun_top', 0.066, m('#d9a35a', 0.8), (x, y, z + 0.062), scale=(1, 1, 0.62), seg=14, rings=8)


def _fries(parent, loc, col='#c4322a'):
    x, y, z = loc
    G.box(parent, 'fry_box', (0.08, 0.05, 0.09), m(col, 0.6), (x, y, z + 0.045), bevel=0.006)
    for k in range(8):
        G.box(parent, 'fry', (0.011, 0.011, 0.09), m('#f2c94c', 0.7), (x - 0.03 + (k % 4) * 0.02, y - 0.01 + (k // 4) * 0.02, z + 0.1 + (k % 3) * 0.01), rot=(0.1 * (k % 3 - 1), 0.12 * (k % 2), 0))


def _cup(parent, loc, col='#c4322a'):
    x, y, z = loc
    G.cyl(parent, 'cup', 0.042, 0.15, m('#fbf8f1', 0.6), (x, y, z), r2=0.05, seg=14)
    G.cyl(parent, 'cup_band', 0.047, 0.05, m(col, 0.6), (x, y, z + 0.06), seg=14, cap=False)
    G.cyl(parent, 'cup_lid', 0.052, 0.012, m('#fbf8f1', 0.6), (x, y, z + 0.15), seg=14)
    G.rod(parent, (x + 0.01, y, z + 0.15), (x + 0.02, y, z + 0.25), 0.005, m(col), 'straw', seg=6)


def _tray_meal(name, loc, rot=0, tray='#c4532f', col='#c4322a'):
    R = G.root(name, loc, rot)
    G.box(R, 'tray', (0.42, 0.32, 0.02), m(tray, 0.5), (0, 0, 0.01), bevel=0.006)
    _burger(R, (-0.08, 0.02, 0.02)); _fries(R, (0.1, 0.06, 0.02), col); _cup(R, (0.12, -0.08, 0.02), col)
    return R


# ============================================================ 40. diner (long room, one-point view)
def build_diner(variant='night'):
    """our diner, seen straight down the middle: teal booths under windows on the left, a red counter with chrome
    stools on the right and a back bar with shake mixers, coffee pots and mugs; at the far end a big neon EAT, the
    MAYBEVILLE DINER sign, a glowing jukebox and the kitchen pass with order tickets. Red pendants over the booths,
    teal ones over the counter, black + cream checker floor. Night: neon outside the windows; day: street daylight."""
    night = variant == 'night'
    r = rk.Room('diner', W=5.2, D=9.5, H=3.0, WY=4.0, wall=TX.plaster('#efe0c0', amount=0.06), floor=rk.checker('#2b2522', '#efe6d4', 0.4), ceiling='#f2e8d6')
    booth_y = (-2.9, -0.7, 1.5)
    for k, y in enumerate(booth_y):
        r.window('left', y, 1.65, w=1.7, h=1.15, view='street', night=night, panes=(2, 1), seed=80 + k, trim='#c7cacd', sill_props=False)
    r.build()
    teal = m('#2f6b6b', 0.55); red = m('#c4322a', 0.5); ch = MT.metal('#c7cacd', 0.3)
    for w_ in ('left', 'right', 'back'):
        a, b = r.span(w_)
        G.box(r.F[w_], 'wainscot', (b - a, 0.02, 0.95), teal, ((a + b) / 2, -0.01, 0.475))
        G.box(r.F[w_], 'chrome_trim', (b - a, 0.03, 0.04), ch, ((a + b) / 2, -0.02, 0.96))
        G.box(r.F[w_], 'red_stripe', (b - a, 0.02, 0.1), red, ((a + b) / 2, -0.011, 2.5))
    # booths on the left
    for k, y in enumerate(booth_y):
        for s, ry in ((1, 0), (-1, 180)):
            b = P2.booth2('booth%d_%d' % (k, s), (0, 0, 0), 0, None, colour='#2f6b6b', w=1.2)
            b.location = (-1.98, y + s * 0.62, 0); b.rotation_euler = (0, 0, math.radians(ry))
        P2.diner_table2('dtable%d' % k, (-1.98, y, 0), 0, None, w=1.0, d=0.62, top='#9fd0bc')
        P2.condiments2(None, -2.3, y, 0.76)
        P2.milkshake2('shake%d' % k, (-1.85, y + 0.12, 0.76), 0, None, flavour=('#f2b6c4', '#f6e7c8', '#8a5a3a')[k])
        P.plate_food('plate%d' % k, (-1.8, y - 0.14, 0.76), 0, None, food=('pancakes', 'eggs', 'pancakes')[k])
        P2.pendant2('booth_pendant%d' % k, (-1.98, y, r.H), 0, None, shade='#c4322a', drop=1.0, power=90 if night else 22, on=True)
        if night:
            G.box(r.F['left'], 'neon_out', (0.8, 0.02, 0.15), MT.emission(('#ff5a8a', '#6ad0ff', '#ffd25a')[k], 9.0), (y, 1.25, 1.75))
    # counter + stools on the right
    cnt = G.root('counter', (1.5, 0.4, 0))
    G.box(cnt, 'counter_body', (0.7, 6.0, 1.0), m('#efe6d4', 0.6), (0, 0, 0.5), bevel=0.01)
    G.box(cnt, 'counter_front', (0.02, 6.0, 0.8), red, (-0.36, 0, 0.45))
    for k in range(13):
        G.box(cnt, 'front_rib', (0.025, 0.06, 0.8), ch, (-0.375, -2.9 + k * 0.48, 0.45), bevel=0.01)
    G.box(cnt, 'counter_top', (0.8, 6.1, 0.05), m('#c4322a', 0.45), (-0.02, 0, 1.03), bevel=0.012)
    G.box(cnt, 'counter_edge', (0.03, 6.1, 0.06), ch, (-0.42, 0, 1.02), bevel=0.01)
    for k in range(6):
        st = G.root('stool%d' % k, (0.82, -2.1 + k * 1.0, 0))
        G.cyl(st, 'stool_foot', 0.2, 0.03, ch, (0, 0, 0), seg=18)
        G.cyl(st, 'stool_post', 0.035, 0.72, ch, (0, 0, 0), seg=10)
        G.cyl(st, 'stool_seat', 0.2, 0.09, red, (0, 0, 0.72), seg=20)
        G.torus(st, 'stool_rim', 0.2, 0.012, ch, (0, 0, 0.765), seg=24, rseg=4)
    for k, (y, c) in enumerate(((-1.6, '#e9c46a'), (0.4, '#f2b6c4'), (2.4, '#9fd0e8'))):
        G.cyl(None, 'pie_stand', 0.04, 0.1, ch, (1.55, y, 1.055), seg=12)
        G.cyl(None, 'pie', 0.13, 0.05, m(c, 0.7), (1.55, y, 1.15), seg=18)
        G.ball(None, 'pie_dome', 0.16, m('#dfe9ee', 0.3), (1.55, y, 1.17), scale=(1, 1, 0.8), seg=16, rings=8)
    for k, y in enumerate((-2.4, -0.6, 1.4)):
        G.box(None, 'napkin_box', (0.09, 0.12, 0.12), ch, (1.28, y, 1.115), bevel=0.01)
        G.cyl(None, 'ketchup', 0.025, 0.14, red, (1.28, y + 0.12, 1.055), seg=10)
        G.cyl(None, 'mustard', 0.025, 0.14, m('#e9c46a', 0.5), (1.28, y + 0.18, 1.055), seg=10)
    P2.milkshake2('counter_shake', (1.3, -1.1, 1.055), 0, None, flavour='#f2b6c4')
    P.plate_food('counter_plate', (1.35, 0.9, 1.055), 0, None, food='pancakes')
    reg = G.root('register', (1.55, 3.05, 1.055))
    G.box(reg, 'reg_body', (0.32, 0.36, 0.16), m('#2b2522', 0.5), (0, 0, 0.08), bevel=0.02)
    G.box(reg, 'reg_glow', (0.005, 0.2, 0.08), MT.emission('#9fd0e8', 1.2), (-0.165, 0, 0.12))
    Fr = r.F['right']
    G.box(Fr, 'back_bar', (6.4, 0.45, 0.95), MT.metal('#b9bcc0', 0.45), (-0.4, -0.225, 0.475), bevel=0.01)
    G.box(Fr, 'bar_shelf', (6.4, 0.25, 0.04), wood('#8a5530', 3), (-0.4, -0.125, 1.7), bevel=0.004)
    for k in range(12):
        G.cyl(Fr, 'mug', 0.045, 0.1, m(('#fbf8f1', '#c4322a', '#2f6b6b')[k % 3], 0.5), (-3.2 + k * 0.5, -0.12, 1.72), seg=12)
    for k, u in enumerate((-2.0, 0.2)):
        mx = G.root('shake_mixer%d' % k); rk.parent_to(mx, Fr, (u, -0.22, 0.95))
        G.box(mx, 'mixer_base', (0.2, 0.18, 0.12), m('#9fd0bc', 0.5), (0, 0, 0.06), bevel=0.02)
        G.rod(mx, (0, 0.05, 0.12), (0, 0.05, 0.5), 0.025, m('#9fd0bc', 0.5), 'mixer_post', seg=10)
        G.box(mx, 'mixer_head', (0.14, 0.24, 0.12), m('#9fd0bc', 0.5), (0, -0.02, 0.52), bevel=0.03)
        G.cyl(mx, 'mixer_cup', 0.05, 0.18, ch, (0, -0.08, 0.15), r2=0.055, seg=14)
    for k, u in enumerate((1.3, 1.7)):
        G.cyl(Fr, 'coffee_maker', 0.12, 0.35, m('#2b2522', 0.5), (u, -0.22, 0.95), seg=14)
        G.ball(Fr, 'coffee_pot', 0.08, m('#5a3424', 0.4), (u, -0.33, 1.03), seg=12, rings=8)
    G.box(Fr, 'letter_board', (1.3, 0.04, 0.6), m('#2b2522', 0.7), (-1.0, -0.03, 2.1), bevel=0.01)
    for j, ln in enumerate(("TODAY'S SPECIAL", 'PANCAKES  4', 'SHAKES  3')):
        G.text(Fr, ln, 0.075 if j else 0.07, m('#fbf8f1' if j else '#f6c453', 0.6), (-1.0, -0.055, 2.26 - j * 0.15))
    r.clock('right', 1.3, 2.15, r=0.18, rim='#2f6b6b', hour=9, minute=5)
    for k, y in enumerate((-1.6, 0.6, 2.6)):
        P2.pendant2('counter_pendant%d' % k, (1.45, y, r.H), 0, None, shade='#2f6b6b', drop=0.95, power=80 if night else 20, on=True)
    # far wall: dark sign band with MAYBEVILLE DINER, big neon EAT, jukebox, kitchen pass with tickets
    Fb = r.F['back']
    G.box(Fb, 'sign_band', (5.2, 0.03, 0.42), m('#2b2522', 0.6), (0, -0.015, 2.72))
    G.text(Fb, 'MAYBEVILLE  DINER', 0.22, MT.emission('#ff7aa8', 5.0), (0, -0.04, 2.64), font='C:/Windows/Fonts/arialbd.ttf')
    G.torus(Fb, 'eat_ring', 0.42, 0.025, MT.emission('#6ad0ff', 5.0), (-0.55, -0.04, 1.85), rot=(math.radians(90), 0, 0), seg=40, rseg=6)
    G.text(Fb, 'EAT', 0.34, MT.emission('#ff3a4a', 7.0), (-0.55, -0.05, 1.73), font='C:/Windows/Fonts/arialbd.ttf')
    G.point_light(Fb, 'neon_glow', (-0.55, -0.6, 1.9), 30 if night else 10, (1.0, 0.45, 0.5), 0.4)
    jb = G.root('jukebox'); rk.parent_to(jb, Fb, (-1.9, -0.35, 0))
    G.box(jb, 'jb_body', (0.8, 0.55, 1.2), m('#8a3a2a', 0.5), (0, 0, 0.6), bevel=0.04)
    G.cyl(jb, 'jb_arch', 0.4, 0.55, m('#8a3a2a', 0.5), (0, 0, 1.2), rot=(math.radians(90), 0, 0), seg=24)
    G.cyl(jb, 'jb_glow', 0.33, 0.57, MT.emission('#ffb04a', 3.0), (0, 0, 1.2), rot=(math.radians(90), 0, 0), seg=24)
    for k, c in enumerate(('#ff5a8a', '#6ad0ff', '#ffd25a')):
        G.box(jb, 'jb_tube', (0.05, 0.57, 0.9), MT.emission(c, 3.0), (-0.32 + k * 0.32, 0, 0.6))
    G.box(jb, 'jb_window', (0.5, 0.57, 0.3), m('#2b2522', 0.5), (0, 0, 0.95))
    G.point_light(Fb, 'jb_light', (-1.9, -0.9, 1.3), 25 if night else 8, (1.0, 0.6, 0.4), 0.3)
    G.box(Fb, 'kitchen_pass', (1.5, 0.05, 0.6), MT.emission('#ffd9a0', 1.0), (1.15, -0.01, 1.55))
    G.box(Fb, 'pass_shelf', (1.7, 0.3, 0.04), ch, (1.15, -0.15, 1.24), bevel=0.005)
    G.box(Fb, 'pass_frame', (1.7, 0.06, 0.08), ch, (1.15, -0.04, 1.89), bevel=0.005)
    G.rod(Fb, (0.45, -0.12, 1.82), (1.85, -0.12, 1.82), 0.008, ch, 'order_rail', seg=6)
    for k in range(6):
        G.box(Fb, 'ticket', (0.08, 0.005, 0.12), m('#fbf8f1', 0.7), (0.55 + k * 0.24, -0.13, 1.74), rot=(0, 0.1 * (k % 3 - 1), 0))
    for k in range(2):
        P.plate_food('pass_plate%d' % k, tuple(r.world('back', 0.8 + k * 0.6, 0.15, 1.26)), 0, None, food=('pancakes', 'eggs')[k])
    fan = G.root('ceiling_fan', (-0.3, 0.8, r.H))
    G.rod(fan, (0, 0, 0), (0, 0, -0.25), 0.015, ch, 'fan_rod', seg=8)
    G.cyl(fan, 'fan_motor', 0.12, 0.12, ch, (0, 0, -0.36), seg=18)
    for j in range(4):
        G.box(fan, 'fan_blade', (0.58, 0.12, 0.015), wood('#6a4024', 4), (math.cos(j * math.pi / 2 + 0.4) * 0.4, math.sin(j * math.pi / 2 + 0.4) * 0.4, -0.3),
              rot=(math.radians(8), 0, j * math.pi / 2 + 0.4), bevel=0.01)
    cam = ((0.0, -5.15, 1.5), (-0.05, 4.0, 1.5), 20)
    L = _L(r, cam[0], sun_el=20, fill_k=0.9 if night else 0.7, fill_col=(0.74, 0.84, 1.0))
    return dict(L=L, cam=cam, focus=(0.0, -0.5, 1.0), fstop=6.0)


# ============================================================ 41. fast food (dining room to a glowing counter)
def build_fast_food(variant='store'):
    """BURGER BUDDY, our own fast food place, seen straight down the dining room: little tables under the left
    windows, red booths along the right wall, a queue rope and a condiment station, and at the far end the long
    counter with three registers under four glowing menu boards and the brand sign, the kitchen behind it (fryers,
    grill, heat lamps, soda fountain). Trays with burgers, fries and cups on the tables."""
    night = variant == 'night'
    r = rk.Room('fastfood', W=5.2, D=11.0, H=3.4, WY=4.5, wall=m('#e9c46a', 0.75), floor=rk.checker('#e9c46a', '#efe4cc', 0.4), ceiling='#f2e8d6')
    win_y = (-3.6, -0.9, 1.6)
    for k, y in enumerate(win_y):
        r.window('left', y, 1.6, w=1.8, h=1.3, view='street', night=night, panes=(2, 1), seed=90 + k, trim='#efe4cc', sill_props=False)
    r.build()
    tile = TX.tiles_square('#c4322a', '#efe4cc', tile=0.15, size=0.6, name='ff_tiles')
    red = m('#c4322a', 0.5); ch = MT.metal('#c7cacd', 0.3)
    for w_ in ('left', 'right', 'back'):
        a, b = r.span(w_)
        G.box(r.F[w_], 'tile_wainscot', (b - a, 0.02, 1.1), tile, ((a + b) / 2, -0.01, 0.55))
        G.box(r.F[w_], 'tile_cap', (b - a, 0.035, 0.05), red, ((a + b) / 2, -0.018, 1.12), bevel=0.005)
    # counter across the back
    G.box(None, 'front_counter', (4.8, 0.7, 1.05), m('#efe4cc', 0.6), (0, 2.85, 0.525), bevel=0.01)
    G.box(None, 'front_counter_top', (4.9, 0.8, 0.05), m('#3a3532', 0.5), (0, 2.85, 1.075), bevel=0.01)
    G.box(None, 'counter_stripe', (4.8, 0.02, 0.18), red, (0, 2.49, 0.78))
    for k, x in enumerate((-1.4, 0.0, 1.4)):
        G.box(None, 'register', (0.35, 0.3, 0.15), m('#2b2522', 0.5), (x, 2.9, 1.17), bevel=0.02)
        G.box(None, 'register_screen', (0.3, 0.03, 0.2), MT.emission('#9fd0e8', 1.4), (x, 2.84, 1.38), rot=(math.radians(-15), 0, 0))
        G.box(None, 'reg_num', (0.18, 0.03, 0.18), m('#e9c46a', 0.5), (x, 2.48, 0.95), bevel=0.01)
        G.text(None, str(k + 1), 0.12, red, (x, 2.465, 0.9), font='C:/Windows/Fonts/arialbd.ttf')
    for k in range(7):
        G.box(None, 'tray_stack', (0.45, 0.35, 0.02), m('#c4532f', 0.5), (2.05, 2.8, 1.11 + k * 0.022), bevel=0.006)
    _tray_meal('counter_meal', (-0.8, 2.75, 1.1), 0)
    # kitchen behind
    Fb = r.F['back']
    G.box(Fb, 'kitchen_counter', (5.2, 0.6, 0.95), MT.metal('#b9bcc0', 0.5), (0, -0.3, 0.475), bevel=0.01)
    for k in range(3):
        G.box(Fb, 'fryer', (0.45, 0.5, 0.15), MT.metal('#9a9ea2', 0.5), (-2.2 + k * 0.5, -0.3, 1.0), bevel=0.01)
        G.box(Fb, 'fry_oil', (0.38, 0.4, 0.01), m('#c98a2a', 0.4), (-2.2 + k * 0.5, -0.3, 1.075))
    G.box(Fb, 'grill', (1.2, 0.5, 0.06), m('#2b2522', 0.6), (-0.3, -0.3, 0.98), bevel=0.01)
    for k in range(6):
        G.cyl(Fb, 'grill_patty', 0.06, 0.02, m('#5a3424', 0.85), (-0.75 + k * 0.18, -0.3, 1.01), seg=12)
    G.box(Fb, 'heat_lamp', (2.0, 0.3, 0.05), MT.emission('#ff9a4a', 2.5), (1.2, -0.3, 1.75))
    G.point_light(Fb, 'heat_glow', (1.2, -0.4, 1.6), 40 if night else 25, (1.0, 0.55, 0.3), 0.3)
    sf = G.root('soda'); rk.parent_to(sf, Fb, (1.95, -0.35, 0.95))
    G.box(sf, 'fountain', (0.8, 0.45, 0.65), red, (0, 0, 0.33), bevel=0.02)
    for k in range(3):
        G.box(sf, 'soda_label', (0.14, 0.01, 0.2), m(('#2f6b9a', '#3f7a46', '#e9c46a', '#f2b6c4')[k], 0.5), (-0.27 + k * 0.18, -0.23, 0.45))
    G.box(Fb, 'cup_shelf', (5.2, 0.3, 0.04), MT.metal('#b9bcc0', 0.5), (0, -0.15, 1.85))
    for k in range(13):
        G.cyl(Fb, 'shelf_cup', 0.045, 0.14, m('#fbf8f1', 0.6), (-2.3 + k * 0.38, -0.15, 1.87), r2=0.05, seg=12)
        G.cyl(Fb, 'shelf_cup_band', 0.051, 0.05, m(('#c4322a', '#e9c46a')[k % 2], 0.6), (-2.3 + k * 0.38, -0.15, 1.93), seg=12, cap=False)
    # menu boards + brand
    G.box(Fb, 'upper_wall', (5.2, 0.02, 1.35), m('#2b2522', 0.6), (0, -0.01, 2.68))
    for k in range(3):
        u = -1.7 + k * 1.7
        img = rk.poster_image(('food', 'menu', 'food', 'menu')[k], k + 3, W=256, H=150)
        G.plane(Fb, 'menu_board', 1.55, 0.88, MT.image_mat('ffmenu_%d' % k, img, img.shape[1], img.shape[0], 0.5, alpha=False, emit=1.3), (u, -0.045, 2.45))
        G.box(Fb, 'menu_frame', (1.62, 0.04, 0.95), m('#c4322a', 0.5), (u, -0.015, 2.45), bevel=0.01)
    G.text(Fb, 'BURGER BUDDY', 0.38, MT.emission('#ffd25a', 3.0), (0, -0.04, 3.1), font='C:/Windows/Fonts/arialbd.ttf')
    # dining: tables under the windows, booths on the right
    for k, y in enumerate(win_y):
        tb = G.root('ff_table%d' % k, (-1.85, y, 0))
        G.box(tb, 'ff_top', (0.75, 0.75, 0.04), m('#efe4cc', 0.5), (0, 0, 0.74), bevel=0.01)
        G.cyl(tb, 'ff_post', 0.04, 0.72, ch, (0, 0, 0), seg=10)
        G.cyl(tb, 'ff_foot', 0.25, 0.02, ch, (0, 0, 0), seg=16)
        for s in (-1, 1):
            cr = G.root('ff_chair', (-1.85, y + s * 0.6, 0), 0 if s > 0 else 180)
            G.box(cr, 'chair_seat', (0.42, 0.42, 0.05), m(('#c4322a', '#e9c46a', '#2f6b9a')[k], 0.5), (0, 0, 0.45), bevel=0.02)
            G.box(cr, 'chair_back', (0.42, 0.05, 0.4), m(('#c4322a', '#e9c46a', '#2f6b9a')[k], 0.5), (0, 0.2, 0.7), bevel=0.02)
            for sx in (-0.17, 0.17):
                for sy in (-0.17, 0.17):
                    G.rod(cr, (sx, sy, 0.45), (sx, sy, 0), 0.012, ch, 'chair_leg', seg=6)
        _tray_meal('table_meal%d' % k, (-1.85, y, 0.76), 15 * k)
        P2.pendant2('table_pendant%d' % k, (-1.85, y, r.H), 0, None, shade='#c4322a', drop=1.3, power=50 if night else 18, on=True)
    for k, y in enumerate((-3.4, -0.7, 1.9)):
        for s, ry in ((1, 0), (-1, 180)):
            b = P2.booth2('ff_booth%d_%d' % (k, s), (0, 0, 0), 0, None, colour='#c4322a', w=1.2)
            b.location = (2.0, y + s * 0.62, 0); b.rotation_euler = (0, 0, math.radians(ry))
        P2.diner_table2('ff_btable%d' % k, (2.0, y, 0), 0, None, w=1.0, d=0.62, top='#efe4cc')
        if k != 1:
            _tray_meal('booth_meal%d' % k, (1.9, y, 0.76), -10, tray='#2f6b9a', col='#e9a03a')
        P2.pendant2('booth_pendant%d' % k, (2.0, y, r.H), 0, None, shade='#e9c46a', drop=1.3, power=50 if night else 18, on=True)
    # queue rope + condiment station + balloons
    for x in (-1.4, 0.4):
        G.cyl(None, 'rope_post', 0.03, 0.95, MT.metal('#c9a45a', 0.35), (x, 1.6, 0), seg=10)
        G.cyl(None, 'rope_base', 0.15, 0.03, MT.metal('#c9a45a', 0.35), (x, 1.6, 0), seg=14)
    G.tube(None, [tuple(p) for p in G.sag(Vector((-1.4, 1.6, 0.9)), Vector((0.4, 1.6, 0.9)), 10, 0.2)], 0.02, red, 'queue_rope')
    cs = G.root('condiments', (0.75, 0.75, 0))
    G.box(cs, 'cs_body', (0.7, 0.5, 1.0), m('#2b2522', 0.6), (0, 0, 0.5), bevel=0.02)
    G.box(cs, 'cs_top', (0.74, 0.54, 0.04), ch, (0, 0, 1.02), bevel=0.01)
    for k, c in enumerate(('#c4322a', '#e9c46a', '#3f7a46')):
        G.cyl(cs, 'pump', 0.06, 0.22, m(c, 0.5), (-0.22 + k * 0.22, 0.08, 1.04), seg=14)
        G.rod(cs, (-0.22 + k * 0.22, 0.08, 1.26), (-0.22 + k * 0.22, -0.05, 1.3), 0.012, ch, 'pump_nozzle', seg=6)
    G.box(cs, 'napkins', (0.16, 0.12, 0.14), ch, (0.2, -0.15, 1.11), bevel=0.01)
    for k, c in enumerate(('#c4322a', '#e9c46a', '#2f6b9a')):
        P2.balloon2('ff_balloon%d' % k, (-2.35 + k * 0.12, 2.05, 0), 0, None, colour=c, h=2.3 + k * 0.1)
    _hang_sign('promo_sign', (0.0, -1.2, 2.95), 1.8, 0.45, '#c4322a', 'NEW! BIG BUDDY', tcol='#ffd25a', size=0.16, drop=0.2)
    for y in (-3.0, 0.5):
        for x in (-1.2, 1.2):
            G.box(None, 'ceiling_panel', (0.7, 1.4, 0.03), MT.emission('#fff4e0', 1.0), (x, y, r.H - 0.02))
    cam = ((0.1, -4.1, 1.55), (0.0, 4.2, 1.75), 20)
    return dict(L=_L(r, cam[0], panels=3, panel_w=50, fill_k=0.45, fill_col=(0.78, 0.86, 1.0), exposure=-0.6), cam=cam, focus=(0.0, -1.0, 1.0), fstop=6.0, preset='store' if not night else 'night_lamp')


# ============================================================ 42. doctor's exam room
def build_doctor(variant='store'):
    """friendly paediatric exam room: teal exam table with paper, rolling stool, eye chart, wall otoscope, sink
    cabinet with jars (cotton, tongue depressors), height chart, animal posters, window with blinds."""
    r = rk.Room('doctor', W=3.6, D=4.0, H=2.7, WY=1.3, wall=TX.plaster('#d9c49a', amount=0.06), floor=rk.checker('#9fc4b8', '#efe6d4', 0.3))
    r.window('left', 0.2, 1.55, w=0.9, h=1.0, view='garden', blinds=True, seed=42)
    r.build()
    r.wainscot('#5fa8a0', h=0.9, kind='flat')
    r.baseboard(colour='#3f7a72'); r.crown()
    et = P2.exam_table2('exam', (0, 0, 0), 0, None, colour='#5fa8a0'); r.place('back', et, -0.4, 0.45)
    P2.eye_chart2(r.F['right'], 0.4, 1.5, 0.0)
    c = P2.counter2('sink', (0, 0, 0), 0, None, w=1.2, colour='#efe4cc', top='#e6dcc8', sink=True); r.place('right', c, -0.9, 0.31)
    for k, (col, lid) in enumerate((('#fbf8f1', '#9fd0e8'), ('#e9d9b8', '#c4532f'), ('#f2b6c4', '#efe4cc'))):
        rk.jar('djar%d' % k, tuple(r.world('right', -1.35 + k * 0.15, 0.2, 0.94)), col=col, lid=lid, h=0.14, r=0.05)
    G.box(r.F['back'], 'sharps', (0.2, 0.12, 0.25), m('#c4322a', 0.6), (0.9, -0.06, 1.3), bevel=0.01)
    G.box(r.F['back'], 'otoscope_mount', (0.25, 0.06, 0.12), m('#efe6d4', 0.5), (0.4, -0.03, 1.45), bevel=0.01)
    G.tube(r.F['back'], [(0.35, -0.07, 1.42), (0.33, -0.15, 1.1), (0.45, -0.12, 0.9)], 0.008, m('#2b2522', 0.6), 'cord')
    G.box(r.F['back'], 'glove_box', (0.25, 0.1, 0.13), m('#9fd0e8', 0.6), (0.9, -0.05, 1.65), bevel=0.006)
    r.poster('back', -0.4, 1.7, w=0.45, h=0.6, kind='body', seed=7)
    r.poster('right', -0.2, 1.7, w=0.36, h=0.48, kind='safety', seed=8)
    P2.height_marks2(r.F['left'], -0.6, 0.0, marks=((0.9, '90'), (1.0, '100'), (1.1, '110'), (1.2, '120'), (1.3, '130')))
    G.box(r.F['left'], 'height_strip', (0.06, 0.004, 1.0), MT.stripes('#e9c46a', '#efe4cc', freq=20.0, axis='Z', name='hstrip'), (-0.65, -0.002, 1.0))
    P2.doctor_stool2('stool', (0.5, -0.1, 0), 0, None)
    G.box(None, 'scale', (0.35, 0.35, 0.06), m('#efe6d4', 0.5), (1.1, -0.6, 0.03), bevel=0.02)
    r.clock('back', 0.9, 2.15, r=0.13, rim='#3f7a72', hour=10, minute=40)
    r.switch('right', 0.9, 1.15)
    for k in range(2):
        G.box(None, 'ceiling_panel', (0.6, 1.2, 0.02), MT.emission('#fff4e0', 1.1), (-0.4 + k * 0.9, -0.3, r.H - 0.02))
    cam = ((0.6, -2.4, 1.45), (-0.25, 0.6, 1.05), 24)
    return dict(L=_L(r, cam[0], panels=2, panel_w=110, sun_el=30), cam=cam, focus=(-0.3, 0.6, 0.9), fstop=5.0)


# ============================================================ 43. hospital room
def build_hospital(variant='day'):
    """warm hospital room: adjustable bed with rails + blanket, IV pole, heart monitor, big window with a city view,
    flowers + get-well balloons + cards on the window sill, visitor armchair, privacy curtain on a track, whiteboard."""
    night = variant == 'night'
    r = rk.Room('hospital', W=4.0, D=4.2, H=2.7, WY=1.4, wall=TX.plaster('#e2cba4', amount=0.06), floor=rk.checker('#d9c4a0', '#c9b490', 0.45))
    r.window('back', 0.85, 1.55, w=1.5, h=1.25, view='city', night=night, panes=(2, 1), curtain='#7fb3a8', curtain_kind='solid', seed=43)
    r.build()
    r.baseboard(colour='#9a8a6a')
    G.box(r.F['back'], 'headwall', (1.4, 0.06, 0.35), m('#d9d0bc', 0.5), (-0.75, -0.03, 1.3), bevel=0.01)
    for k in range(3):
        G.box(r.F['back'], 'outlet_gas', (0.08, 0.03, 0.08), m(('#3f7a46', '#efe6d4', '#2f6b9a')[k], 0.5), (-1.15 + k * 0.15, -0.07, 1.3))
    G.box(r.F['back'], 'bed_light', (1.2, 0.08, 0.06), MT.emission('#fff1d6', 3.0 if night else 1.0), (-0.75, -0.06, 1.55))
    hb = G.root('hosp_bed'); r.place('back', hb, -0.75, 1.15)
    fm = MT.metal('#b9bcc0', 0.45)
    G.box(hb, 'bed_frame', (1.0, 2.1, 0.1), fm, (0, 0, 0.45), bevel=0.01)
    G.box(hb, 'mattress', (0.92, 2.0, 0.14), m('#f2efe8', 0.8), (0, 0, 0.57), bevel=0.04, seg=2)
    G.box(hb, 'back_rest', (0.92, 0.7, 0.14), m('#f2efe8', 0.8), (0, 0.7, 0.8), rot=(math.radians(35), 0, 0), bevel=0.04, seg=2)
    G.box(hb, 'pillow', (0.6, 0.35, 0.14), m('#fbf8f1', 0.8), (0, 0.75, 1.0), rot=(math.radians(35), 0, 0), bevel=0.06, seg=2)
    G.box(hb, 'blanket', (0.98, 1.2, 0.05), MT.knit('#7fb3a8'), (0, -0.35, 0.66), bevel=0.02)
    G.box(hb, 'blanket_fold', (0.98, 0.15, 0.06), m('#f2efe8', 0.8), (0, 0.27, 0.68), bevel=0.02)
    for sx in (-1, 1):
        G.box(hb, 'rail', (0.03, 0.8, 0.25), fm, (sx * 0.52, 0.2, 0.72), bevel=0.01)
    G.box(hb, 'footboard', (1.0, 0.06, 0.45), m('#c9a06a', 0.6), (0, -1.05, 0.75), bevel=0.02)
    for sx in (-0.42, 0.42):
        for sy in (-0.9, 0.9):
            G.cyl(hb, 'caster', 0.05, 0.04, m('#2b2522'), (sx, sy, 0.05), rot=(0, math.radians(90), 0), seg=10)
            G.rod(hb, (sx, sy, 0.08), (sx, sy, 0.45), 0.02, fm, 'bed_leg', seg=8)
    iv = G.root('iv', tuple(r.world('back', -1.55, 0.6, 0)))
    G.rod(iv, (0, 0, 0.05), (0, 0, 1.9), 0.012, fm, 'iv_pole', seg=8)
    for k in range(5):
        a = k * 1.256
        G.rod(iv, (0, 0, 0.06), (math.cos(a) * 0.25, math.sin(a) * 0.25, 0.04), 0.012, fm, 'iv_leg', seg=6)
    G.box(iv, 'iv_bag', (0.12, 0.03, 0.2), m('#e6ecee', 0.3), (0.08, 0, 1.75), bevel=0.02)
    G.tube(iv, [(0.08, 0, 1.65), (0.15, 0.1, 1.2), (0.4, 0.3, 0.8)], 0.003, m('#e6ecee', 0.3), 'iv_line')
    mon = G.root('monitor_stand', tuple(r.world('back', -1.6, 0.25, 0)))
    G.rod(mon, (0, 0, 0), (0, 0, 1.3), 0.02, fm, 'mon_pole', seg=8)
    G.box(mon, 'mon_box', (0.35, 0.12, 0.28), m('#d9d0bc', 0.5), (0, 0, 1.45), bevel=0.02)
    G.box(mon, 'mon_screen', (0.28, 0.01, 0.2), MT.emission('#1a2a24', 1.0), (0, -0.065, 1.47))
    for k in range(6):
        G.box(mon, 'ecg', (0.04, 0.005, 0.01 + 0.05 * (k == 3)), MT.emission('#5fff9a', 6.0), (-0.11 + k * 0.045, -0.072, 1.47 + 0.02 * (k == 3)))
    sill = r.world('back', 0.85, 0.12, 0.92)
    rk.vase_flowers('hosp_flowers', tuple(sill + Vector((-0.4, 0, 0))), vase='#2f6b9a', flowers=('#e9573f', '#f6c453', '#f2b6c4'))
    for k, c in enumerate(('#c4322a', '#2f6b9a', '#e9c46a')):
        P2.balloon2('balloon%d' % k, tuple(sill + Vector((0.2 + k * 0.18, -0.1, -0.92))), 0, None, colour=c, h=1.7 + k * 0.12)
    for k in range(3):
        G.box(None, 'card', (0.1, 0.005, 0.14), m(('#f2b6c4', '#9fd0e8', '#f6e27a')[k], 0.7), tuple(sill + Vector((0.6 + k * 0.12, 0, 0.07))), rot=(math.radians(-10), 0, 0.3 * (k - 1)))
    ac = P2.armchair2('visitor', (0, 0, 0), 0, None, colour='#c9952e'); r.place('right', ac, 0.0, 0.6)
    G.rod(None, (-1.9, r.WY - 2.2, r.H - 0.05), (0.2, r.WY - 2.2, r.H - 0.05), 0.015, fm, 'curtain_track', seg=6)
    for k in range(6):
        G.box(None, 'privacy_curtain', (0.12, 0.03 if k % 2 else 0.015, 1.9), MT.stripes('#9fc4b8', '#e2e8e0', freq=6.0, axis='X', name='hosp_curtain'),
              (-1.9 + k * 0.1, r.WY - 2.2 + (0.012 if k % 2 else 0), 1.68), bevel=0.005)
    r.board('right', 1.2, 1.5, w=0.8, h=0.55, kind='white', seed=4)
    r.clock('right', 1.2, 2.15, r=0.13, rim='#9a8a6a', hour=2, minute=15)
    r.switch('right', -1.0, 1.15)
    cam = ((0.8, -2.6, 1.5), (-0.3, 0.6, 1.05), 24)
    return dict(L=_L(r, cam[0], sun_el=24), cam=cam, focus=(-0.6, 0.0, 0.9), fstop=5.0)


# ------------------------------------------------------------------ school furniture
def _school_desk(name, loc, rot=0, top='#c9a06a', chair='#2f6b9a', small=False):
    s = 0.75 if small else 1.0
    R = G.root(name, loc, rot)
    G.box(R, 'desk_top', (0.6 * s, 0.45 * s, 0.03), wood(top, 2), (0, 0, 0.7 * s), bevel=0.004)
    G.box(R, 'desk_box', (0.56 * s, 0.4 * s, 0.1), MT.metal('#7a8a8a', 0.5), (0, 0.0, 0.62 * s), bevel=0.004)
    for sx in (-1, 1):
        G.rod(R, (sx * 0.26 * s, 0, 0), (sx * 0.26 * s, 0, 0.6 * s), 0.015, MT.metal('#7a8a8a', 0.5), 'desk_leg', seg=8)
        G.box(R, 'desk_foot', (0.04, 0.4 * s, 0.02), MT.metal('#7a8a8a', 0.5), (sx * 0.26 * s, 0, 0.01))
    C = G.root(name + '_chair', (0, -0.42 * s, 0)); C.parent = R
    G.box(C, 'chair_seat', (0.4 * s, 0.38 * s, 0.03), m(chair, 0.55), (0, 0, 0.42 * s), bevel=0.01)
    G.box(C, 'chair_back', (0.4 * s, 0.03, 0.25 * s), m(chair, 0.55), (0, -0.18 * s, 0.65 * s), bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.rod(C, (sx * 0.17 * s, sy * 0.16 * s, 0), (sx * 0.17 * s, sy * 0.16 * s, 0.42 * s), 0.012, MT.metal('#7a8a8a', 0.5), 'chair_leg', seg=6)
    return R


# ============================================================ 44. school classroom
def build_classroom(variant='day'):
    """rows of desks with notebooks + pencils, green chalkboard with an alphabet strip above, teacher's desk with an
    apple + globe, big windows with plants, cubbies, a reading corner rug, flag, clock, artwork on a line."""
    r = rk.Room('classroom', W=5.2, D=6.0, H=2.9, WY=2.0, wall=TX.plaster('#e6cf9a', amount=0.07), floor=rk.floor_wood('#b07a46', '#8a5a34', board=0.1))
    for u in (-1.6, 0.0, 1.6):
        r.window('left', u, 1.55, w=1.1, h=1.3, view='garden' if variant == 'day' else 'golden', panes=(2, 2), seed=44 + int(u))
    r.build()
    r.wainscot('#3f6b62', h=0.9, kind='flat', walls=('back', 'right'))
    r.baseboard(); r.crown()
    r.board('back', 0.2, 1.55, w=2.6, h=1.0, kind='chalk', seed=9)
    G.text(r.F['back'], 'Hello!', 0.16, m('#efe6dc', 0.9), (-0.6, -0.03, 1.8), font='C:/Windows/Fonts/segoepr.ttf', extrude=0.0)
    for k, ch in enumerate('ABCDEFGHIJKL'):
        G.box(r.F['back'], 'abc_card', (0.18, 0.005, 0.22), m(('#c4322a', '#2f6b9a', '#e9c46a', '#3f7a46')[k % 4], 0.7), (-2.2 + k * 0.4, -0.004, 2.45))
        G.text(r.F['back'], ch, 0.12, m('#fbf8f1', 0.6), (-2.2 + k * 0.4, -0.008, 2.43))
    r.clock('back', 2.1, 2.05, r=0.15, rim='#2b2522', hour=10, minute=15)
    G.tube(None, [tuple(p) for p in G.sag(Vector((r.x1 - 0.05, 1.2, 2.2)), Vector((r.x1 - 0.05, -2.5, 2.2)), 10, 0.1)], 0.003, m('#efe6d2'), 'art_line')
    for k in range(5):
        img = TX.kid_drawing(70 + k)
        G.plane(None, 'art', 0.24, 0.32, MT.image_mat('art_%d' % k, img, img.shape[1], img.shape[0], 0.9, alpha=False), (r.x1 - 0.06, 0.9 - k * 0.7, 1.97), rot=(0, 0, math.radians(-90)))
    td = G.root('teacher_desk', (1.4, 1.1, 0), 180)
    G.box(td, 'td_top', (1.3, 0.65, 0.04), wood('#7a4a2a', 3), (0, 0, 0.74), bevel=0.006)
    G.box(td, 'td_body', (1.25, 0.6, 0.7), wood('#6a4024', 3), (0, 0, 0.36), bevel=0.006)
    P3.apple('apple', (1.2, 1.05, 0.76), 0, None)
    gl = G.root('globe', (1.75, 1.15, 0.76))
    G.cyl(gl, 'globe_base', 0.07, 0.03, wood('#5a361e'), (0, 0, 0), seg=14)
    G.ball(gl, 'globe', 0.13, MT.image_mat('globe_map', rk.poster_image('map', 2), 192, 264, 0.8, alpha=False), (0, 0, 0.2), seg=20, rings=12)
    rk.stack_books('td_books', (1.0, 1.2, 0.76), n=3, seed=12)
    for row in range(3):
        for col in range(3):
            x = -1.5 + col * 1.05; y = 0.2 - row * 1.15
            _school_desk('desk%d%d' % (row, col), (x, y, 0), 0, chair=('#2f6b9a', '#c4322a', '#3f7a46')[(row + col) % 3])
            P2.paper2(None, x, y, 0.716, rot=0.2 * (col - 1))
            G.rod(None, (x + 0.12, y - 0.08, 0.72), (x + 0.22, y + 0.02, 0.72), 0.005, m('#e9c46a'), 'pencil', seg=6)
    bc = rk.bookcase('cubbies', w=1.6, h=1.0, shelves=2, seed=44, wood_='#c9a06a', extras=False); r.place('right', bc, -1.2, 0.17)
    for k in range(6):
        G.box(None, 'cubby_bin', (0.22, 0.24, 0.18), m(('#c4322a', '#2f6b9a', '#e9c46a')[k % 3], 0.6), tuple(r.world('right', -1.85 + k * 0.26, 0.18, 0.12 + (k % 2) * 0.45) + Vector((0, 0, 0.09))), bevel=0.01)
    for u in (-1.6, 0.0, 1.6):
        rk.plant('sill_plant', tuple(r.world('left', u + 0.3, 0.08, 0.86)), size=0.35, pot='#c4532f', seed=int(u * 10) % 7)
    for k in range(3):
        G.box(None, 'ceiling_panel', (0.6, 1.2, 0.02), MT.emission('#fff4e0', 1.1), (-0.5 + k * 1.2, 0.0, r.H - 0.02))
    cam = ((1.4, -3.4, 1.55), (-0.4, 1.2, 1.1), 24)
    return dict(L=_L(r, cam[0], sun_el=30 if variant == 'day' else 9), cam=cam, focus=(-0.4, 0.0, 0.8), fstop=6.0)


# ============================================================ 45. school hallway with lockers
def build_school_hall(variant='store'):
    """long school corridor: rows of teal + mustard lockers with vents and number plates on both walls, bulletin
    board, trophy case, exit sign, classroom doors with windows, glossy-free tile floor, ceiling panels."""
    r = rk.Room('school_hall', W=3.2, D=10.0, H=2.9, WY=6.0, wall=TX.plaster('#e6d2a8', amount=0.06), floor=rk.checker('#d9c4a0', '#b98a5a', 0.3))
    r.door('back', 0.0, w=1.2, h=2.2, colour='#3f6b62', glass=True, beyond='outside', panels=4)
    r.door('left', 2.5, w=0.9, h=2.1, colour='#c9a06a', glass=True, beyond='hall', beyond_col='#e6d6b4')
    r.build()
    r.baseboard(colour='#6a4a2a'); r.crown()
    for wall, sgn in (('left', 1), ('right', -1)):
        a, b = r.span(wall)
        n = 0
        u = a + 0.3
        while u < b - 0.3:
            if wall == 'left' and abs(u - 2.5) < 0.75:
                u += 0.38; continue
            if wall == 'right' and abs(u - (-1.0)) < 0.9:
                u += 0.38; continue
            col = '#3f7a72' if (n // 6) % 2 == 0 else '#d9a548'
            F = r.F[wall]
            G.box(F, 'locker', (0.36, 0.45, 1.8), m(col, 0.55), (u, -0.225, 0.95), bevel=0.006)
            for k in range(4):
                G.box(F, 'vent', (0.2, 0.005, 0.012), m('#2b2522', 0.6), (u, -0.452, 1.65 - k * 0.03))
            G.box(F, 'locker_handle', (0.03, 0.02, 0.1), MT.metal('#c7cacd', 0.35), (u + 0.12, -0.46, 1.0))
            G.box(F, 'locker_num', (0.07, 0.005, 0.04), MT.metal('#c9a45a', 0.35), (u, -0.452, 1.78))
            n += 1; u += 0.38
        G.box(r.F[wall], 'locker_base', (b - a, 0.46, 0.05), m('#2b2522', 0.7), ((a + b) / 2, -0.23, 0.025))
    r.board('right', -1.0, 1.5, w=1.3, h=0.8, kind='cork', notes=12, seed=7)
    G.text(r.F['right'], 'SPRING FAIR', 0.08, m('#c4322a', 0.6), (-1.0, -0.03, 2.0))
    ex = G.root('exit_sign', (0, r.WY - 0.15, 2.55))
    G.box(ex, 'exit_box', (0.5, 0.08, 0.2), m('#efe6d4', 0.5), (0, 0, 0), bevel=0.01)
    G.text(ex, 'EXIT', 0.12, MT.emission('#ff3a2a', 6.0), (0, -0.045, 0))
    for k in range(5):
        G.box(None, 'ceiling_panel', (0.6, 1.2, 0.02), MT.emission('#fff4e0', 1.1), (0, r.WY - 1.0 - k * 2.0, r.H - 0.02))
    P3.backpack('dropped_bag', (0.5, 0.5, 0), 30, None, col='#c4322a')
    P3.book('dropped_book', (0.3, 0.1, 0.01), 60, None, col='#2f6b9a', open_=False)
    cam = ((-0.4, -3.5, 1.5), (0.2, 6.0, 1.2), 24)
    return dict(L=_L(r, cam[0], panels=5, panel_w=85), cam=cam, focus=(0.0, 0.0, 1.0), fstop=6.0)


# ============================================================ 46. school cafeteria
def build_cafeteria(variant='store'):
    """lunchroom: long tables with attached benches, lunch trays with milk cartons + apples, serving counter with a
    sneeze guard and steam trays, menu board, big windows, mural stripes, trash + recycling bins."""
    r = rk.Room('cafeteria', W=6.0, D=7.0, H=3.2, WY=2.6, wall=TX.plaster('#e6cf9a', amount=0.06), floor=rk.checker('#efe4cc', '#c98a52', 0.35))
    for u in (-1.4, 0.4, 2.2):
        r.window('left', u, 1.8, w=1.4, h=1.6, view='garden' if variant != 'night' else 'garden', panes=(2, 2), seed=46 + int(u))
    r.build()
    G.box(r.F['back'], 'mural_r', (6.2, 0.01, 0.2), m('#c4322a', 0.6), (0, -0.005, 1.4)); G.box(r.F['back'], 'mural_y', (6.2, 0.01, 0.2), m('#e9c46a', 0.6), (0, -0.005, 1.6))
    G.box(r.F['back'], 'mural_b', (6.2, 0.01, 0.2), m('#2f6b9a', 0.6), (0, -0.005, 1.8))
    r.baseboard(colour='#6a4a2a')
    G.box(r.F['back'], 'serve_counter', (3.6, 0.7, 0.9), MT.metal('#b9bcc0', 0.5), (0.8, -0.6, 0.45), bevel=0.01)
    G.box(r.F['back'], 'sneeze_guard', (3.5, 0.02, 0.4), m('#e6ecee', 0.2), (0.8, -0.85, 1.25), rot=(math.radians(15), 0, 0))
    for k in range(5):
        G.box(r.F['back'], 'steam_tray', (0.55, 0.4, 0.05), MT.metal('#9a9ea2', 0.4), (-0.6 + k * 0.7, -0.6, 0.92))
        G.box(r.F['back'], 'food', (0.5, 0.35, 0.03), m(('#e9c46a', '#c4532f', '#7aa64e', '#d9a35a', '#f2ead8')[k], 0.8), (-0.6 + k * 0.7, -0.6, 0.95))
    G.box(r.F['back'], 'menu_board', (1.4, 0.04, 0.8), m('#2b2522', 0.8), (0.8, -0.03, 2.45), bevel=0.01)
    G.text(r.F['back'], 'TODAY: PIZZA', 0.12, m('#f6e7c8', 0.6), (0.8, -0.06, 2.6))
    G.text(r.F['back'], 'apple  milk', 0.09, m('#e9c46a', 0.6), (0.8, -0.06, 2.35), font='C:/Windows/Fonts/segoepr.ttf', extrude=0.0)
    r.clock('back', -2.1, 2.5, r=0.17, rim='#2b2522', hour=12, minute=5)
    for t, (x, y) in enumerate(((-1.3, 0.2), (1.2, 0.2), (-1.3, -2.0), (1.2, -2.0))):
        tb = G.root('lunch_table%d' % t, (x, y, 0))
        G.box(tb, 'table_top', (2.2, 0.75, 0.04), m('#9fc4cf', 0.5), (0, 0, 0.72), bevel=0.008)
        for s in (-1, 1):
            G.box(tb, 'bench', (2.2, 0.3, 0.04), m('#c4532f', 0.5), (0, s * 0.62, 0.44), bevel=0.006)
            G.box(tb, 'frame', (0.06, 1.5, 0.04), MT.metal('#7a8a8a', 0.5), (s * 0.9, 0, 0.3))
        for sx in (-0.9, 0.9):
            G.rod(tb, (sx, 0, 0.72), (sx, 0, 0), 0.03, MT.metal('#7a8a8a', 0.5), 'table_leg', seg=8)
        for k in range(3):
            px = -0.7 + k * 0.7
            G.box(tb, 'tray', (0.4, 0.3, 0.02), m(('#c4322a', '#2f6b9a', '#3f7a46')[(k + t) % 3], 0.5), (px, -0.17, 0.75), bevel=0.006)
            G.box(tb, 'milk', (0.06, 0.06, 0.1), m('#fbf8f1', 0.6), (px + 0.12, -0.12, 0.81), bevel=0.004)
            G.box(tb, 'milk_band', (0.061, 0.061, 0.03), m('#2f6b9a', 0.6), (px + 0.12, -0.12, 0.81))
            G.ball(tb, 'apple', 0.035, m('#c9342f', 0.6), (px - 0.12, -0.2, 0.795), seg=10, rings=6)
            G.box(tb, 'pizza', (0.14, 0.12, 0.015), m('#e9b25a', 0.7), (px, -0.2, 0.775), rot=(0, 0, 0.5))
    for k, (c, lab) in enumerate((('#3f6b62', 'TRASH'), ('#2f6b9a', 'RECYCLE'))):
        G.cyl(None, 'bin', 0.28, 0.9, m(c, 0.6), (2.5, -0.6 + k * 0.7, 0), seg=16)
    for k in range(4):
        G.box(None, 'ceiling_panel', (0.6, 1.2, 0.02), MT.emission('#fff4e0', 1.1), (-1.2 + (k % 2) * 2.4, 0.8 - (k // 2) * 2.4, r.H - 0.02))
    cam = ((2.0, -4.6, 1.6), (-0.4, 1.5, 1.05), 24)
    return dict(L=_L(r, cam[0], panels=4, panel_w=130, sun_el=35), cam=cam, focus=(0.0, 0.0, 0.8), fstop=6.0)


# ============================================================ 47. kindergarten room
def build_kindergarten(variant='day'):
    """kindergarten: small round tables with tiny chairs, crayons + paper, a colourful carpet with squares, cubbies
    with name tags + backpacks, an easel, alphabet + weather boards, toy shelves, a reading tent, big sunny windows."""
    r = rk.Room('kinder', W=4.8, D=5.0, H=2.7, WY=1.8, wall=TX.plaster('#e9c88e', amount=0.07), floor=rk.floor_wood('#c08a52', '#9a6a3a', board=0.12))
    for u in (-1.2, 0.6):
        r.window('left', u, 1.45, w=1.2, h=1.2, view='garden' if variant == 'day' else 'golden', panes=(2, 2), seed=47 + int(u))
    r.build()
    r.wainscot('#9fc4b8', h=0.8, kind='bead', walls=('back', 'right'))
    r.baseboard(); r.crown()
    for k in range(9):
        for j in range(4):
            G.box(None, 'carpet_sq', (0.42, 0.42, 0.012), MT.weave(('#c4322a', '#2f6b9a', '#e9c46a', '#3f7a46', '#7a3b52')[(k + j) % 5], 140.0), (-0.6 + k * 0.44, -1.4 + j * 0.44, 0.006))
    for t, (x, y) in enumerate(((-0.9, 0.5), (0.6, 0.4))):
        tb = G.root('kid_table%d' % t, (x, y, 0))
        G.cyl(tb, 'kt_top', 0.5, 0.03, m(('#e9c46a', '#9fd0bc')[t], 0.6), (0, 0, 0.52), seg=28)
        G.cyl(tb, 'kt_post', 0.04, 0.5, MT.metal('#9a9ea2'), (0, 0, 0.02), seg=10)
        G.cyl(tb, 'kt_foot', 0.25, 0.02, MT.metal('#9a9ea2'), (0, 0, 0), seg=16)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            ch = G.root('kid_chair', (x + math.cos(a) * 0.65, y + math.sin(a) * 0.65, 0), math.degrees(a) + 90)
            G.box(ch, 'kc_seat', (0.3, 0.28, 0.025), m(('#c4322a', '#2f6b9a', '#3f7a46', '#e9c46a')[k], 0.55), (0, 0, 0.3), bevel=0.01)
            G.box(ch, 'kc_back', (0.3, 0.025, 0.2), m(('#c4322a', '#2f6b9a', '#3f7a46', '#e9c46a')[k], 0.55), (0, 0.13, 0.45), bevel=0.01)
            for sx in (-0.12, 0.12):
                for sy in (-0.11, 0.11):
                    G.rod(ch, (sx, sy, 0), (sx, sy, 0.3), 0.012, MT.metal('#9a9ea2'), 'kc_leg', seg=6)
        P2.crayon_box2(None, x - 0.1, y + 0.05, 0.535, rot=0.3)
        P2.paper2(None, x + 0.15, y - 0.1, 0.536, rot=-0.3)
        for k in range(5):
            G.rod(None, (x - 0.2 + k * 0.04, y - 0.25, 0.54), (x - 0.15 + k * 0.04, y - 0.15, 0.54), 0.007, m(('#c4322a', '#2f6b9a', '#e9c46a', '#3f7a46', '#7a3b52')[k]), 'crayon', seg=6)
    cb = r.F['back']
    for k in range(6):
        u = -1.9 + k * 0.42
        G.box(cb, 'cubby', (0.4, 0.35, 0.5), wood('#c9a06a', k), (u, -0.175, 0.95), bevel=0.004)
        G.box(cb, 'cubby_in', (0.34, 0.3, 0.44), m('#8a6a42', 0.8), (u, -0.2, 0.95))
        G.box(cb, 'name_tag', (0.2, 0.005, 0.06), m(('#f2b6c4', '#9fd0e8', '#f6e27a')[k % 3], 0.7), (u, -0.353, 0.66))
        if k % 2 == 0:
            P3.backpack('cubby_bag%d' % k, tuple(r.world('back', u, 0.15, 0.72)), 0, None, col=('#c4322a', '#2f6b9a', '#3f7a46')[k // 2])
    G.box(cb, 'cubby_shelf', (2.6, 0.35, 0.03), wood('#c9a06a', 9), (-0.85, -0.175, 0.7))
    for k, ch in enumerate('ABCDEFGHIJ'):
        G.box(cb, 'abc_card', (0.2, 0.005, 0.24), m(('#c4322a', '#2f6b9a', '#e9c46a', '#3f7a46', '#7a3b52')[k % 5], 0.7), (-2.0 + k * 0.45, -0.004, 2.3))
        G.text(cb, ch, 0.14, m('#fbf8f1', 0.6), (-2.0 + k * 0.45, -0.008, 2.28))
    r.poster('back', 1.2, 1.6, w=0.55, h=0.6, kind='rainbow', seed=9)
    r.board('right', 0.5, 1.5, w=1.0, h=0.7, kind='cork', notes=10, seed=11)
    eas = G.root('easel', (1.6, 0.9, 0), -30)
    for sx in (-0.25, 0.25):
        G.rod(eas, (sx, 0, 0), (sx * 0.6, 0.1, 1.3), 0.02, wood('#c9a06a'), 'easel_leg', seg=6)
    G.rod(eas, (0, 0.3, 0), (0, 0.1, 1.3), 0.02, wood('#c9a06a'), 'easel_back', seg=6)
    img = TX.kid_drawing(99)
    G.plane(eas, 'easel_paper', 0.55, 0.7, MT.image_mat('easel_art', img, img.shape[1], img.shape[0], 0.9, alpha=False), (0, 0.04, 0.95), rot=(math.radians(-6), 0, 0))
    G.box(eas, 'easel_tray', (0.6, 0.08, 0.03), wood('#c9a06a'), (0, -0.02, 0.58))
    bc = rk.bookcase('toy_shelf', w=1.2, h=1.0, shelves=2, seed=47, wood_='#efe4cc', extras=False); r.place('right', bc, -1.2, 0.17)
    rk.toys('toys', tuple(r.world('right', -1.2, 0.25, 1.0)), -90, which=('bear', 'duck', 'ball'))
    rk.toys('floor_toys', (0.4, -1.2, 0.012), 10, which=('blocks', 'truck'))
    r.clock('back', 1.85, 2.2, r=0.13, rim='#c4322a', hour=9, minute=0)
    cam = ((1.3, -3.6, 1.45), (-0.4, 1.2, 0.95), 24)
    return dict(L=_L(r, cam[0], sun_el=28 if variant == 'day' else 9), cam=cam, focus=(-0.2, 0.3, 0.6), fstop=6.0)


# ============================================================ 48. ice cream parlour (long room, one-point view)
def build_ice_cream(variant='day'):
    """long pastel parlour, our own layout: one-point view down the room. On the right, a 6 m dipping case of 24
    tubs under three menu boards with a cone shelf behind; on the left, three mint booths under street windows;
    a glowing neon SCOOPS sign with a giant cone on the far wall; two ceiling fans, pendants in rhythm on both sides,
    bunting down both walls, pink + cream checker floor. Warm pendants vs cool window light."""
    golden = variant != 'day'
    r = rk.Room('icecream', W=6.2, D=11.0, H=3.3, WY=5.0, wall=MT.wallpaper('#f2dcc0', '#9fd0bc', 'stripes', freq=5.0, name='ic_stripes'),
                floor=rk.checker('#f2b6c4', '#fbf8f1', 0.4), ceiling='#fbf2e6')
    booth_y = (-2.8, -0.1, 2.6)
    for k, y in enumerate(booth_y):
        r.window('left', y, 1.75, w=1.7, h=1.3, view='golden' if golden else 'street', panes=(2, 1), seed=70 + k, sill_props=False)
    r.build()
    r.wainscot('#f2b6c4', h=0.95, kind='bead')
    r.baseboard(); r.crown()
    # the long dipping case on the right (front faces the aisle, -X)
    case = G.root('freezer_case', (2.35, 0.9, 0), -90)
    G.box(case, 'case_body', (6.0, 0.8, 0.9), m('#fbf8f1', 0.5), (0, 0, 0.45), bevel=0.02)
    G.box(case, 'case_front', (6.0, 0.02, 0.62), m('#9fd0bc', 0.5), (0, -0.41, 0.37))
    G.box(case, 'case_kick', (6.0, 0.03, 0.13), m('#f2b6c4', 0.5), (0, -0.405, 0.065))
    for k in range(12):
        G.box(case, 'front_dot', (0.16, 0.01, 0.16), m(('#f2b6c4', '#f6c453', '#fbf8f1')[k % 3], 0.5), (-2.75 + k * 0.5, -0.425, 0.42), bevel=0.06, seg=3)
    for sx in (-3.0, -1.5, 0.0, 1.5, 3.0):
        G.rod(case, (sx, -0.39, 0.9), (sx, -0.05, 1.28), 0.012, MT.metal('#c7cacd', 0.35), 'case_post', seg=8)
    G.rod(case, (-3.0, -0.05, 1.28), (3.0, -0.05, 1.28), 0.012, MT.metal('#c7cacd', 0.35), 'case_rail', seg=8)
    G.box(case, 'case_light', (5.9, 0.05, 0.02), MT.emission('#fff4e0', 3.0), (0, 0.15, 1.31))
    flav = ('#f2b6c4', '#6a3a2a', '#fbf2d8', '#9fd07a', '#e9573f', '#f6e27a', '#c9a0e0', '#8ad0e8', '#d9a35a', '#f29a76', '#e0e8b0', '#b0e0c8')
    for k in range(24):
        x = -2.76 + (k % 12) * 0.5; y = -0.12 + (k // 12) * 0.32
        G.box(case, 'tub', (0.46, 0.29, 0.06), MT.metal('#b9bcc0', 0.45), (x, y, 0.9))
        G.box(case, 'flavour', (0.43, 0.26, 0.055), m(flav[(k * 5) % 12], 0.85), (x, y, 0.93), bevel=0.025)
        G.ball(case, 'scoop_top', 0.07, m(flav[(k * 5) % 12], 0.85), (x + 0.08, y, 0.95), scale=(1.2, 1, 0.55), seg=10, rings=6)
    G.box(case, 'counter_end', (0.9, 0.8, 1.0), m('#9fd0bc', 0.5), (-3.45, 0, 0.5), bevel=0.02)
    reg = G.root('ic_register', (0, 0, 0)); reg.parent = case; reg.location = (-3.45, 0.05, 1.0)
    G.box(reg, 'reg_body', (0.32, 0.26, 0.14), m('#2f6b6b', 0.6), (0, 0, 0.07), bevel=0.02)
    G.box(reg, 'reg_screen', (0.2, 0.03, 0.12), m('#2b2522', 0.6), (0, 0.06, 0.22), rot=(math.radians(-15), 0, 0), bevel=0.01)
    G.box(reg, 'reg_glow', (0.16, 0.005, 0.08), MT.emission('#b8e0d0', 1.5), (0, 0.04, 0.22), rot=(math.radians(-15), 0, 0))
    G.cyl(case, 'tip_jar', 0.06, 0.15, m('#d9e6e8', 0.4), (-3.15, -0.25, 1.0), seg=14)
    for k in range(6):
        G.cyl(case, 'cone', 0.035, 0.12, m('#d9a35a', 0.8), (2.7, 0.2, 1.28 + k * 0.03), r2=0.003, seg=12)
    # back shelf on the right wall: cone jars + sprinkles; menu boards above
    Fr = r.F['right']
    G.box(Fr, 'back_shelf', (6.0, 0.25, 0.04), wood('#c9a06a', 4), (-0.9, -0.125, 1.55), bevel=0.004)
    for k in range(10):
        rk.jar('shelf_jar%d' % k, tuple(r.world('right', -3.6 + k * 0.6, 0.13, 1.57)), col='#e6ecee', lid=('#e9573f', '#2f6b9a', '#f6c453', '#f2b6c4')[k % 4], h=0.16, r=0.06)
    for k, (u, title, lines) in enumerate(((-2.9, 'SCOOPS', ('ONE  2', 'TWO  3')), (-0.9, 'SUNDAES', ('FUDGE  5', 'BANANA  6')), (1.1, 'SHAKES', ('VANILLA  4', 'BERRY  4')))):
        G.box(Fr, 'menu_board', (1.5, 0.04, 0.8), m('#2f6b6b', 0.7), (u, -0.03, 2.35), bevel=0.01)
        G.text(Fr, title, 0.14, m('#f6c453', 0.6), (u, -0.055, 2.55))
        for j, ln in enumerate(lines):
            G.text(Fr, ln, 0.09, m('#fbf8f1', 0.6), (u, -0.055, 2.33 - j * 0.17))
    # far wall: neon SCOOPS + a giant cone, little window to the street, plants
    Fb = r.F['back']
    G.box(Fb, 'neon_panel', (2.0, 0.04, 0.8), m('#2f6b6b', 0.7), (-0.1, -0.03, 2.25), bevel=0.02)
    G.text(Fb, 'SCOOPS', 0.38, MT.emission('#ff7aa8', 6.0), (-0.1, -0.06, 2.1), font='C:/Windows/Fonts/arialbd.ttf')
    G.cyl(Fb, 'neon_cone', 0.16, 0.5, MT.emission('#f6c453', 5.0), (-1.45, -0.08, 1.95), r2=0.01, seg=12)
    G.ball(Fb, 'neon_scoop', 0.2, MT.emission('#9fe0c8', 5.0), (-1.45, -0.08, 2.48), seg=14, rings=8)
    G.point_light(Fb, 'neon_glow', (0.0, -0.6, 2.2), 30, (1.0, 0.55, 0.7), 0.4)
    gc = G.root('giant_cone', tuple(r.world('back', 1.35, 0.45, 0)))
    G.cyl(gc, 'gc_cone', 0.32, 1.3, MT.stripes('#d9a35a', '#c48a42', freq=14.0, axis='Z', name='waffle'), (0, 0, 0), r2=0.02, seg=20, rot=(math.pi, 0, 0))
    gc.location.z = 1.3
    for k, (c, z) in enumerate((('#f2b6c4', 0.18), ('#9fd07a', 0.48), ('#fbf2d8', 0.74))):
        G.ball(gc, 'gc_scoop', 0.34 - k * 0.04, m(c, 0.8), (0, 0, z), seg=18, rings=10)
    G.ball(gc, 'gc_cherry', 0.07, m('#c4322a', 0.6), (0, 0, 1.02), seg=12, rings=8)
    rk.plant('plant_far', (-2.6, 4.5, 0), size=1.4, pot='#9fd0bc', seed=4)
    # booths along the left windows
    for k, y in enumerate(booth_y):
        for s, ry in ((1, 0), (-1, 180)):
            b = P2.booth2('ic_booth%d_%d' % (k, s), (0, 0, 0), 0, None, colour='#9fd0bc', w=1.2)
            b.location = (-2.5, y + s * 0.62, 0); b.rotation_euler = (0, 0, math.radians(ry))
        P2.diner_table2('ic_btable%d' % k, (-2.5, y, 0), 0, None, w=1.0, d=0.62, top='#f2b6c4')
        P3.ice_cream('booth_sundae%d' % k, (-2.35, y + 0.08, 0.76), 0, None, scoop=('#9fd07a', '#c9a0e0', '#f6e27a')[k])
        G.box(None, 'napkins', (0.09, 0.06, 0.11), MT.metal('#c7cacd', 0.35), (-2.8, y, 0.81), bevel=0.01)
        P2.pendant2('booth_pendant%d' % k, (-2.5, y, r.H), 0, None, shade='#9fd0bc', drop=1.05, power=70 if golden else 45, on=True)
        P2.pendant2('case_pendant%d' % k, (1.9, y + 0.9, r.H), 0, None, shade='#f2b6c4', drop=1.05, power=70 if golden else 45, on=True)
    # one table in the aisle up front for depth
    tb = G.root('ic_table', (-0.6, -3.7, 0))
    G.cyl(tb, 'marble', 0.38, 0.03, MT.noisy('#f2efe8', '#d9d4cc', 6.0, 0.6, name='marble'), (0, 0, 0.74), seg=26)
    G.cyl(tb, 'ic_post', 0.035, 0.72, MT.metal('#c7cacd', 0.35), (0, 0, 0.02), seg=10)
    G.cyl(tb, 'ic_foot', 0.22, 0.02, MT.metal('#c7cacd', 0.35), (0, 0, 0), seg=16)
    P3.ice_cream('aisle_sundae', (-0.55, -3.7, 0.77), 0, None, scoop='#f2b6c4')
    for k in range(2):
        a = k * math.pi + 0.3
        ch = G.root('wire_chair', (-0.6 + math.cos(a) * 0.6, -3.7 + math.sin(a) * 0.6, 0), math.degrees(a) + 90)
        G.cyl(ch, 'wc_seat', 0.2, 0.03, m('#f2b6c4', 0.6), (0, 0, 0.45), seg=18)
        G.torus(ch, 'wc_back', 0.18, 0.008, MT.metal('#c7cacd', 0.35), (0, 0.18, 0.75), rot=(math.radians(90), 0, 0), seg=20, rseg=4)
        for k2 in range(4):
            a2 = k2 * math.pi / 2 + 0.78
            G.rod(ch, (math.cos(a2) * 0.15, math.sin(a2) * 0.15, 0.45), (math.cos(a2) * 0.18, math.sin(a2) * 0.18, 0), 0.008, MT.metal('#c7cacd', 0.35), 'wc_leg', seg=6)
    # ceiling fans + bunting down both walls
    for k, y in enumerate((-2.0, 2.0)):
        fan = G.root('ceiling_fan%d' % k, (-0.2, y, r.H))
        G.rod(fan, (0, 0, 0), (0, 0, -0.35), 0.015, m('#9fd0bc', 0.5), 'fan_rod', seg=8)
        G.cyl(fan, 'fan_motor', 0.13, 0.14, m('#9fd0bc', 0.5), (0, 0, -0.48), seg=18)
        G.ball(fan, 'fan_light', 0.09, MT.emission('#fff1d6', 1.2), (0, 0, -0.5), scale=(1, 1, 0.6), seg=14, rings=8)
        for j in range(4):
            G.box(fan, 'fan_blade', (0.62, 0.13, 0.015), wood('#c9a06a', 4), (math.cos(j * math.pi / 2 + k * 0.4) * 0.42, math.sin(j * math.pi / 2 + k * 0.4) * 0.42, -0.4),
                  rot=(math.radians(8), 0, j * math.pi / 2 + k * 0.4), bevel=0.01)
    bcols = ('#f2b6c4', '#9fd0bc', '#f6c453', '#fbf8f1', '#e9573f')
    rk.bunting(r.F['left'], (-6.0, -0.05, 3.05), (5.0, -0.05, 3.05), n=27, cols=bcols, droop=0.22)
    rk.bunting(r.F['right'], (-5.0, -0.05, 3.05), (6.0, -0.05, 3.05), n=27, cols=bcols, droop=0.22)
    rk.bunting(r.F['back'], (-3.1, -0.05, 3.05), (3.1, -0.05, 3.05), n=15, cols=bcols, droop=0.2)
    # one long window light instead of three (render time)
    G.area_light(None, 'window_cool', (r.x0 + 0.35, -0.1, 1.75), 240 if not golden else 120, 1.4,
                 (0.72, 0.83, 1.0) if not golden else (1.0, 0.68, 0.42), rot=(0, math.radians(-90), 0), sy=6.5)
    cam = ((0.05, -5.6, 1.55), (-0.15, 4.0, 1.5), 20)
    return dict(L=_L(r, cam[0], sun_el=22 if not golden else 9, fill_k=0.45, fill_col=(0.74, 0.84, 1.0)), cam=cam, focus=(0.0, -1.0, 1.0), fstop=6.0)


# ============================================================ 49. fair at golden hour
def build_fair(variant='dusk'):
    """county fair alley: striped food stalls with signs, ferris wheel behind, string lights zig-zagging over the
    path, balloons, hay bales, cotton candy, a ticket booth, trampled grass + dirt path, low gold sun."""
    night = variant == 'outnight'
    rk.ground(rk.lawn(False), 0, 6, w=60, d=60)
    G.box(None, 'dirt_path', (3.0, 30, 0.02), MT.noisy('#b98a5a', '#9a6a3e', 4.0, 0.95, name='dirt'), (0, 6, 0.0))
    stalls = (('#c4322a', 'POPCORN'), ('#2f6b9a', 'LEMONADE'), ('#3f7a46', 'TOSS'), ('#e9b21e', 'CORN DOGS'))
    for k, (c, txt) in enumerate(stalls):
        side = -1 if k % 2 == 0 else 1
        P2.fair_stall2('stall%d' % k, (side * 2.3, 1.0 + (k // 2) * 3.2, 0), 90 if side < 0 else -90, None, colour=c, sign=txt, lit=True)
    P2.ferris2('ferris', (1.5, 16.0, 0), 0, None, r=5.0, lit=True)
    for k in range(4):
        y = 0.5 + k * 1.6
        pts = [Vector(p) for p in G.sag(Vector((-2.1, y, 3.2)), Vector((2.1, y + 0.8, 3.2)), 12, 0.35)]
        G.tube(None, [tuple(p) for p in pts], 0.004, m('#2b2522'), 'wire')
        for j, p in enumerate(pts[1:-1]):
            G.ball(None, 'bulb', 0.035, MT.emission(('#ffd27a', '#ff9a6a', '#fff1c8')[j % 3], 9.0), (p.x, p.y, p.z - 0.04), seg=8, rings=6)
    for k in range(3):
        G.point_light(None, 'string_glow', (0, 1.0 + k * 2.0, 2.9), 50 if night else 15, (1.0, 0.7, 0.42), 0.8)
    for k, (x, y, c) in enumerate(((-1.0, -0.6, '#c4322a'), (-0.8, -0.7, '#2f6b9a'), (-0.9, -0.5, '#e9c46a'), (1.2, 3.8, '#f2b6c4'))):
        P2.balloon2('balloon%d' % k, (x, y, 0), 0, None, colour=c, h=2.0 + k * 0.1)
    for k, (x, y) in enumerate(((1.6, -0.3), (-1.7, 4.6))):
        G.box(None, 'hay', (0.9, 0.5, 0.45), MT.stripes('#d9b25a', '#c49a4a', freq=40.0, axis='Z', name='hay'), (x, y, 0.225), rot=(0, 0, 0.3 * k), bevel=0.02)
    P2.cotton_candy2('cotton_candy', (1.6, -0.3, 0.45), 0, None)
    tb = G.root('ticket_booth', (-1.6, 7.5, 0))
    G.box(tb, 'tb_body', (1.0, 1.0, 2.0), MT.stripes('#c4322a', '#fbf2d8', freq=8.0, axis='X', name='tb_stripes'), (0, 0, 1.0), bevel=0.02)
    G.box(tb, 'tb_roof', (1.2, 1.2, 0.15), m('#e9b21e', 0.6), (0, 0, 2.08), bevel=0.02)
    G.box(tb, 'tb_window', (0.6, 0.02, 0.5), MT.emission('#ffd9a0', 2.0), (0, -0.51, 1.3))
    G.text(tb, 'TICKETS', 0.12, m('#2b2522', 0.6), (0, -0.52, 1.75))
    for k, (x, y, hh) in enumerate(((-7, 12, 6), (8, 10, 6.5), (-4, 20, 7), (6, 22, 6))):
        rk.tree('fair_tree%d' % k, (x, y, 0), 0, None, h=hh, leaf='#5a7a3a')
    cam = ((0.6, -3.4, 1.55), (0.1, 6.0, 2.3), 24)
    return dict(L=_Lout(cam[0], c=(0, 3, 1.5), size=(8, 12, 5), sun_az=180, sun_el=7 if not night else 30, sun_k=3.6), cam=cam, focus=(0.0, 1.5, 1.2), fstop=7.0)


# ============================================================ 50. train station platform (saying goodbye)
def build_station(variant='day'):
    """country station platform: canopy on iron columns with a hanging clock, yellow safety line, a green + cream
    carriage waiting with lit windows, wooden benches, a lamp post, timetable board, suitcase + bags, flower tubs."""
    golden = variant == 'golden'
    G.box(None, 'platform', (5.0, 30, 0.9), P2.concrete('#c9bfae'), (0.6, 4, 0.45))
    G.box(None, 'platform_edge', (0.3, 30, 0.02), m('#efe4cc', 0.7), (-1.75, 4, 0.91))
    G.box(None, 'safety_line', (0.12, 30, 0.004), m('#e9c46a', 0.7), (-1.45, 4, 0.902))
    G.box(None, 'trackbed', (6, 40, 0.1), MT.noisy('#7a7068', '#5e564e', 8.0, 0.95, name='ballast'), (-4.5, 6, 0.05))
    for x in (-3.6, -5.0):
        G.box(None, 'rail', (0.07, 40, 0.12), MT.metal('#8a8a88', 0.5), (x, 6, 0.16))
    for k in range(40):
        G.box(None, 'sleeper', (2.0, 0.22, 0.08), wood('#5a4030', k % 5), (-4.3, -12 + k, 0.1))
    car = G.root('carriage', (-4.3, 6.0, 0.25))
    G.box(car, 'car_body', (2.8, 14.0, 2.7), m('#2f5f3a', 0.55), (0, 0, 1.9), bevel=0.15, seg=2)
    G.box(car, 'car_band', (2.82, 14.02, 0.5), m('#efe4cc', 0.55), (0, 0, 2.5))
    for k in range(9):
        G.box(car, 'car_window', (2.84, 0.9, 0.6), MT.emission('#ffd9a0', 1.5 if not golden else 2.2), (0, -6.0 + k * 1.5, 2.55), bevel=0.04)
    G.box(car, 'car_roof', (2.6, 14.0, 0.3), m('#4a4a48', 0.7), (0, 0, 3.35), bevel=0.12)
    G.box(car, 'car_door', (2.84, 0.8, 1.9), m('#24482e', 0.55), (0, -6.6, 1.55), bevel=0.02)
    for sy in (-5.5, 5.5):
        G.box(car, 'bogie', (2.2, 2.4, 0.4), m('#2b2522', 0.7), (0, sy, 0.3))
    for k in range(4):
        y = -1.0 + k * 3.0
        G.rod(None, (0.6, y, 0.9), (0.6, y, 4.0), 0.07, m('#2f4f3a', 0.5), 'column', seg=12)
        G.box(None, 'bracket', (1.6, 0.08, 0.08), m('#2f4f3a', 0.5), (0.6, y, 3.9), bevel=0.01)
    G.box(None, 'canopy', (4.6, 13.0, 0.12), m('#efe4cc', 0.6), (0.9, 3.5, 4.1), rot=(0, math.radians(-6), 0), bevel=0.02)
    G.box(None, 'canopy_valance', (0.04, 13.0, 0.35), MT.stripes('#efe4cc', '#2f5f3a', freq=8.0, axis='Y', name='valance'), (-1.4, 3.5, 3.95))
    ck = G.root('station_clock', (0.6, 2.0, 3.4))
    G.rod(ck, (0, 0, 0.5), (0, 0, 0.25), 0.02, m('#2f4f3a', 0.5), 'clock_rod', seg=6)
    for s in (-1, 1):
        G.cyl(ck, 'clock_face', 0.25, 0.04, m('#fbf8f1', 0.6), (0, s * 0.03, 0), rot=(math.radians(90), 0, 0), seg=28)
        G.torus(ck, 'clock_rim', 0.25, 0.025, m('#2f4f3a', 0.5), (0, s * 0.05, 0), rot=(math.radians(90), 0, 0), seg=28, rseg=6)
    G.box(ck, 'hand_h', (0.02, 0.005, 0.13), m('#2b2522'), (0.04, -0.06, 0.05), rot=(0, -0.8, 0)); G.box(ck, 'hand_m', (0.015, 0.005, 0.2), m('#2b2522'), (0, -0.06, 0.09))
    for k, y in enumerate((-0.2, 4.5)):
        rk.park_bench('bench%d' % k, (1.6, y, 0.9), 90, col='#2f4f3a')
    P2.streetlight2('lamp', (2.6, 6.0, 0.9), 180, None, on=golden, power=120)
    tt = G.root('timetable', (2.9, 1.0, 0.9), -90)
    G.box(tt, 'tt_board', (1.2, 0.06, 0.9), m('#2b2522', 0.6), (0, 0, 1.4), bevel=0.01)
    for k in range(5):
        G.box(tt, 'tt_line', (0.9, 0.005, 0.05), m('#f6e7c8', 0.7), (0, -0.035, 1.7 - k * 0.13))
    G.rod(tt, (-0.5, 0, 0), (-0.5, 0, 1.0), 0.03, m('#2f4f3a'), 'tt_leg', seg=6); G.rod(tt, (0.5, 0, 0), (0.5, 0, 1.0), 0.03, m('#2f4f3a'), 'tt_leg', seg=6)
    sc = G.root('suitcase', (-0.4, 0.6, 0.9), 20)
    G.box(sc, 'case', (0.5, 0.22, 0.65), m('#7a2e2a', 0.6), (0, 0, 0.33), bevel=0.03)
    G.box(sc, 'case_handle', (0.16, 0.03, 0.04), m('#2b2522'), (0, 0, 0.68))
    for sx in (-0.18, 0.18):
        G.box(sc, 'case_strap', (0.04, 0.23, 0.66), m('#c9a06a'), (sx, 0, 0.33))
    P3.backpack('station_bag', (0.0, 0.3, 0.9), -30, None, col='#2f6b9a')
    for k, y in enumerate((2.5, 7.5)):
        G.cyl(None, 'tub', 0.3, 0.45, wood('#7a4a2a', k), (2.4, y, 0.9), seg=16)
        rk.bush('tub_flowers%d' % k, (2.4, y, 1.25), r=0.3, flowers=('#e9573f', '#f6c453', '#f2b6c4'), seed=k)
    G.box(None, 'station_sign', (0.06, 1.6, 0.35), m('#2f5f3a', 0.6), (2.95, 3.5, 3.1), bevel=0.01)
    G.text(None, 'MAYBEVILLE', 0.17, m('#efe4cc', 0.6), (2.91, 3.5, 3.1), rot=(math.radians(90), 0, math.radians(-90)))
    # Dec 9: brick station house with warm-lit windows behind the platform, luggage trolley, pigeons, platform sign
    brick = MT.stripes('#a8573f', '#93482f', freq=13.0, axis='Z', name='station_brick')
    G.box(None, 'st_house', (3.4, 8.0, 3.6), brick, (4.8, 9.0, 1.8))
    G.box(None, 'st_house_roof', (4.0, 8.8, 0.3), m('#4a4a48', 0.7), (4.8, 9.0, 3.75), bevel=0.04)
    G.box(None, 'st_house_trim', (0.08, 8.0, 0.16), m('#efe4cc', 0.6), (3.08, 9.0, 3.5), bevel=0.005)
    warm = MT.emission('#ffcf8a', 2.4 if golden else 1.4)
    for k, y in enumerate((6.4, 8.0, 11.6)):
        G.box(None, 'st_window', (0.04, 0.9, 1.15), warm, (3.08, y, 2.05))
        G.box(None, 'st_window_trim', (0.06, 1.05, 1.3), m('#efe4cc', 0.6), (3.1, y, 2.05), bevel=0.005)
        G.box(None, 'st_muntin', (0.05, 0.05, 1.15), m('#efe4cc', 0.6), (3.06, y, 2.05))
        G.point_light(None, 'st_window_glow', (2.6, y, 2.0), 60 if golden else 25, (1.0, 0.72, 0.42), 0.4)
    for k, x in enumerate((3.75, 5.0)):
        G.box(None, 'st_end_window', (0.9, 0.04, 1.15), warm, (x, 4.98, 2.05))
        G.box(None, 'st_end_trim', (1.05, 0.06, 1.3), m('#efe4cc', 0.6), (x, 5.0, 2.05), bevel=0.005)
        G.box(None, 'st_end_muntin', (0.05, 0.05, 1.15), m('#efe4cc', 0.6), (x, 4.96, 2.05))
        G.point_light(None, 'st_end_glow', (x, 4.4, 2.0), 60 if golden else 25, (1.0, 0.72, 0.42), 0.4)
    G.box(None, 'st_door', (0.06, 1.0, 2.1), m('#2f5f3a', 0.6), (3.08, 9.8, 1.95), bevel=0.01)
    G.box(None, 'st_door_glass', (0.07, 0.5, 0.6), warm, (3.07, 9.8, 2.45))
    G.box(None, 'st_ticket_sign', (0.06, 1.2, 0.3), m('#2f5f3a', 0.6), (3.05, 9.8, 3.2), bevel=0.01)
    G.text(None, 'TICKETS', 0.13, m('#efe4cc', 0.6), (3.01, 9.8, 3.15), rot=(math.radians(90), 0, math.radians(-90)))
    tr = G.root('trolley', (1.5, 1.8, 0.9), 12)
    G.box(tr, 'tr_deck', (0.6, 1.0, 0.05), m('#2f5f3a', 0.55), (0, 0, 0.25), bevel=0.01)
    for sx in (-0.3, 0.3):
        G.cyl(tr, 'tr_wheel', 0.12, 0.04, m('#2b2522', 0.7), (sx, -0.25, 0.12), rot=(0, math.radians(90), 0), seg=14)
        G.rod(tr, (sx, 0.45, 0.25), (sx * 0.9, 0.55, 1.05), 0.015, m('#2f5f3a', 0.55), 'tr_handle', seg=6)
    G.rod(tr, (-0.27, 0.55, 1.05), (0.27, 0.55, 1.05), 0.018, m('#2b2522', 0.6), 'tr_grip', seg=6)
    G.box(tr, 'trunk', (0.5, 0.75, 0.34), m('#7a4a2a', 0.6), (0, -0.05, 0.45), bevel=0.02)
    for sy in (-0.25, 0.15):
        G.box(tr, 'trunk_strap', (0.52, 0.05, 0.36), m('#c9a06a', 0.6), (0, sy, 0.45))
    G.box(tr, 'small_case', (0.42, 0.5, 0.22), m('#2f6b9a', 0.6), (0, -0.05, 0.73), bevel=0.02)
    G.cyl(tr, 'hat_box', 0.16, 0.16, MT.stripes('#f2b6c4', '#fbf8f1', freq=20.0, axis='Z', name='hatbox'), (0.02, -0.05, 0.84), seg=18)
    for k, (x, y, a) in enumerate(((0.15, 2.7, 20), (0.5, 3.15, -40), (-0.25, 3.5, 70))):
        pg = G.root('pigeon%d' % k, (x, y, 0.9), a)
        G.ball(pg, 'pg_body', 0.06, m('#8a8f96', 0.8), (0, 0, 0.07), scale=(0.9, 1.4, 0.9), seg=10, rings=6)
        G.ball(pg, 'pg_head', 0.035, m('#6a7078', 0.8), (0, 0.08, 0.13), seg=8, rings=6)
        G.box(pg, 'pg_beak', (0.01, 0.025, 0.01), m('#e9c46a', 0.7), (0, 0.115, 0.125))
    ps = G.root('platform_sign', (0.6, 5.2, 3.45))
    for sx in (-0.3, 0.3):
        G.rod(ps, (sx, 0, 0.2), (sx, 0, 0.55), 0.008, m('#2f4f3a', 0.5), 'ps_rod', seg=6)
    G.box(ps, 'ps_board', (0.9, 0.05, 0.32), m('#2f5f3a', 0.6), (0, 0, 0.05), bevel=0.01)
    G.text(ps, 'PLATFORM 1', 0.11, m('#efe4cc', 0.6), (0, -0.03, 0.01))
    for k, (x, y, hh) in enumerate(((8.5, 10, 6), (-9, 16, 7), (7, 20, 6.5))):
        rk.tree('st_tree%d' % k, (x, y, 0), 0, None, h=hh, leaf='#5a8a40')
    rk.ground(rk.lawn(False), 0, 6, w=60, d=60)
    cam = ((2.0, -4.4, 2.4), (-0.6, 6.0, 1.9), 21)
    return dict(L=_Lout(cam[0], c=(0, 3, 2.0), size=(8, 12, 5), sun_az=230, sun_el=35 if not golden else 8), cam=cam, focus=(0.0, 1.0, 1.5), fstop=7.0,
                preset='outdoor_golden' if golden else 'outdoor_sun')
