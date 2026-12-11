"""CITY (51+): a wide downtown avenue for one locked camera (video 010, Dec 10). Own layout, Round/reel look:
flat matte facades, many windows (one mesh per building, lit / dark faces), billboards + shop screens + a big video
wall at the end of the avenue, bus stop, cafe corner, crosswalk, streetlights, parked cars, towers far behind.
Avenue runs along +Y; road x -4.5..4.5; sidewalks to |x| 8 (top z 0.15); cross street y 41..49; video wall at y 49.9.
Screens are devices (root + '<name>_screen' plane) so stories switch them with screens.put_screen(..., f=)."""
import math, random
import bpy
from mathutils import Vector
import rk
from rk import m
import geo as G, mats as MT, props2 as P2

SW = 0.0                         # sidewalk top (flush: people stand at z 0 everywhere; the curb is a raised strip)
ROAD_X = 4.5
WALK_X = 8.0
WINDOWS = []                     # (face, centre, lit) of every window, filled by build_downtown (silhouettes etc.)


def _Lout(cam, c=(0, 1.5, 1.0), size=(8, 8, 4), **kw):
    d = dict(c=c, size=size, cam=cam, window=None, lamps=[])
    d.update(kw)
    return d


def _nosample(mt):
    try:
        mt.cycles.emission_sampling = 'NONE'          # glowing windows light nothing: no noise, no cost
    except Exception:
        pass
    return mt


def _win_mats(variant):
    lit_k = dict(sun=0.9, dusk=1.6, outnight=2.4).get(variant, 1.2)
    lit = [_nosample(MT.emission(h, lit_k, name='win_lit_%d' % k)) for k, h in enumerate(('#ffd59a', '#ffc27a', '#ffe6b8'))]
    dark = MT.solid('#8fb0cc' if variant == 'sun' else '#6a7690' if variant == 'dusk' else '#1c2333', 0.35, name='win_dark_' + variant)
    return lit, dark


def facade_windows(R, name, face, u0, u1, z0, z1, fixed, lit_frac, mats, seed=0, ww=1.1, wh=1.4, gap_u=1.9, gap_z=3.2, off=0.03):
    """ONE mesh of window quads on a facade. face 'x+'/'x-' (wall at x=fixed, facing +x/-x, u = y) or 'y-' (wall at
    y=fixed facing -y, u = x). Faces get material 0..2 = lit (warm variants) or 3 = dark."""
    rnd = random.Random(seed)
    vs, fs, mi = [], [], []
    nu = max(1, int((u1 - u0 - 0.6) / gap_u)); nz = max(1, int((z1 - z0) / gap_z))
    du = (u1 - u0) / nu
    for i in range(nu):
        uc = u0 + du * (i + 0.5)
        for j in range(nz):
            zc = z0 + gap_z * (j + 0.5)
            a, b = uc - ww / 2, uc + ww / 2; c, d = zc - wh / 2, zc + wh / 2
            if face == 'y-':
                q = [(a, fixed - off, c), (b, fixed - off, c), (b, fixed - off, d), (a, fixed - off, d)]
            elif face == 'x+':
                q = [(fixed + off, b, c), (fixed + off, a, c), (fixed + off, a, d), (fixed + off, b, d)]
            else:
                q = [(fixed - off, a, c), (fixed - off, b, c), (fixed - off, b, d), (fixed - off, a, d)]
            k = len(vs); vs += q; fs.append((k, k + 1, k + 2, k + 3))
            mi.append(rnd.randrange(3) if rnd.random() < lit_frac else 3)
            WINDOWS.append((face, Vector(((a + b) / 2, fixed, zc) if face == 'y-' else (fixed, (a + b) / 2, zc)), mi[-1] < 3, (R.name if R else '')))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    for mt in mats:
        me.materials.append(mt)
    for p, k in zip(me.polygons, mi):
        p.material_index = k
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.parent = R
    return ob


def building(R, name, x0, x1, y0, y1, h, col, faces, variant, lit_frac, seed=0, trim='#efe4cc', shop=None):
    """a block building: box body, roof cap, cornice, window grid on the street faces, optional ground-floor shop."""
    G.box(R, name, (x1 - x0, y1 - y0, h), MT.matte(col, 0.85), ((x0 + x1) / 2, (y0 + y1) / 2, h / 2))
    G.box(R, name + '_cap', (x1 - x0 + 0.3, y1 - y0 + 0.3, 0.45), MT.matte(trim, 0.8), ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.2))
    lit, dark = _win_mats(variant)
    mats = lit + [dark]
    z0 = 4.2 if shop else 1.0
    for fc in faces:
        if fc == 'x+':
            facade_windows(R, name + '_win', 'x+', y0 + 0.3, y1 - 0.3, z0, h - 0.8, x1, lit_frac, mats, seed)
        elif fc == 'x-':
            facade_windows(R, name + '_win', 'x-', y0 + 0.3, y1 - 0.3, z0, h - 0.8, x0, lit_frac, mats, seed)
        else:
            facade_windows(R, name + '_winf', 'y-', x0 + 0.3, x1 - 0.3, z0, h - 0.8, y0, lit_frac, mats, seed + 1)
    if shop:
        side = 1 if 'x-' in faces else -1                  # street side: x- face (right side) / x+ face (left side)
        xf = x0 if side == 1 else x1
        G.box(R, name + '_shopglass', (0.06, y1 - y0 - 1.0, 2.6), MT.solid('#2a3440' if variant != 'outnight' else '#ffcf8a', 0.3),
              (xf - side * 0.04, (y0 + y1) / 2, 1.5 + SW))
        G.box(R, name + '_awning', (1.3, y1 - y0 - 0.6, 0.12), MT.stripes(shop, '#f4efe2', freq=6.0, axis='Y', name='awn_' + shop.lstrip('#')),
              (xf - side * 0.65, (y0 + y1) / 2, 3.25 + SW), rot=(0, side * math.radians(-14), 0))
        G.box(R, name + '_band', (0.1, y1 - y0, 0.5), MT.matte(trim, 0.8), (xf - side * 0.05, (y0 + y1) / 2, 3.75 + SW))


def screen_dev(name, loc, rot_deg, w, h, frame='#2b2522', pole=None):
    """a screen device: root + '<name>_screen' plane (faces -Y in local space before rot) + a frame box."""
    R = G.root(name, loc, math.radians(rot_deg))
    G.box(R, name + '_frame', (w + 0.3, 0.25, h + 0.3), MT.matte(frame, 0.7), (0, 0.14, 0))
    G.plane(R, name + '_screen', w, h, MT.solid('#101317', 0.4), (0, -0.002, 0))
    if pole:
        G.box(R, name + '_pole', (0.25, 0.25, pole), MT.metal('#3a3f44', 0.5), (0, 0.3, -h / 2 - pole / 2))
    return R


def robo_taxi(name, loc=(0, 0, 0), rot=0, colour='#f4efe2', stripe='#2fa89a'):
    """car2 + roof sensor dome + side stripe: a self-driving taxi."""
    R = P2.car2(name, loc, rot, None, colour=colour)
    G.cyl(R, name + '_lidar', 0.16, 0.16, MT.matte('#2b2522', 0.6), (0, 0, 1.52), seg=16)
    G.cyl(R, name + '_lidar_top', 0.12, 0.05, _nosample(MT.emission('#7fe0d0', 2.0, name='lidar_glow')), (0, 0, 1.68), seg=16)
    for sy in (-1, 1):
        G.box(R, name + '_stripe', (2.6, 0.02, 0.1), MT.matte(stripe, 0.7), (0, sy * 0.86, 0.62))
    return R


def city_bus(name, loc=(0, 0, 0), rot=0, col='#c4532f'):
    """long city bus, front at +X, door side +Y. Box body, window band, wheels, route screen."""
    R = G.root(name, loc, math.radians(rot)); L, Wd, Hh = 10.5, 2.5, 3.0
    G.box(R, name + '_body', (L, Wd, Hh - 0.45), MT.matte(col, 0.7), (0, 0, 0.45 + (Hh - 0.45) / 2), bevel=0.12)
    G.box(R, name + '_roof', (L - 0.6, Wd - 0.3, 0.18), MT.matte('#efe4cc', 0.7), (0, 0, Hh + 0.07), bevel=0.05)
    G.box(R, name + '_windows', (L - 1.2, Wd + 0.02, 1.05), MT.solid('#2a3440', 0.3), (-0.3, 0, 2.05))
    G.box(R, name + '_windshield', (0.04, Wd - 0.3, 1.5), MT.solid('#2a3440', 0.3), (L / 2 + 0.005, 0, 1.85))
    G.box(R, name + '_route', (0.05, 1.4, 0.28), _nosample(MT.emission('#ffb347', 2.0, name='route_glow')), (L / 2 + 0.02, 0, 2.78))
    for x in (-3.4, 3.2):
        for sy in (-1, 1):
            G.cyl(R, name + '_wheel', 0.5, 0.35, MT.matte('#1e1e22', 0.9), (x, sy * (Wd / 2 - 0.1), 0.5), rot=(math.radians(90), 0, 0), seg=18)
    return R


def drone(name, loc=(0, 0, 0), col='#f4efe2', box_col='#c79a62'):
    """delivery drone: body, 4 arms + rotor discs, a parcel underneath, a small glowing light."""
    R = G.root(name, loc)
    G.box(R, name + '_body', (0.55, 0.55, 0.18), MT.matte(col, 0.6), (0, 0, 0), bevel=0.05)
    for k in range(4):
        a = math.radians(45 + 90 * k); x, y = 0.48 * math.cos(a), 0.48 * math.sin(a)
        G.rod(R, (0, 0, 0.02), (x, y, 0.06), 0.03, MT.matte('#2b2522', 0.6), name + '_arm')
        G.cyl(R, name + '_rotor', 0.24, 0.015, MT.matte('#3a3f44', 0.6), (x, y, 0.09), seg=16)
    G.box(R, name + '_parcel', (0.36, 0.36, 0.3), MT.matte(box_col, 0.9), (0, 0, -0.27))
    G.ball(R, name + '_led', 0.05, _nosample(MT.emission('#7fe0d0', 3.0, name='drone_led')), (0.28, 0, 0))
    return R


def payphone(name, loc, rot=0):
    R = G.root(name, loc, math.radians(rot))
    G.box(R, name + '_post', (0.16, 0.16, 1.1), MT.metal('#3a3f44', 0.5), (0, 0.05, 0.55))
    G.box(R, name + '_box', (0.5, 0.35, 0.8), MT.matte('#2f6b9a', 0.6), (0, 0, 1.45), bevel=0.03)
    G.box(R, name + '_hood', (0.62, 0.45, 0.06), MT.matte('#2f6b9a', 0.6), (0, 0, 1.9))
    G.box(R, name + '_face', (0.36, 0.02, 0.5), MT.matte('#c9ccd0', 0.5), (0, -0.18, 1.45))
    G.box(R, name + '_handset', (0.07, 0.05, 0.26), MT.matte('#2b2522', 0.6), (-0.2, -0.2, 1.45))
    G.text(R, 'PHONE', 0.07, MT.matte('#f4efe2', 0.6), (0, -0.23, 1.8))
    return R


def build_downtown_street(variant='sun'):
    """wide downtown avenue (video 010): 2 blocks deep each side, a cross street, a big video wall closing the
    avenue, towers behind; billboards, bus-stop + shop screens; bus stop, cafe corner, crosswalk, streetlights."""
    night = variant == 'outnight'
    lit_frac = dict(sun=0.18, dusk=0.5, outnight=0.92).get(variant, 0.3)
    del WINDOWS[:]
    R = G.root('downtown')
    # ground: road, lane marks, crosswalk, sidewalks, curbs, cross street
    asphalt = MT.matte('#4a4744', 0.92, var=0.04, name='city_asphalt')
    G.box(R, 'road', (2 * ROAD_X, 70, 0.02), asphalt, (0, 20, -0.01))
    G.box(R, 'cross_road', (80, 8, 0.02), asphalt, (0, 45, -0.008))
    paint = MT.matte('#ece6d6', 0.85, name='road_paint'); yel = MT.matte('#e9c46a', 0.8, name='road_yellow')
    for sx in (-0.12, 0.12):
        G.box(R, 'centre_line', (0.1, 54, 0.004), yel, (sx, 14, 0.003))
    for y in range(-14, 40, 4):
        for sx in (-2.25, 2.25):
            G.box(R, 'lane_dash', (0.12, 1.8, 0.004), paint, (sx, y, 0.003))
    for k in range(9):
        G.box(R, 'crosswalk', (0.55, 3.0, 0.005), paint, (-4.0 + k * 1.0, 2.5, 0.004))
    for k in range(9):
        G.box(R, 'crosswalk_far', (0.55, 3.0, 0.005), paint, (-4.0 + k * 1.0, 39.0, 0.004))
    walk = MT.matte('#c9bfae', 0.9, var=0.04, name='city_walk'); curb = MT.matte('#a9a294', 0.85, name='city_curb')
    for sx in (-1, 1):
        G.box(R, 'sidewalk', (WALK_X - ROAD_X, 56, 0.1), walk, (sx * (ROAD_X + WALK_X) / 2, 13, -0.05 + 0.001))
        for (ya, yb) in ((-15.0, 0.9), (4.1, 41.0)):              # curb ramp (gap) at the crosswalk
            G.box(R, 'curb', (0.22, yb - ya, 0.12), curb, (sx * (ROAD_X + 0.11), (ya + yb) / 2, 0.06))
        for y in range(-14, 41, 2):
            G.box(R, 'walk_joint', (WALK_X - ROAD_X - 0.3, 0.03, 0.004), MT.matte('#b3a998', 0.9), (sx * (ROAD_X + WALK_X) / 2, y, SW + 0.002))
    G.box(R, 'far_walk', (80, 3.0, 0.1), walk, (0, 50.5, -0.049))
    G.box(R, 'ground_far', (200, 160, 0.02), MT.matte('#6a6560', 0.9), (0, 80, -0.03))

    # buildings: right side (x 8..), left side (..-8); gaps are side streets
    pal = ('#b8573a', '#e2c896', '#2f6b6b', '#d9a441', '#8a9db0', '#c4785a', '#e8d8b8', '#6f5a7a', '#9a6a4a', '#5f8a7a')
    rnd = random.Random(10)
    blocks = dict(r=((-8, 12), (16, 29), (32, 41)), l=((-8, 8), (12, 26), (30, 41)))
    n = 0
    for side, sx in (('l', -1), ('r', 1)):
        for (y0, y1) in blocks[side]:
            y = y0
            while y < y1 - 2:
                w_ = min(y1 - y, rnd.choice((5.0, 6.0, 7.0, 8.0)))
                h_ = rnd.choice((14.0, 18.0, 24.0, 30.0, 38.0, 46.0))
                if y0 < 0 and y < 0:
                    h_ = 16.0                                              # the two near corners stay low
                x_in = WALK_X if sx > 0 else -WALK_X
                xa, xb = (x_in, x_in + 14) if sx > 0 else (x_in - 14, x_in)
                shop = rnd.choice(('#c4322a', '#2f6b9a', '#3f7a46', '#e9a03a', '#7a2a5a'))
                building(R, 'bld_%s%d' % (side, n), xa, xb, y, y + w_ - 0.15, h_, pal[n % len(pal)],
                         ('x-' if sx > 0 else 'x+', 'y-'), variant, lit_frac, seed=n, shop=shop)
                n += 1; y += w_
    # far wall across the avenue (the video-wall building in the middle) + towers behind
    for k, (xa, xb, h_) in enumerate(((-40, -22, 26), (-22, -9, 34), (-9, 9, 30), (9, 22, 40), (22, 40, 24))):
        building(R, 'far_%d' % k, xa, xb, 50, 64, h_, pal[(k + 3) % len(pal)], ('y-',), variant, lit_frac, seed=40 + k)
    for k in range(14):
        x = -55 + k * 8.5 + rnd.uniform(-2, 2); y = rnd.uniform(75, 120); h_ = rnd.uniform(45, 95); w_ = rnd.uniform(9, 14)
        building(R, 'tower_%d' % k, x - w_ / 2, x + w_ / 2, y, y + w_, h_, ('#8a9db0', '#b9b0a2', '#6a7a8a', '#c9b89a')[k % 4],
                 ('y-',), variant, lit_frac * 0.9, seed=80 + k, trim='#d9d0c0')
    rk.backdrop(140.0, night=night, hills=False)

    # screens (devices; stories put pictures on them)
    screen_dev('video_wall', (0, 49.6, 16.0), 0, 15.0, 8.4, frame='#1e2226')
    screen_dev('bb_right', (8.3, 17.0, 11.0), -38, 8.0, 4.5, frame='#2b2522')
    screen_dev('bb_left', (-8.3, 13.5, 13.5), 38, 8.0, 4.5, frame='#2b2522')
    screen_dev('bb_far_r', (9.0, 33.0, 19.0), -30, 7.0, 4.0)
    screen_dev('shop_r1', (7.85, 4.0, 2.0), -60, 1.1, 1.9, frame='#3a3f44')
    screen_dev('shop_r2', (7.85, 20.0, 2.0), -60, 1.1, 1.9, frame='#3a3f44')
    screen_dev('shop_l1', (-7.85, 15.0, 2.0), 60, 1.1, 1.9, frame='#3a3f44')
    # bus stop (left sidewalk) with its ad screen
    bs = G.root('bus_stop', (-6.9, 6.5, SW))
    for y in (-1.3, 1.3):
        G.box(bs, 'bs_post', (0.08, 0.08, 2.5), MT.metal('#3a3f44', 0.5), (-0.6, y, 1.25))
    G.box(bs, 'bs_roof', (1.5, 3.0, 0.1), MT.matte('#2f6b6b', 0.6), (-0.3, 0, 2.5))
    G.box(bs, 'bs_back', (0.05, 2.6, 1.6), MT.solid('#9fb8c8', 0.4), (-0.95, 0, 1.2))
    G.box(bs, 'bs_seat', (0.4, 2.0, 0.06), MT.matte('#7a4a2a', 0.8), (-0.7, 0, 0.45))
    screen_dev('bus_screen', (-6.0, 8.3, SW + 1.25), 75, 1.0, 1.8, frame='#2f6b6b')
    # cafe corner (right, near): tables on the sidewalk
    for k, y in enumerate((1.0, 3.2)):
        G.cyl(R, 'cafe_table', 0.35, 0.04, MT.matte('#efe4cc', 0.7), (6.9, y + 2.5, SW + 0.74), seg=20)
        G.cyl(R, 'cafe_table_leg', 0.04, 0.74, MT.metal('#3a3f44', 0.5), (6.9, y + 2.5, SW), seg=8)
        G.cyl(R, 'cafe_umbrella', 1.0, 0.25, MT.stripes('#c4322a', '#f4efe2', freq=8.0, axis='X', name='umb'), (6.9, y + 2.5, SW + 2.3), r2=0.05, seg=16)
        G.cyl(R, 'cafe_pole', 0.025, 2.3, MT.metal('#3a3f44', 0.5), (6.9, y + 2.5, SW), seg=8)
    G.text(R, 'CAFE', 0.5, MT.matte('#f4efe2', 0.6), (WALK_X - 0.15, 3.0, 4.15), rot=(math.radians(90), 0, math.radians(-90)))
    # streetlights, trees, hydrant, bench
    for k, y in enumerate((0.0, 14.0, 28.0)):
        for sx in (-1, 1):
            P2.streetlight2('streetlight_%d%s' % (k, 'lr'[sx > 0]), (sx * (ROAD_X + 0.5), y + (3 if sx > 0 else 0), SW), 90 if sx > 0 else -90,
                            None, on=night, power=260)
    for k, y in enumerate((9.5, 23.0, 35.0)):
        for sx in (-1, 1):
            P2.tree2('city_tree_%d%s' % (k, 'lr'[sx > 0]), (sx * (ROAD_X + 0.9), y, SW), 0, None, h=4.5, leaf=('#5a8a40', '#4f7a3a', '#6a9a48')[k])
    rk.hydrant('hydrant', (5.2, 9.0, SW))
    rk.bench('city_bench', (-7.5, 3.0, SW), math.radians(90), cubbies=False)
    # parked cars along both curbs, deeper in
    for k, (x, y, col) in enumerate(((3.4, 21.0, '#2f6b9a'), (3.4, 30.0, '#e9c46a'), (-3.4, 34.0, '#c4532f'))):
        P2.car2('parked_%d' % k, (x, y, 0), 90, None, colour=col)
    cam = ((-2.6, -8.0, 5.2), (1.2, 22.0, 5.4), 20)
    return dict(L=_Lout(cam[0], c=(0, 10, 2.0), size=(16, 30, 10), sun_az=210, sun_el=dict(sun=48, dusk=10).get(variant, 40),
                        fill_k=2.5), cam=cam, focus=(0.0, 10.0, 1.5), fstop=11.0)


# ============================================================ 51. downtown: a Times-Square crossroads seen from a rooftop
def tier(R, name, x0, x1, y0, y1, z0, z1, col, faces, mats, lit_frac, seed=0, trim=None, glass=False):
    """one block of a tower from z0 to z1 with a window grid on the given faces (x+, x-, y-) and a thin roof cap"""
    G.box(R, name, (x1 - x0, y1 - y0, z1 - z0), MT.matte(col if not glass else '#e8eef4', 0.8 if not glass else 0.55), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    if glass and lit_frac < 0.8:
        mats = list(mats[:3]) + [MT.solid(col, 0.35, name='glass_' + col.lstrip('#'))]          # sky-blue panes, white mullions
    elif lit_frac < 0.8:
        mats = list(mats[:3]) + [MT.solid('#4f6072', 0.5, name='win_stone')]
    if trim:
        G.box(R, name + '_cap', (x1 - x0 + 0.6, y1 - y0 + 0.6, 0.6), MT.matte(trim, 0.8), ((x0 + x1) / 2, (y0 + y1) / 2, z1 + 0.3))
    gu, gz = (1.7, 3.2) if glass else (2.4, 3.4)
    ww, wh = (1.45, 2.6) if glass else (1.3, 2.0)
    for fc in faces:
        if fc == 'x+':
            facade_windows(R, name + '_w', 'x+', y0 + 0.5, y1 - 0.5, z0 + 0.6, z1 - 0.6, x1, lit_frac, mats, seed, ww, wh, gu, gz, 0.04)
        elif fc == 'x-':
            facade_windows(R, name + '_w', 'x-', y0 + 0.5, y1 - 0.5, z0 + 0.6, z1 - 0.6, x0, lit_frac, mats, seed + 3, ww, wh, gu, gz, 0.04)
        elif fc == 'y-':
            facade_windows(R, name + '_wf', 'y-', x0 + 0.5, x1 - 0.5, z0 + 0.6, z1 - 0.6, y0, lit_frac, mats, seed + 7, ww, wh, gu, gz, 0.04)


def tower(R, name, cx, cy, w, d, h, col, faces, mats, lit_frac, seed=0, style='box', trim='#e8e2d6'):
    """a skyscraper: 'box' (stone, setbacks), 'glass' (one tall glass slab + lit crown), 'spire' (glass + needle),
    'round' (cylinder with glowing ring bands)"""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    if style == 'round':
        G.cyl(R, name, w / 2, h, MT.matte(col, 0.6), (cx, cy, 0), seg=28)
        ring = _nosample(MT.emission('#9fe0ff' if lit_frac < 0.5 else '#ffd59a', 1.2, name='ring_glow_%d' % int(lit_frac * 10)))
        for z in range(6, int(h) - 2, 4):
            G.cyl(R, name + '_band', w / 2 + 0.06, 0.7, ring if (z // 4) % 3 else mats[3], (cx, cy, z), seg=28, cap=False)
        G.cyl(R, name + '_top', w / 2 - 1.0, 3.0, MT.matte(trim, 0.7), (cx, cy, h), seg=28)
        return
    if style == 'box':
        a = h * 0.55; b = h * 0.85
        tier(R, name, x0, x1, y0, y1, 0, a, col, faces, mats, lit_frac, seed, trim)
        tier(R, name + '_t2', x0 + w * 0.12, x1 - w * 0.12, y0 + d * 0.12, y1 - d * 0.12, a, b, col, faces, mats, lit_frac, seed + 11, trim)
        tier(R, name + '_t3', x0 + w * 0.25, x1 - w * 0.25, y0 + d * 0.25, y1 - d * 0.25, b, h, col, faces, mats, lit_frac, seed + 23, trim)
        return
    tier(R, name, x0, x1, y0, y1, 0, h, col, faces, mats, lit_frac, seed, None, glass=True)
    crown = MT.matte('#e8eef4', 0.6) if lit_frac < 0.8 else _nosample(MT.emission('#ffe0a8', 1.2, name='crown_glow'))
    G.box(R, name + '_crown', (w + 0.4, d + 0.4, 1.2), crown, (cx, cy, h + 0.6))
    G.box(R, name + '_roof', (w * 0.7, d * 0.7, 4.0), MT.matte('#3a4250', 0.6), (cx, cy, h + 2.0))
    if style == 'spire':
        G.cyl(R, name + '_spire', 0.6, h * 0.25, MT.metal('#c9ccd0', 0.4), (cx, cy, h + 4.0), r2=0.08, seg=10)
        G.ball(R, name + '_beacon', 0.7, _nosample(MT.emission('#ff5a4a', 4.0, name='beacon')), (cx, cy, h + 4.0 + h * 0.25))


def build_downtown(variant='sun'):
    """Times-Square-style crossroads in a futuristic downtown, seen from a rooftop ~48 m up on the SW corner (camera
    looks NE up the avenue). Avenue along Y (road x -8..8), cross street along X (road y -7..7), 5 m sidewalks, giant
    screens on every podium around the crossing + a huge video wall on the NE tower, glass + stone towers to the
    horizon, round towers with light bands, a sky bridge, rooftop spires. Story spots: '#centre' (0,0), sidewalks
    |x| 8..13 / |y| 7..12. Screens: video_wall, ne_x1..3, ne_y1, nw_y1..2, se_x1..2, plus street-level shop_* ."""
    night = variant == 'outnight'
    lit_frac = dict(sun=0.04, dusk=0.55, outnight=0.93).get(variant, 0.3)
    del WINDOWS[:]
    R = G.root('downtown')
    lit, dark = _win_mats(variant)
    mats = lit + [dark]
    # ---- ground: roads, lane marks, 4 crosswalks, sidewalks with curbs, corner plazas
    asphalt = MT.matte('#3f3d3b', 0.92, var=0.03, name='city_asphalt')
    G.box(R, 'avenue', (16, 206, 0.02), asphalt, (0, 43, -0.01))      # avenue ends at the y 140 cross street
    G.box(R, 'cross_st', (420, 14, 0.02), asphalt, (0, 0, -0.0102))
    for yy in (70.0, 140.0):
        G.box(R, 'cross_st_far', (420, 12, 0.02), asphalt, (0, yy, -0.0102))
    paint = MT.matte('#ece6d6', 0.85, name='road_paint'); yel = MT.matte('#e9c46a', 0.8, name='road_yellow')
    for sx in (-0.15, 0.15):
        G.box(R, 'centre_line', (0.15, 380, 0.004), yel, (sx, 200, 0.003)) if False else None
    for (y0_, y1_) in ((12, 64), (76, 134), (-60, -12)):
        for sx in (-0.15, 0.15):
            G.box(R, 'centre_line', (0.15, y1_ - y0_, 0.004), yel, (sx, (y0_ + y1_) / 2, 0.003))
        for y in range(int(y0_) + 2, int(y1_), 6):
            for lx in (-4.0, 4.0):
                G.box(R, 'lane_dash', (0.15, 2.6, 0.004), paint, (lx, y, 0.003))
    for (x0_, x1_) in ((12, 150), (-150, -12)):
        for sy in (-0.15, 0.15):
            G.box(R, 'centre_line_x', (x1_ - x0_, 0.15, 0.004), yel, ((x0_ + x1_) / 2, sy, 0.003))
    for k in range(14):                                    # zebra crossings on all four sides
        u = -7.15 + k * 1.1
        G.box(R, 'zebra_n', (0.6, 3.4, 0.005), paint, (u, 9.6 - 0.0, 0.004)) if False else None
        G.box(R, 'zebra_n', (0.6, 3.6, 0.005), paint, (u, 9.4, 0.004)) if False else None
    for k in range(13):
        u = -6.6 + k * 1.1
        G.box(R, 'zebra_s', (0.6, 3.4, 0.005), paint, (u, -9.0, 0.004)) if False else None
    for k in range(13):                                    # crossings sit just outside the junction box
        u = -6.6 + k * 1.1
        G.box(R, 'zebra_n', (0.6, 3.2, 0.005), paint, (u, 9.0 + 0.0, 0.004)) if False else None
    for k in range(13):
        u = -6.6 + k * 1.1
        G.box(R, 'zebra', (0.6, 3.0, 0.005), paint, (u, 8.8, 0.004)) if False else None
    walk = MT.matte('#c9c1b2', 0.9, var=0.04, name='city_walk'); curb = MT.matte('#a9a294', 0.85, name='city_curb')
    plaza = MT.matte('#b8573a', 0.85, var=0.04, name='city_plaza')
    G.box(R, 'ground_walk', (420, 420, 0.1), walk, (0, 150, -0.051))     # everything not road is sidewalk/plaza
    for k in range(13):
        u = -6.6 + k * 1.1
        G.box(R, 'zebra', (0.6, 3.0, 0.005), paint, (u, 8.8, 0.004))
        G.box(R, 'zebra', (0.6, 3.0, 0.005), paint, (u, -8.8, 0.004))
    for k in range(11):
        u = -5.5 + k * 1.1
        G.box(R, 'zebra', (3.0, 0.6, 0.005), paint, (10.0, u, 0.004))
        G.box(R, 'zebra', (3.0, 0.6, 0.005), paint, (-10.0, u, 0.004))
    for sx in (-1, 1):                                     # curbs along the avenue + cross street (gaps at the crossings)
        for (ya, yb) in ((12.0, 64.0), (76.0, 134.0), (-60.0, -12.0)):
            G.box(R, 'curb', (0.25, yb - ya, 0.12), curb, (sx * 8.12, (ya + yb) / 2, 0.06))
        for (xa, xb) in ((13.0, 64.0), (-64.0, -13.0)):
            G.box(R, 'curb', (xb - xa, 0.25, 0.12), curb, ((xa + xb) / 2, sx * 7.12, 0.06))
    for dg in (45, -45):                                   # scramble crossing: two diagonal zebras over the junction
        for k in range(-9, 10):
            a = math.radians(dg); u = k * 1.1
            G.box(R, 'zebra_diag', (0.6, 2.6, 0.005), paint, (u * math.cos(a), u * math.sin(a), 0.0045), rot=(0, 0, a))
    for cx_, cy_ in ((10.5, 10.5), (-10.5, 10.5), (10.5, -10.5), (-10.5, -10.5)):
        G.box(R, 'corner_plaza', (5.0, 5.0, 0.004), plaza, (cx_, cy_, 0.002))
    # ---- towers: corner blocks around the crossing, then rows up the avenue to the horizon
    pal_stone = ('#e6e2da', '#b8573a', '#efece6', '#c9c4ba', '#d9a441', '#9a6a4a')
    pal_glass = ('#8fb8dc', '#7aa8d2', '#a4c6e4', '#6f9cc8', '#9cc0e0')
    rnd = random.Random(51)
    n = 0

    def place(cx, cy, w, d, h, faces, style=None):
        nonlocal n
        st = style or rnd.choice(('box', 'glass', 'box', 'glass', 'box'))
        col = (pal_glass if st in ('glass', 'spire', 'round') else pal_stone)[n % 5]
        tower(R, 'tw%d' % n, cx, cy, w, d, h, col, faces, mats, lit_frac, seed=n, style=st)
        n += 1
    # NE corner block (faces the camera across the crossing): podium + the video-wall tower
    tier(R, 'ne_podium', 13, 40, 12, 40, 0, 20, '#7f9fbf', ('x-', 'y-'), mats, lit_frac, 7, '#efe4cc')
    place(34, 40, 16, 16, 48, ('x-', 'y-'), 'glass')
    place(52, 26, 14, 14, 40, ('x-', 'y-'), 'box')
    # NW block: podium with screens + a round tower
    tier(R, 'nw_podium', -40, -13, 12, 36, 0, 20, '#ece8e0', ('y-', 'x+'), mats, lit_frac, 8, '#efe4cc')
    place(-34, 40, 15, 14, 44, ('y-', 'x+'), 'box')
    place(-52, 26, 16, 16, 34, ('y-', 'x+'), 'glass')
    # SE block (right side of frame)
    place(-27.5, -30.5, 23, 25, 26, ('y-', 'x+'), 'box')     # SW: hotel block (left); SE stays a park
    place(0, 168, 44, 26, 60, ('y-',), 'glass')             # end building: the avenue stops at the y 140 street in front of it
    for sx_ in (1,):                                       # one park in the near-right block (open view)
        G.box(R, 'park_grass', (27, 48, 0.06), MT.matte('#6a9a48', 0.95, name='park_grass'), (sx_ * 26.5, -36, 0.03))
        for k_ in range(14):
            rk.tree('park_tree', (sx_ * (16 + (k_ % 4) * 7 + (k_ // 4) % 2 * 3), -16 - (k_ // 4) * 9, 0), 0, None, h=6.0, leaf=('#5a8a40', '#4f7a3a', '#6a9a48')[k_ % 3])
        G.box(R, 'park_path', (2.4, 48, 0.07), MT.matte('#d9cbb0', 0.9), (sx_ * 26.5, -36, 0.035))
    pass
    pass
    # SW: the rooftop the camera stands on (only its edge shows), plus a neighbour on the left
    tier(R, 'sw_roof', -70, -32, -80, -44, 0, 40, '#a9a294', ('x+',), mats, lit_frac, 10, '#efe4cc')
    # avenue rows (both sides) and a far skyline field
    for side in (-1, 1):
        y = 44.0
        while y < 300:
            w_ = rnd.uniform(12, 22); h_ = rnd.choice((40, 55, 70, 85, 100, 120)) * rnd.uniform(0.8, 1.15)
            place(side * (24 + w_ / 2 + rnd.uniform(0, 3)), y + w_ / 2, w_, w_, h_ * 0.5, ('x-' if side > 0 else 'x+', 'y-'))
            y += w_ + (14 if (int(y) // 70) != (int(y + w_ + 14) // 70) else rnd.uniform(1.5, 4))
    for k in range(26):
        x = rnd.uniform(-160, 160); y = rnd.uniform(90, 320)
        if abs(x) < 40:
            continue
        w_ = rnd.uniform(14, 26)
        place(x, y, w_, w_, rnd.uniform(40, 85), ('y-', 'x+' if x < 0 else 'x-'))
    # a futuristic sky bridge between the NE spire and its neighbour, and one over the avenue far up
    rk.backdrop(330.0, night=night, hills=False, x0=-300, x1=300)

    # ---- Times-Square screens down both sides of the avenue, angled to the camera (003 style), + the big video wall
    screen_dev('video_wall', (34.0, 31.2, 34.0), -12, 18.0, 10.1, frame='#1e2226')
    SCR = (('e1', 21.0, 11.6, 13.0, 13.0, 7.3), ('e2', 13.6, 34.0, 9.0, 7.0, 10.0), ('e3', 13.6, 48.0, 22.0, 10.0, 5.6),
           ('e4', 13.6, 60.0, 12.0, 8.0, 4.5), ('e5', 13.6, -34.0, 6.5, 9.0, 5.0), ('e6', 13.6, -46.0, 6.0, 7.0, 3.9),
           ('w1', -22.0, 11.0, 15.5, 13.0, 7.3), ('w2', -13.6, 28.0, 9.0, 6.0, 9.0), ('w3', -13.6, 40.0, 14.0, 9.0, 5.0),
           ('w4', -13.6, 56.0, 24.0, 11.0, 6.2), ('w5', -13.6, -30.0, 6.5, 8.0, 4.5), ('w6', -13.6, -44.0, 6.0, 6.0, 3.4))
    for nm, x, y, z, w, h in SCR[:0] + tuple(s for s in SCR if s[0] in ('e1', 'w1')):
        screen_dev('scr_' + nm, (x, y, z), (0 if nm in ('e1', 'w1') else -40 * (1 if x > 0 else -1)), w, h, frame='#22262b')
    for k in range(9):
        G.cyl(R, 'nw_col', 0.55, 9.0, MT.matte('#f4f1ea', 0.7), (-15.5 - k * 2.6, 11.4, 0), seg=16)
    G.box(R, 'nw_entab', (24, 1.2, 1.6), MT.matte('#f4f1ea', 0.7), (-26.0, 11.4, 9.8))
    # ---- shops at street level: awnings + hanging blade signs that face the camera (readable from above)
    SHOPS = (('BANK', 13.0, -3.0, '#2f4f6f', '#e9c46a'), ('CORNER|STORE', -13.0, 15.5, '#3f7a46', '#f4efe2'),
             ('CAFE', 13.0, 18.5, '#c4322a', '#f4efe2'), ('PHARMACY', -13.0, -16.0, '#2fa89a', '#f4efe2'),
             ('PIZZA', 13.0, 40.0, '#e9a03a', '#2b2522'), ('BOOKS', -13.0, 33.0, '#7a2a5a', '#f4efe2'),
             ('DELI', 13.0, -24.0, '#b8573a', '#f4efe2'), ('FLOWERS', -13.0, 46.0, '#f2b6c4', '#2b2522'))
    for k, (label, x, y, col, ink) in enumerate(SHOPS):
        sx = 1 if x > 0 else -1
        G.box(R, 'awning_%d' % k, (1.8, 7.0, 0.14), MT.stripes(col, '#f4efe2', freq=8.0, axis='Y', name='awn_%d' % k),
              (x - sx * 0.9, y, 3.4), rot=(0, sx * math.radians(-16), 0))
        G.box(R, 'shopglass_%d' % k, (0.08, 6.4, 2.8), MT.solid('#ffcf8a' if night else '#2a3440', 0.3), (x - sx * 0.04, y, 1.5))
        lines = label.split('|')
        bw = max(3.0, 0.95 * max(len(s) for s in lines) + 0.8); bh = 1.25 * len(lines) + 0.5
        sg = G.root('sign_%d' % k, (x - sx * (bw / 2 + 0.3), y - 1.0, 6.2 + bh / 2))
        G.box(sg, 'sign_board', (bw, 0.18, bh), MT.matte(col, 0.7), (0, 0, 0), bevel=0.04)
        G.box(sg, 'sign_rod', (0.1, 0.1, 0.6), MT.metal('#3a3f44', 0.5), (sx * (bw / 2 - 0.2), 0, bh / 2 + 0.3))
        for j, s in enumerate(lines):
            G.text(sg, s, 1.0, _nosample(MT.emission(ink, 1.3 if night else 0.6, name='sign_ink_%d' % k)) if night else MT.matte(ink, 0.6),
                   (0, -0.11, (len(lines) - 1) * 0.62 - j * 1.25 - 0.35), font='C:/Windows/Fonts/segoeuib.ttf')
    G.box(R, 'bank_cols', (0.5, 6.0, 0.3), MT.matte('#efe4cc', 0.7), (12.75, -3.0, 4.2))
    for y in (-5.4, -3.8, -2.2, -0.6):
        G.cyl(R, 'bank_col', 0.28, 4.0, MT.matte('#efe4cc', 0.7), (12.6, y, 0), seg=14)
    # ---- building names you can read from the overlook (matte letters by day, glowing at night)
    def name_sign(txt, loc, size, col, board=None, bw=0.0, bh=0.0):
        if board:
            G.box(R, 'nameboard_' + txt, (bw, 0.3, bh), MT.matte(board, 0.7), (loc[0], loc[1] + 0.2, loc[2]), bevel=0.05)
        m_ = _nosample(MT.emission(col, 1.6, name='name_' + txt)) if night else MT.matte(col, 0.6)
        G.text(R, txt, size, m_, (loc[0], loc[1] - 0.05, loc[2]), font='C:/Windows/Fonts/segoeuib.ttf', extrude=0.08)
    name_sign('CITY BANK', (-26.0, 12.2, 21.6), 2.6, '#7a5a2a')
    name_sign('MALL', (21.0, 12.2, 21.8), 3.2, '#ffffff')
    name_sign('NOVA HQ', (34.0, 31.4, 45.0), 3.2, '#ffffff')
    name_sign('GROCERY', (24.0, -13.0, 4.4), 1.8, '#ffffff', board='#3f7a46', bw=12.0, bh=2.6)
    name_sign('HOTEL', (-24.0, -13.0, 4.4), 1.8, '#2b2522', board='#e9c46a', bw=9.0, bh=2.6)
    for sx, y in ((1, -13.0), (-1, -13.0)):
        for dx in (-4.0, 4.0):
            G.box(R, 'nameboard_leg', (0.2, 0.2, 3.2), MT.metal('#3a3f44', 0.5), (sx * 24.0 + dx, y + 0.3, 1.6))
    # ---- street furniture: trees, streetlights, bus shelter, newsstand
    for sx in (-1, 1):
        for y in (16, 26, 36, 50, 60, -20, -30):
            P2.tree2('av_tree', (sx * 9.4, y, 0), 0, None, h=5.5, leaf=('#5a8a40', '#4f7a3a', '#6a9a48')[(y // 10) % 3])
        for x in (20, 30, 46):
            P2.tree2('st_tree', (sx * x, 8.6 * (1 if x % 20 else -1), 0), 0, None, h=5.0, leaf='#5a8a40')
    for k, (x, y, rz) in enumerate(((8.8, 13.0, 90), (-8.8, 13.0, -90), (8.8, -13.0, 90), (-8.8, -13.0, -90),
                                    (8.8, 40.0, 90), (-8.8, 40.0, -90))):
        P2.streetlight2('streetlight_%d' % k, (x, y, 0), rz, None, on=night, power=900)
    cam = ((0.0, -52.0, 46.0), (0.0, 38.0, 2.0), 16)
    return dict(L=_Lout(cam[0], c=(0, 10, 10.0), size=(60, 60, 30), sun_az=200, sun_el=dict(sun=62, dusk=9).get(variant, 40),
                        fill_k=1.0), cam=cam, focus=(0.0, 0.0, 1.0), fstop=32.0)
