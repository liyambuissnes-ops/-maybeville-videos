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


WATER = [(0, '#a8ecdc'), (4, '#72d8d2'), (14, '#47bfd0'), (40, '#3399c6'), (140, '#2f8dc8'), (400, '#3a8cc6')]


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
    # ---------- foreground: rooftop resort deck, centred under the camera ----------
    resort(rnd)
    # ---------- near-side city blocks either side of the resort, busy roofs ----------
    for side in (-1, 1):
        for k, x in enumerate((45, 62, 79, 96, 113)):
            B = G.root('lowblk%d_%d' % (side, k), (side * x, 69, 0.55))
            hh = [17, 11, 20, 14, 23][(k + (side > 0)) % 5]
            MP.storefronts(B, 'lowblk%d_%d' % (side, k), 12, 18, ['#e8dfd0', '#efe2cf', '#e2d6c4', '#f0d9c8'][k % 4])
            G.box(B, 'upper', (11.6, 17.6, hh - 5), MP.window_grid('lowwin%d' % (k % 3), ['#8fb7d4', '#a3c2d8', '#7fa9cc'][k % 3], '#7fa3c0', ['#f3efe6', '#e8d8c4', '#f6f2ea'][k % 3]), (0, 0, 5 + (hh - 5) / 2))
            for z in range(8, int(hh), 3):
                G.box(B, 'ledge', (11.9, 17.9, 0.12), MT.solid('#f4f1ea', name='cornice'), (0, 0, z))
            roof_detail(B, 12, 18, hh, random.Random(k * 7 + side))
    for k in range(12):
        x = -66 + k * 12
        M.palm('plazapalm%d' % k, (x, 55.5, 0.62), h=5.5, lean=5, rot=k, seed=200 + k)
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
    # ---------- street furniture: lamps, benches, traffic lights at the zebra, bus stop; promenade crowd ----------
    pole = MT.solid('#4a5058', name='lamppole'); lampm = MT.solid('#fff4d6', name='lamphead')
    walk = [(-8, 29, 2.2, 2.2), (10, 29, 2.2, 2.2)]          # kiosks
    for k in range(-13, 14):
        x = k * 6.0 + 3.0
        if abs(x) > 80 or abs(x) < 7:
            continue
        for y, d in ((37.6, -1), (50.4, 1)):
            G.cyl(None, 'lamp', 0.08, 5.5, pole, (x, y, 0.62), seg=6)
            G.rod(None, (x, y, 6.1), (x, y - d * 1.2, 6.1), 0.05, pole, name='lamparm', seg=5)
            G.box(None, 'lamphd', (0.5, 0.35, 0.18), lampm, (x, y - d * 1.2, 6.0))
            walk.append((x, y, 0.3, 0.3))
        if k % 2:
            G.box(None, 'bench', (1.8, 0.5, 0.45), MT.solid('#8a6a46', name='bench'), (x, 32.0, 0.62 + 0.22))
            G.box(None, 'benchback', (1.8, 0.08, 0.5), MT.solid('#8a6a46', name='bench'), (x, 31.78, 0.62 + 0.7))
            walk.append((x, 32.0, 1.1, 0.5))
    for k in range(-13, 14):                                   # palms are at y 34.5 every 6 m (x from k*6)
        walk.append((k * 6.0, 34.5, 1.5, 0.9))
    for x in (-7.5, 7.5):
        for y in (37.4, 50.6):
            G.cyl(None, 'tlpole', 0.09, 4.2, pole, (x, y, 0.62), seg=6)
            G.box(None, 'tlhead', (0.35, 0.3, 1.0), MT.solid('#2a2e33', name='tlhead'), (x, y, 4.4))
            for j, c in enumerate(('#e2574c', '#f2b33d', '#58c46a')):
                G.box(None, 'tl', (0.2, 0.32, 0.2), MT.emission(c, 2.0 if j == (0 if x < 0 else 2) else 0.2, name='tl_%s_%d' % (c, j == (0 if x < 0 else 2))), (x, y, 4.75 - j * 0.32))
            walk.append((x, y, 0.4, 0.4))
    G.box(None, 'shelter_roof', (6.0, 1.8, 0.12), MT.solid('#e9edf0', name='shelter'), (-34, 36.2, 3.0))
    G.box(None, 'shelter_glass', (6.0, 0.06, 2.2), MT.solid('#a9c9dc', rough=0.4, name='railglass'), (-34, 35.4, 1.75))
    G.box(None, 'shelter_bench', (4.0, 0.5, 0.45), MT.solid('#8a6a46', name='bench'), (-34, 35.8, 0.85))
    walk.append((-34, 36.2, 3.3, 1.2))
    shirts = ['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea', '#58b46a', '#f08fb0', '#2f3e5a']
    n = 0
    for k in range(3000):
        if n >= 110:
            break
        if k % 3:
            x = rnd.uniform(-78, 78); y = rnd.uniform(31.4, 37.6)     # promenade
        else:
            x = rnd.uniform(-78, 78); y = rnd.uniform(50.4, 53.6)     # far sidewalk
        if any(abs(x - cx) < hw + 0.35 and abs(y - cy) < hd + 0.35 for cx, cy, hw, hd in walk) or _in_foot(x, y, 0.35):
            continue
        walk.append((x, y, 0.3, 0.3)); n += 1
        MP.person('walk%d' % n, (x, y, 0.62), rnd.choice((0.0, math.pi)) + rnd.uniform(-0.3, 0.3), shirt=shirts[n % 7],
                  pants=['#2f3e5a', '#e8e4da', '#3f6fa8'][n % 3], skin=['#e8b896', '#c98e64', '#8a5a3c', '#f1c9a5'][n % 4])
    # ---------- traffic (moving slowly in 4 lanes) ----------
    cols = ['#f2c230', '#f2c230', '#f6f3ea', '#d8352a', '#3f6fa8', '#f2c230', '#2f3e48', '#e8e4da']
    bus_x = -30
    for lane, (yl, dirn) in enumerate([(39.5, 1), (42.5, 1), (45.5, -1), (48.5, -1)]):
        for k in range(9):
            x0 = -90 + k * 20 + rnd.uniform(-4, 4) + lane * 5
            if lane == 2 and abs(x0 - bus_x) < 12:
                continue                                 # keep the bus's lane clear (no car inside the bus)
            c = cols[(k + lane) % len(cols)]
            ob = MP.car('car%d_%d' % (lane, k), (x0, yl, 0.6), 0 if dirn > 0 else 180, col=c, taxi=c == '#f2c230')
            ob.keyframe_insert('location', frame=1)
            ob.location.x += dirn * rnd.uniform(14, 22); ob.keyframe_insert('location', frame=192)
            _linear(ob)
    bo = MP.bus('bus0', (bus_x, 45.5, 0.6), 180, col='#d8352a', double=True)
    bo.keyframe_insert('location', frame=1); bo.location.x -= 16; bo.keyframe_insert('location', frame=192); _linear(bo)
    # ---------- the beach: umbrellas, towels, crowd ----------
    MP.volleyball('vb', (-18, 13, sand_h(-18, 13)), rot=4)
    FOOT.append((-18, 13, 5.4, 5.4))
    for k, x in enumerate((-8, 10)):
        MP.kiosk('kiosk%d' % k, (x, 29.0, 0.6), rot=0.0, body=['#7fc3e0', '#f2b33d'][k], sign=['#f08fb0', '#f6f1e4'][k])
        FOOT.append((x, 29.0, 2.2, 2.2))
    for k, x in enumerate((-28, 2, 36)):
        MP.lifeguard_tower('lg%d' % k, (x, 6.5 + shore(x), sand_h(x, 6.5 + shore(x))), rot=0.0, body='#e8574a')
        FOOT.append((x, 6.5 + shore(x), 2.0, 2.0))
    FOOT.append((24, -21, 2.6, 23.5))                     # pier
    ucols = ['#e2574c', '#f2b33d', '#3f8fd2', '#f08fb0', '#ffffff', '#58b46a', '#9b6fd0']
    n = 0
    for k in range(400):
        if n >= 120:
            break
        x = rnd.uniform(-72, 72); y = rnd.uniform(4.5, 27.5); z = sand_h(x, y)
        if y < shore(x) + 3 or _in_foot(x, y, 2.1):
            continue
        FOOT.append((x, y, 2.0, 2.0)); n += 1
        c = ucols[k % len(ucols)]
        tc = ucols[(k + 3) % len(ucols)]
        MP.beach_umbrella('umb%d' % k, (x, y, z), rnd.uniform(0, 360), c, ['#f8f5ee', '#f8f5ee', '#f2b33d', '#f8f5ee', '#3f8fd2', '#f8f5ee', '#f8f5ee'][k % 7] if c != '#ffffff' else '#3f8fd2', towel=tc, chair=k % 3 == 0)
    shirts = ['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea', '#58b46a', '#f08fb0', '#2f3e5a']
    n = 0
    for k in range(3000):
        if n >= 300:
            break
        x = rnd.uniform(-75, 75); y = rnd.uniform(-8, 28.5)
        if _in_foot(x, y, 0.35):
            continue
        FOOT.append((x, y, 0.3, 0.3)); n += 1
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
    for k, (bx, by) in enumerate([(-60, -160), (30, -180), (-35, -230), (75, -150), (-90, -260), (110, -240), (-10, -300), (50, -340)]):
        if k % 3 == 1:
            MP.motorboat('mbf%d' % k, (bx, by, 0.05), rnd.uniform(0, 6.28), L=6.0, stripe=['#e2574c', '#2f6b9a', '#f2b33d'][k % 3])
        else:
            MP.sailboat('sbf%d' % k, (bx, by, 0.05), rnd.uniform(0, 6.28), L=rnd.uniform(6.5, 9.0), sail=['#ffffff', '#ffffff', '#f6e3c4'][k % 3])
    # ---------- island peak on the horizon + clouds ----------
    island('island', 90, -600, 95, 45, 46, 1.0)
    island('islet', -190, -720, 50, 22, 18, 4.0)
    for k, (x, y, z, sz) in enumerate([(-120, -520, 150, 40), (-10, -640, 175, 52), (120, -560, 160, 44), (230, -700, 190, 50),
                                      (-240, -700, 185, 46), (60, -820, 210, 60), (-160, -320, 120, 26), (150, -300, 128, 24)]):
        MP.cloud_soft('cloud%d' % k, (x, y, z), size=sz, seed=k)
    # ---------- light: bright late afternoon, warm, clear ----------
    M.light([(0.5, '#a8d4f0'), (0.508, '#7fc0ee'), (0.535, '#4fa3e6'), (0.6, '#2f86d8'), (1.0, '#1f6ccc')], 38, 200, col=(1.0, 0.9, 0.76), shade_az=200)
    sc.cycles.volume_bounces = 2
    # silk camera: slow push forward over the rooftop, out between the towers
    return dict(cam=[(1, (0, 130, 106), (0, -78, 0)),
                     (96, (0, 123, 101.5), (0, -81, 1)),
                     (192, (0, 116, 97), (0, -84, 2))], lens=22)


FOOT = []


def _in_foot(x, y, m=0.0):
    return any(abs(x - fx) < hw + m and abs(y - fy) < hd + m for fx, fy, hw, hd in FOOT)


def _linear(ob):
    for fc in M._fcurves(ob.animation_data):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'


# ---------- rooftop resort (foreground, centred under the camera) ----------
RW, RD, RH = 64.0, 40.0, 14.0          # resort block: x -32..32, y 60..100, roof top z 14.4


def _free(occ, x, y, r):
    return all(abs(x - cx) > hw + r or abs(y - cy) > hd + r for cx, cy, hw, hd in occ)


def resort(rnd):
    R = G.root('resort', (0, 80, 0.55))
    occ = []                                         # (cx, cy, half-w, half-d) of everything on the deck (local)
    MP.storefronts(R, 'resort', RW, RD, '#efe4d2')
    G.box(R, 'block', (RW - 0.4, RD - 0.4, RH - 5), MP.window_grid('resort_win', '#8fbcd8', '#7aa9c9', '#f5efe4', cols=2.2, rows=3.0), (0, 0, 5 + (RH - 5) / 2))
    for z in (8, 11):
        G.box(R, 'ledge', (RW, RD, 0.14), MT.solid('#f4f1ea', name='cornice'), (0, 0, z))
    Z = RH + 0.4
    G.box(R, 'deck', (RW + 0.4, RD + 0.4, 0.4), MT.solid('#e3d6bf', rough=0.95, name='roofdeck'), (0, 0, RH + 0.2))
    # timber deck around the pool, plank lines
    G.box(R, 'timber', (44, 22, 0.06), MT.solid('#c39a6b', rough=0.95, name='timber'), (0, -6, Z + 0.03))
    for k in range(44):
        G.box(R, 'plank', (0.05, 22, 0.065), MT.solid('#a87f55', rough=0.95, name='plankline'), (-21.5 + k, -6, Z + 0.035))
    # main pool: white rim, deep + shallow water, mosaic stripe, steps
    px, py, pw, pd = 0.0, -6.0, 28.0, 9.0
    rimm = MT.solid('#f7f3ea', name='poolrim')
    for (cx, cy, sx, sy) in ((px, py - pd / 2 - 0.35, pw + 1.4, 0.7), (px, py + pd / 2 + 0.35, pw + 1.4, 0.7),
                             (px - pw / 2 - 0.35, py, 0.7, pd), (px + pw / 2 + 0.35, py, 0.7, pd)):
        G.box(R, 'rim', (sx, sy, 0.3), rimm, (cx, cy, Z + 0.15))
    G.box(R, 'water', (pw, pd, 0.2), MT.solid('#3fc0da', rough=0.6, name='poolwater'), (px, py, Z))
    G.box(R, 'shallow', (6, pd, 0.2), MT.solid('#7ad9e6', rough=0.6, name='poolshallow'), (px + pw / 2 - 3, py, Z + 0.005))
    G.box(R, 'mosaic', (pw - 8, 0.3, 0.2), MT.solid('#2a8fb8', rough=0.6, name='poolmosaic'), (px - 3.5, py, Z + 0.006))
    for k in range(3):
        G.box(R, 'step', (0.6, 3.0, 0.2), rimm, (px + pw / 2 - 0.3 - k * 0.6, py + 2, Z - 0.05 - k * 0.12))
    occ.append((px, py, pw / 2 + 0.7, pd / 2 + 0.7))
    for k in range(6):                               # swimmers (waist deep) + floats
        x = px - 11 + k * 4.2 + rnd.uniform(-1, 1); y = py + rnd.uniform(-3, 3)
        MP.person('swim%d' % k, (x, y, Z - 0.95), rnd.uniform(0, 6.28), shirt=['#e2574c', '#3f8fd2', '#f08fb0'][k % 3], skin=['#e8b896', '#c98e64', '#8a5a3c'][k % 3])
    for k, (x, y) in enumerate(((px - 9, py + 2.5), (px + 3, py - 2.8), (px + 8, py + 2.6))):
        MP.floatie('pfl%d' % k, (x, y, Z - 0.02), col=['#f08fb0', '#f2b33d', '#58b46a'][k])
    # hot tub (round) at the right end
    G.cyl(R, 'tubrim', 2.6, 0.45, rimm, (19.5, -6, Z), seg=24)
    G.cyl(R, 'tubwater', 2.1, 0.47, MT.solid('#8be0ea', rough=0.6, name='tubwater'), (19.5, -6, Z), seg=24)
    occ.append((19.5, -6, 2.7, 2.7))
    for k in range(3):
        a = k * 2.1 + 0.4
        MP.person('tub%d' % k, (19.5 + math.cos(a) * 1.5, -6 + math.sin(a) * 1.5, Z - 0.9), a + math.pi, shirt='#f08fb0', skin=['#f1c9a5', '#c98e64', '#e8b896'][k])
    # loungers + square parasols: sea-side row and town-side row
    loung = MT.solid('#f6f1e4', name='lounger'); towel = ['#e2574c', '#3f8fd2', '#f2b33d', '#58b46a']
    pcol = ['#f6f1e4', '#e2574c', '#f6f1e4', '#3f8fd2']
    for row, (y, fl) in enumerate(((-14.2, 1), (1.6, -1))):
        for k in range(12):
            x = -19.25 + k * 3.5
            if row == 1 and abs(x) < 4:
                continue
            lx = x - 0.7
            for j, xx in enumerate((lx, lx + 1.3)):
                G.box(R, 'lounger', (0.75, 2.0, 0.3), loung, (xx, y, Z + 0.2), bevel=0.05)
                G.box(R, 'backrest', (0.75, 0.7, 0.06), loung, (xx, y + fl * 0.75, Z + 0.55), rot=(math.radians(-35 * fl), 0, 0))
                G.box(R, 'ltowel', (0.55, 1.4, 0.03), MT.solid(towel[(k + j) % 4], name='ltowel_%d' % ((k + j) % 4)), (xx, y - fl * 0.1, Z + 0.37))
                if (k + j) % 3 == 0:                 # sunbather lying on the lounger
                    P = MP.person('sun%d_%d_%d' % (row, k, j), (xx, y + fl * 0.55, Z + 0.42), 0, shirt=towel[(k + j + 1) % 4], skin=['#e8b896', '#c98e64', '#8a5a3c', '#f1c9a5'][k % 4], sit=True)
                    P.rotation_euler = (math.radians(90 * fl), 0, 0); P.location.z = Z + 0.55
            G.cyl(R, 'ppole', 0.05, 2.4, MT.solid('#8a6a46', name='ppole'), (x + 0.6, y, Z), seg=6)
            G.cyl(R, 'parasol', 1.55, 0.5, MT.solid(pcol[k % 4], rough=0.9, name='parasol_%d' % (k % 4)), (x + 0.6, y, Z + 2.1), r2=0.06, seg=4, rot=(0, 0, math.pi / 4), smooth=False)
            occ.append((x + 0.0, y, 1.6, 1.2))
    # pool bar (round, thatched), stools, drinkers
    bx, by = 0.0, 5.0
    G.cyl(R, 'barcounter', 2.8, 1.1, MT.solid('#f2ece0', name='barcounter'), (bx, by, Z), seg=20)
    G.cyl(R, 'bartop', 3.0, 0.1, MT.solid('#8a6a46', name='bartop'), (bx, by, Z + 1.1), seg=20)
    G.cyl(R, 'barinner', 2.0, 1.25, MT.solid('#d8c4a0', name='barinner'), (bx, by, Z + 0.01), seg=20)
    for k in range(6):
        a = k * math.pi / 3
        G.cyl(R, 'barpost', 0.08, 2.9, MT.solid('#8a6a46', name='ppole'), (bx + math.cos(a) * 2.6, by + math.sin(a) * 2.6, Z), seg=6)
    G.cyl(R, 'thatch', 4.0, 1.6, MT.solid('#d1ac6c', rough=1.0, name='thatch'), (bx, by, Z + 2.9), r2=0.2, seg=10, smooth=False)
    G.cyl(R, 'thatch2', 4.1, 0.35, MT.solid('#b8904f', rough=1.0, name='thatch2'), (bx, by, Z + 2.75), r2=3.9, seg=10, smooth=False)
    for k in range(9):
        a = k * 2 * math.pi / 9 + 0.3
        G.cyl(R, 'stool', 0.22, 0.75, MT.solid('#3f8fd2', name='stool'), (bx + math.cos(a) * 3.5, by + math.sin(a) * 3.5, Z), seg=8)
        if k % 2 == 0:
            MP.person('bar%d' % k, (bx + math.cos(a) * 3.5, by + math.sin(a) * 3.5, Z + 0.1), a + math.pi, shirt=towel[k % 4], skin=['#e8b896', '#8a5a3c', '#f1c9a5'][k % 3], sit=True)
    MP.person('barman', (bx + 0.6, by - 1.2, Z), 1.0, shirt='#f6f3ea', pants='#2f3e48')
    occ.append((bx, by, 4.1, 4.1))
    # cabanas along the town side (striped roofs, curtains, daybeds)
    for k, x in enumerate((-24, -16, 16, 24)):
        y = 13.5; c = ['#e2574c', '#3f8fd2', '#58b46a', '#f2b33d'][k]
        for sx in (-1.6, 1.6):
            for sy in (-1.6, 1.6):
                G.cyl(R, 'cpost', 0.08, 2.8, MT.solid('#f6f1e4', name='cpost'), (x + sx, y + sy, Z), seg=6)
        for j in range(5):
            G.box(R, 'croof', (0.72, 3.6, 0.12), MT.solid(c if j % 2 else '#f8f5ee', name='croof_%s' % (c if j % 2 else 'w')), (x - 1.44 + j * 0.72, y, Z + 2.9))
        G.box(R, 'daybed', (2.8, 2.6, 0.5), MT.solid('#f6f1e4', name='daybed'), (x, y, Z + 0.25), bevel=0.08)
        G.box(R, 'cushion', (2.4, 0.4, 0.5), MT.solid(c, name='cush_%s' % c), (x, y + 1.0, Z + 0.7), bevel=0.1)
        for sx in (-1.75, 1.75):
            G.box(R, 'curtain', (0.08, 0.9, 2.5), MT.solid('#fbf8f0', rough=1.0, name='curtain'), (x + sx, y + 1.2, Z + 1.4))
        MP.person('cab%d' % k, (x - 0.5, y, Z + 0.5), 0.2, shirt=towel[(k + 2) % 4], sit=True)
        occ.append((x, y, 2.0, 2.0))
    # planters with palms + shrubs on both sides and along the town edge
    plm = MT.solid('#b8865a', name='planter'); soil = MT.solid('#6a8f3e', rough=1.0, name='plantbed')
    leaf = [MT.solid(h, rough=0.95, name='shrub_%s' % h) for h in ('#5d9a44', '#4c8a3c', '#78ad4e')]
    for sx in (-1, 1):
        G.box(R, 'planterL', (3.0, 30, 0.8), plm, (sx * 29.5, -3, Z + 0.4))
        G.box(R, 'bed', (2.6, 29.6, 0.82), soil, (sx * 29.5, -3, Z + 0.41))
        occ.append((sx * 29.5, -3, 1.6, 15.2))
        for k in range(5):
            M.palm('rpalm%d_%d' % (sx, k), (sx * 29.5, 80 - 15 + k * 6.5, 0.55 + Z + 0.8), h=rnd.uniform(4.5, 5.8), lean=rnd.uniform(3, 8), rot=rnd.uniform(0, 6.28), seed=300 + k * 3 + sx)
        for k in range(14):
            b = G.ball(R, 'shrub', rnd.uniform(0.6, 0.95), leaf[k % 3], (sx * 29.5 + rnd.uniform(-0.6, 0.6), -17 + k * 2.1, Z + 1.0), seg=10, rings=7)
            b['facet_deg'] = 40
    # service corner: lift/stair core + plant room with AC units, water tanks (town-side corners)
    G.box(R, 'core', (7, 5, 3.2), MT.solid('#ece5d8', name='core'), (-8, 15.5, Z + 1.6))
    G.box(R, 'coreglass', (5, 0.06, 2.2), MP.window_grid('coreglass', '#5f93bd', '#4f86b5', '#eef2f4', cols=1.2, rows=2.4), (-8, 12.97, Z + 1.5))
    occ.append((-8, 15.5, 3.6, 2.6))
    roof_detail(R, 12, 6, RH + 0.4, random.Random(5), at=(8, 16), floor=False)
    occ.append((8, 16, 6.2, 3.2))
    # flower boxes along the sea-side balustrade (gaps for people at the rail)
    flw = [MT.solid(h, rough=0.95, name='flower_%s' % h) for h in ('#f08fb0', '#f2b33d', '#e2574c', '#f6f3ea')]
    for k in range(8):
        x = -26 + k * 7.4
        G.box(R, 'fbox', (4.2, 1.0, 0.6), plm, (x, -19.2, Z + 0.3))
        G.box(R, 'fbed', (3.9, 0.8, 0.62), soil, (x, -19.2, Z + 0.31))
        for j in range(5):
            b = G.ball(R, 'flower', 0.32, flw[(k + j) % 4], (x - 1.6 + j * 0.8, -19.2, Z + 0.75), seg=8, rings=6); b['facet_deg'] = 40
        occ.append((x, -19.2, 2.2, 0.6))
    # glass balustrade round the edge
    glassr = MT.solid('#b4d3e4', rough=0.4, name='railglass'); railm = MT.solid('#eef0f2', name='roofrail')
    for (cx, cy, sx, sy) in ((0, -RD / 2, RW, 0.06), (0, RD / 2, RW, 0.06), (-RW / 2, 0, 0.06, RD), (RW / 2, 0, 0.06, RD)):
        G.box(R, 'glassrail', (sx, sy, 1.1), glassr, (cx, cy, Z + 0.55))
        G.box(R, 'railtop', (sx + 0.06, sy + 0.06, 0.08), railm, (cx, cy, Z + 1.12))
    # people walking about the deck (never inside anything)
    shirts = ['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea', '#58b46a', '#f08fb0', '#2f3e5a']
    n = 0
    while n < 34:
        x = rnd.uniform(-27, 27); y = rnd.uniform(-19, 18.5)
        if not _free(occ, x, y, 0.45):
            continue
        occ.append((x, y, 0.3, 0.3))
        MP.person('deck%d' % n, (x, y, Z), rnd.uniform(0, 6.28), shirt=shirts[n % 7], pants=['#2f3e5a', '#e8e4da', '#3f6fa8'][n % 3],
                  skin=['#e8b896', '#c98e64', '#8a5a3c', '#f1c9a5'][n % 4])
        n += 1
    return R


def roof_detail(B, W, D, z, rnd, at=(0, 0), floor=True):
    """busy flat roof: parapet, AC units with fan discs, a water tank on legs, solar rows or a little garden"""
    ox, oy = at
    gray = MT.solid('#c9c2b4', name='lowroof'); unit = MT.solid('#d4d8dc', name='acunit'); fan = MT.solid('#5c636a', name='acfan')
    if floor:
        G.box(B, 'roof', (W, D, 0.3), gray, (ox, oy, z + 0.15))
        for (cx, cy, sx, sy) in ((0, -D / 2, W, 0.25), (0, D / 2, W, 0.25), (-W / 2, 0, 0.25, D), (W / 2, 0, 0.25, D)):
            G.box(B, 'parapet', (sx, sy, 0.8), MT.solid('#f2ede4', name='parapet'), (ox + cx, oy + cy, z + 0.55))
        z += 0.3
    for k in range(min(rnd.randint(3, 5), int((W - 5) // 1.9))):
        x = ox - W / 2 + 1.5 + k * 1.9; y = oy + D / 2 - 1.6
        G.box(B, 'ac', (1.5, 1.2, 0.9), unit, (x, y, z + 0.45), bevel=0.06)
        G.cyl(B, 'acfan', 0.45, 0.04, fan, (x, y, z + 0.9), seg=12)
    tx, ty = ox + W / 2 - 2.0, oy + D / 2 - 2.2
    for sx in (-0.7, 0.7):
        for sy in (-0.7, 0.7):
            G.cyl(B, 'tleg', 0.07, 1.6, MT.solid('#8a8f94', name='tankleg'), (tx + sx, ty + sy, z), seg=6)
    G.cyl(B, 'tank', 1.1, 1.8, MT.solid(['#7aa0b8', '#c9b28a', '#a9b0b6'][rnd.randint(0, 2)], name='rooftank'), (tx, ty, z + 1.6), seg=14)
    G.cyl(B, 'tcap', 1.15, 0.5, MT.solid('#8a8f94', name='tankcap'), (tx, ty, z + 3.4), r2=0.1, seg=14, smooth=False)
    if not floor:
        return
    if rnd.random() < 0.5:                           # solar rows
        for k in range(3):
            G.box(B, 'solar', (W * 0.55, 1.2, 0.06), MT.solid('#2f4a6e', rough=0.5, name='solar'), (ox - W * 0.1, oy - D / 2 + 2 + k * 1.8, z + 0.5), rot=(math.radians(-20), 0, 0))
    else:                                            # roof garden: deck, beds, little trees, a table + people
        G.box(B, 'gdeck', (W * 0.6, D * 0.4, 0.06), MT.solid('#c39a6b', name='timber'), (ox - W * 0.1, oy - D * 0.2, z + 0.03))
        for k in range(3):
            G.ball(B, 'gtree', 0.9, MT.solid('#5d9a44', rough=0.95, name='shrub_#5d9a44'), (ox - W * 0.35, oy - D * 0.35 + k * 1.8, z + 0.9), seg=10, rings=7)
        G.cyl(B, 'gtable', 0.6, 0.75, MT.solid('#f6f1e4', name='daybed'), (ox, oy - D * 0.2, z), seg=12)
        G.cyl(B, 'gumb', 1.4, 0.4, MT.solid('#e2574c', name='parasol_1'), (ox, oy - D * 0.2, z + 2.1), r2=0.05, seg=8, smooth=False)
        G.cyl(B, 'gpole', 0.04, 2.1, MT.solid('#8a6a46', name='ppole'), (ox, oy - D * 0.2, z), seg=6)


def island(name, cx, cy, rx, ry, h, seed):
    def hgt(x, y):
        r = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
        n = noise.noise(Vector((x * 0.03 + seed, y * 0.03, 0.5)))
        base = max(0.0, 1.0 - r * (1 + 0.2 * n))
        return -1.2 + 2.0 * min(1, base * 6) + h * base ** 1.6 * (1 + 0.3 * n)

    def col(x, y, z):
        if z < 1.0:
            return '#e8d6a8'
        if z > h * 0.75:
            return M.jitter('#9a9488', x, y, 0.05)
        return M.jitter('#4f7f45' if noise.noise(Vector((x * 0.05, y * 0.05, seed))) > 0.1 or z > h * 0.4 else '#6fa35a', x, y, 0.06)
    return M.grid_mesh(name, cx - rx * 1.1, cx + rx * 1.1, cy - ry * 1.1, cy + ry * 1.1, 70, hgt, col)
