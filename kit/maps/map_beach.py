"""Map 1: Golden Hour Beach. Layout follows the user's reference reel 1 (own models + colours):
high centred one-point view from above a rooftop pool, straight out to sea between two tall window-grid towers.
Near to far: rooftop pool deck -> 4-lane beach road with taxis/cars -> palm promenade -> crowded sand with umbrellas
-> turquoise shallows -> pier with a water-slide tower (right) -> cruise ship mid-sea -> island peak + puffy clouds.
Camera: slow push forward (silk), 8 s."""
import math, random
import bpy
from mathutils import Vector, noise
import map_common as M
import mats as MT, geo as G
import map_props as MP

TITLE = 'Golden Hour Beach'


def shore(x):
    return 1.5 * math.sin(x / 12.0) + 0.8 * math.sin(x / 5.3)


WATER = [(0, '#a8ecdc'), (4, '#72d8d2'), (14, '#47bfd0'), (40, '#3399c6'), (140, '#2b7fbb'), (400, '#3a86bf')]


def water_col(x, y, z):
    d = shore(x) - y + 2.0 * noise.noise(Vector((x * 0.04, y * 0.04, 3.0)))
    return M.mix(WATER, d)


def sand_h(x, y):
    d = y - shore(x)
    return -0.6 if d < -3 else (d + 3) * 0.04 - 0.6 if d < 30 else 0.6


def sand_col(x, y, z):
    d = y - shore(x)
    if d < 0:
        return '#d9c79a'
    if d < 1.5:
        return '#d6bf8e'
    return M.jitter('#f1ddb0', x, y, 0.03)


def build():
    rnd = random.Random(11)
    sc = bpy.context.scene
    # ---------- ground layers ----------
    wm = M.vcol_mat('water_m', 0.95)
    M.grid_mesh('water', -600, 600, -900, 6, 220, lambda x, y: 0.0, water_col, mat=wm, smooth_col=True)
    M.flat('far_sea', [(-5000, -890), (5000, -890), (5000, -6000), (-5000, -6000)], -0.02, '#3a86bf')
    for sx in (-1, 1):
        M.flat('side_sea', [(sx * 595, 6), (sx * 5000, 6), (sx * 5000, -895), (sx * 595, -895)], -0.02, '#3399c6')
    M.grid_mesh('sand', -160, 160, -6, 31, 200, sand_h, sand_col)
    M.strip('foam', [(x * 1.0, shore(x) - 0.3) for x in range(-160, 161)], 0.5, 0.04, '#f8f6ee')
    M.strip('foam2', [(x * 1.0, shore(x) - 3.0 + 0.5 * math.sin(x / 4)) for x in range(-160, 161)], 0.3, 0.03, '#d4f2ea')
    M.flat('promenade', [(-160, 31), (160, 31), (160, 38), (-160, 38)], 0.62, '#e8e1d2')
    M.flat('road', [(-160, 38), (160, 38), (160, 50), (-160, 50)], 0.6, '#5a5f66')
    for yl in (41.0, 47.0):
        for k in range(-40, 40):
            M.flat('dash', [(k * 4, yl - 0.08), (k * 4 + 2, yl - 0.08), (k * 4 + 2, yl + 0.08), (k * 4, yl + 0.08)], 0.62, '#f4f1e6')
    M.flat('centerline', [(-160, 43.9), (160, 43.9), (160, 44.1), (-160, 44.1)], 0.62, '#f2c230')
    M.flat('sidewalk', [(-160, 50), (160, 50), (160, 54), (-160, 54)], 0.62, '#cfc8ba')
    M.flat('city', [(-300, 54), (300, 54), (300, 200), (-300, 200)], 0.55, '#d4ccbd')
    for k in range(7):
        M.flat('zebra', [(-6 + k * 1.8, 38.5), (-5 + k * 1.8, 38.5), (-5 + k * 1.8, 49.5), (-6 + k * 1.8, 49.5)], 0.63, '#f4f1e6')
    # ---------- foreground: rooftop pool deck under the camera ----------
    R = G.root('hotel', (17, 80, -5))
    G.box(R, 'block', (30, 24, 18), MP.window_grid('hotel_win', '#9fc3dc', '#8db3cf', '#f3efe6', cols=2.4, rows=3.0), (0, 0, 9))
    G.box(R, 'deck', (30.4, 24.4, 0.4), MT.solid('#d9c7a6', rough=0.95, name='pooldeck'), (0, 0, 18.2))
    G.box(R, 'pool_rim', (12.4, 8.4, 0.5), MT.solid('#f6f1e4', name='poolrim'), (-5, -4, 18.4))
    G.box(R, 'pool', (11.6, 7.6, 0.52), MT.solid('#5fd0e0', rough=0.7, name='poolwater'), (-5, -4, 18.42))
    for y in (-5.4, -2.6):
        G.box(R, 'lane', (11.0, 0.06, 0.53), MT.solid('#f2f6f8', name='lanerope'), (-5, y, 18.43))
    loung = MT.solid('#f6f1e4', name='lounger'); towel = ['#e2574c', '#3f8fd2', '#f2b33d']
    for k in range(6):
        x = 4.5 + (k % 3) * 2.2; y = -8 + (k // 3) * 3.4
        G.box(R, 'lounger', (0.8, 2.0, 0.35), loung, (x, y, 18.6), bevel=0.05)
        G.box(R, 'ltowel', (0.6, 1.4, 0.04), MT.solid(towel[k % 3], name='ltowel_%d' % (k % 3)), (x, y + 0.1, 18.8))
    for x in (6.7, 9.0):
        G.cyl(R, 'pumb', 1.4, 0.4, MT.solid('#f6f1e4', name='poolumb'), (x, -6.3, 20.6), r2=0.05, seg=10, smooth=False)
        G.cyl(R, 'ppole', 0.05, 2.4, MT.solid('#8a6a46', name='ppole'), (x, -6.3, 18.4), seg=6)
    rail = MT.solid('#e9edf0', name='roofrail'); glassr = MT.solid('#a9c9dc', rough=0.4, name='railglass')
    G.box(R, 'glassrail', (30, 0.06, 1.1), glassr, (0, -12.2, 18.95))
    G.rod(R, (-15, -12.2, 19.5), (15, -12.2, 19.5), 0.05, rail, name='railtop', seg=6)
    for k in range(5):
        MP.person('swim%d' % k, (8 + k * 2.1 + rnd.uniform(-0.5, 0.5), 76 + rnd.uniform(-2, 2), 13.0), rnd.uniform(0, 6),
                  shirt=['#e2574c', '#3f8fd2', '#f08fb0'][k % 3], sit=True)
    # ---------- near-side city block (bottom right of frame): low shops + offices around a small tree plaza ----------
    for k, x in enumerate((-8, -22, -36, -50, -64)):
        B = G.root('lowblk%d' % k, (x, 70, 0.55))
        hh = [10, 14, 8, 12, 16][k]
        MP.storefronts(B, 'lowblk%d' % k, 12, 14, ['#e8dfd0', '#efe2cf', '#e2d6c4'][k % 3])
        G.box(B, 'upper', (11.6, 13.6, hh - 5), MP.window_grid('lowwin%d' % k, ['#8fb7d4', '#a3c2d8', '#7fa9cc'][k % 3], '#7fa3c0', ['#f3efe6', '#e8d8c4', '#f6f2ea'][k % 3]), (0, 0, 5 + (hh - 5) / 2))
        G.box(B, 'roof', (12, 14, 0.3), MT.solid('#c9c2b4', name='lowroof'), (0, 0, hh + 0.15))
        G.box(B, 'ac', (2.0, 1.6, 1.0), MT.solid('#b8bec4', name='roofplant'), (2, 2, hh + 0.8), bevel=0.1)
    for k in range(6):
        M.palm('plazapalm%d' % k, (-4 - k * 11, 56.5, 0.62), h=5.5, lean=5, rot=k, seed=200 + k)
    # ---------- the two framing towers + skyline along the shore ----------
    FOOT[:] = [(-46, 22, 13, 10), (44, 22, 11, 11)]       # (x, y, half-w, half-d) incl. awnings: keep crowd/umbrellas out
    MP.balcony_hotel('hotel_l', (-46, 22, 0.6), w=20, d=14, floors=18, wall='#f4ede1', accent='#e07a5f')
    MP.round_tower('tower_r', (44, 22, 0.6), r=8.5, h=72, glass='#5f97c8')
    for k, (x, h, g) in enumerate([(-70, 44, '#7fa9cc'), (-88, 58, '#6f9cc6'), (-106, 36, '#8db3d2'), (68, 52, '#7fa9cc'),
                                   (86, 38, '#8db3d2'), (104, 60, '#6f9cc6'), (-126, 30, '#8db3d2'), (124, 34, '#7fa9cc')]):
        w_ = rnd.uniform(11, 15); FOOT.append((x, 18 + (k % 3) * 3, w_ / 2 + 2.5, 8.5))
        MP.tower('sky%d' % k, (x, 18 + (k % 3) * 3, 0.6), w_, 12, h, glass=g, frame='#eef0ee', setback=k % 2 == 0)
    # ---------- promenade palms ----------
    for k in range(-13, 14):
        x = k * 6.0 + rnd.uniform(-0.6, 0.6)
        if abs(x) < 8:
            continue
        M.palm('palm%d' % k, (x, 34.5, 0.62), h=rnd.uniform(5.5, 7.0), lean=rnd.uniform(3, 10), rot=rnd.uniform(0, 6.28), seed=k + 50)
    # ---------- traffic (moving slowly in 4 lanes) ----------
    cols = ['#f2c230', '#f2c230', '#f6f3ea', '#d8352a', '#3f6fa8', '#f2c230', '#2f3e48', '#e8e4da']
    bus_x = -30
    for lane, (yl, dirn) in enumerate([(39.5, 1), (42.5, 1), (45.5, -1), (48.5, -1)]):
        for k in range(9):
            x0 = -90 + k * 20 + rnd.uniform(-4, 4) + lane * 5
            if lane == 2 and abs(x0 - bus_x) < 12:
                continue                                 # keep the bus's lane clear (no car inside the bus)
            c = cols[(k + lane) % len(cols)]
            ob = MP.car('car%d_%d' % (lane, k), (x0, yl, 0.6), 0 if dirn > 0 else math.pi, col=c, taxi=c == '#f2c230')
            ob.keyframe_insert('location', frame=1)
            ob.location.x += dirn * rnd.uniform(14, 22); ob.keyframe_insert('location', frame=192)
            _linear(ob)
    bo = MP.bus('bus0', (bus_x, 45.5, 0.6), math.pi, col='#d8352a', double=True)
    bo.keyframe_insert('location', frame=1); bo.location.x -= 16; bo.keyframe_insert('location', frame=192); _linear(bo)
    # ---------- the beach: umbrellas, towels, crowd ----------
    ucols = ['#e2574c', '#f2b33d', '#3f8fd2', '#f08fb0', '#ffffff', '#58b46a', '#9b6fd0']
    for k in range(70):
        x = rnd.uniform(-70, 70); y = rnd.uniform(4, 27); z = sand_h(x, y)
        if _in_foot(x, y):
            continue
        c = ucols[k % len(ucols)]
        U = G.root('umb%d' % k, (x, y, z))
        G.cyl(U, 'pole', 0.04, 2.2, MT.solid('#f2efe6', name='pole_m'), (0, 0, 0), seg=6)
        G.cyl(U, 'canopy', 1.2, 0.4, MT.solid(c, rough=0.9, name='umb_%s' % c), (0, 0, 1.9), r2=0.05, seg=10, smooth=False)
        tc = ucols[(k + 3) % len(ucols)]
        G.box(U, 'towel', (0.9, 1.8, 0.02), MT.solid(tc, rough=0.95, name='towel_%s' % tc), (1.0, 0.3, 0.01), rot=(0, 0, rnd.uniform(-0.4, 0.4)))
    shirts = ['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea', '#58b46a', '#f08fb0', '#2f3e5a']
    for k in range(170):
        x = rnd.uniform(-75, 75); y = rnd.uniform(-6, 28)
        if _in_foot(x, y):
            continue
        z = -0.75 if y < shore(x) - 0.5 else sand_h(x, y)     # waist-deep swimmers in the shallows
        MP.person('p%d' % k, (x, y, z), rnd.uniform(0, 6.28), shirt=shirts[k % len(shirts)], pants=['#2f3e5a', '#e8e4da', '#3f6fa8'][k % 3],
                  skin=['#e8b896', '#c98e64', '#8a5a3c', '#f1c9a5'][k % 4], sit=(k % 4 == 0 and y > 4))
    # ---------- pier with a carousel + lighthouse at the end (right) ----------
    P = G.root('pier', (24, 0, 0))
    deck = MT.solid('#a3784a', rough=0.95, name='pierdeck')
    G.box(P, 'deck', (4.0, 46, 0.3), deck, (0, -21, 1.2))
    for k in range(16):
        for sx in (-1.8, 1.8):
            G.cyl(P, 'post', 0.15, 3.2, MT.solid('#6e4c2e', name='post_m'), (sx, 1 - k * 3, -2.0), seg=6)
    for sx in (-2.0, 2.0):
        G.rod(P, (sx, 2, 2.2), (sx, -44, 2.2), 0.05, MT.solid('#f6f1e4', name='pierrail'), name='pr', seg=6)
    G.box(P, 'platform', (16, 14, 0.3), deck, (0, -50, 1.2))
    MP.carousel('carousel', (24, -48, 1.35), r=5.0)
    MP.lighthouse('lighthouse', (28.5, -55, 1.35), h=13)
    MP.kiosk('pier_kiosk', (19.5, -52, 1.35), rot=math.pi / 2)
    # ---------- beach life: volleyball, kiosks, lifeguard towers, floats, buoy line, jet skis, parasail ----------
    MP.volleyball('vb', (-46, 16, sand_h(-46, 16)), rot=0.1)
    for k, x in enumerate((-8, 10)):
        MP.kiosk('kiosk%d' % k, (x, 29.0, 0.6), rot=0.0, body=['#7fc3e0', '#f2b33d'][k], sign=['#f08fb0', '#f6f1e4'][k])
    for k, x in enumerate((-60, 0, 58)):
        MP.lifeguard_tower('lg%d' % k, (x, 6.5 + shore(x), sand_h(x, 6.5 + shore(x))), rot=0.0, body='#e8574a')
    for k in range(10):
        x = rnd.uniform(-55, 55); y = shore(x) - rnd.uniform(3, 12)
        MP.floatie('fl%d' % k, (x, y, 0.0), col=['#f08fb0', '#f2b33d', '#58b46a', '#ffffff'][k % 4])
    MP.buoy_line('buoys', (-70, -20), (70, -20), n=28)
    MP.jetski('js0', (-24, -34, 0.0), rot=math.radians(20), col='#2f8a6a')
    MP.jetski('js1', (6, -44, 0.0), rot=math.radians(160), col='#e2574c')
    MP.parasail('para', (18, -95, 0.05), rot=math.radians(200))
    # ---------- boats + cruise ship ----------
    MP.cruise_ship('cruise', (-6, -120, 0.0), rot=math.radians(8), L=64)
    for k, (bx, by) in enumerate([(-30, -40), (8, -30), (-14, -70), (40, -90), (-50, -100)]):
        if k % 2:
            MP.motorboat('mb%d' % k, (bx, by, 0.05), rnd.uniform(0, 6.28), L=4.5, stripe=['#e2574c', '#2f6b9a'][k % 2])
        else:
            MP.sailboat('sb%d' % k, (bx, by, 0.05), rnd.uniform(0, 6.28), L=6.5)
    # ---------- island peak on the horizon + clouds ----------
    I = G.root('island', (70, -520, 0))
    pts = [(math.cos(k * math.pi / 6) * 70 * (1 + 0.15 * math.sin(k * 2.7)), math.sin(k * math.pi / 6) * 35 * (1 + 0.15 * math.sin(k * 2.7)), 0) for k in range(12)]
    pts += [(10, 0, 42), (-18, 4, 30)]
    fs = [(k, (k + 1) % 12, 12) for k in range(6)] + [(k, (k + 1) % 12, 13) for k in range(6, 12)]
    me = bpy.data.meshes.new('peak'); me.from_pydata(pts, [], fs)
    ob = bpy.data.objects.new('peak', me); ob.parent = I; sc.collection.objects.link(ob)
    ob.data.materials.append(MT.solid('#6e8f7a', rough=1.0, name='island_m'))
    for k, (x, y, z, s) in enumerate([(-90, -260, 60, 22), (-20, -320, 75, 28), (60, -280, 66, 20), (120, -360, 80, 30), (-150, -380, 85, 26), (10, -450, 95, 34)]):
        MP.cloud('cloud%d' % k, (x, y, z), size=s * 1.4, seed=k)
    # ---------- light: bright late afternoon, warm, clear ----------
    M.sky([(0.5, '#eaf2f6'), (0.52, '#c9e0f2'), (0.6, '#9cc8ec'), (0.8, '#6eaee6'), (1.0, '#4f97dc')], strength=1.3)
    M.sun(38, 200, 5.0, (1.0, 0.9, 0.76))
    # silk camera: slow push forward over the rooftop, out between the towers
    return dict(cam=[(1, (-3, 122, 84), (0, -70, 0)),
                     (96, (-1.5, 115, 79), (0, -76, 1)),
                     (192, (0, 108, 74), (0, -82, 2))], lens=24)


FOOT = []


def _in_foot(x, y):
    return any(abs(x - fx) < hw and abs(y - fy) < hd for fx, fy, hw, hd in FOOT)


def _linear(ob):
    for fc in M._fcurves(ob.animation_data):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
