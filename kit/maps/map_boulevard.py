"""Map 2: Seaside Boulevard. Layout idea from the user's reference reel 2 (own models + colours, nothing copied):
camera high over the middle of a long straight boulevard, looking down its length.
Left: palm promenade, beach, sea (sailboats, wind turbines far out, a green headland with a village).
Middle: 4 traffic lanes + a grass tram median with rails, overhead wire poles, a tram and a red double-decker.
Right: a wall of towers (mixed shapes) with side streets, street trees, lamps, shops.
End: a plaza with a fountain roundabout and a big domed brick hotel closing the view; skyline + hills behind.
Camera: one slow silk push down the boulevard, 8 s. Note: G.root rot is in DEGREES."""
import math, random
import bpy
from mathutils import Vector, noise
import map_common as M
import mats as MT, geo as G
import map_props as MP
from map_beach import roof_detail, island

TITLE = 'Seaside Boulevard'
END = -320.0                      # the boulevard ends at the plaza here
HX, HY = 150.0, -500.0             # headland village (sea, far left)


def shore(y):
    return 44 + 3.0 * math.sin(y / 23.0) + 1.5 * math.sin(y / 9.1)


WATER = [(-2, '#b4efe0'), (3, '#7cdcd4'), (12, '#4cc2d2'), (40, '#3399c6'), (160, '#2f8dc8'), (600, '#3a8cc6')]


def water_col(x, y, z):
    return M.mix(WATER, x - shore(y) + 2.5 * noise.noise(Vector((x * 0.04, y * 0.04, 7.0))))


def sand_h(x, y):
    d = shore(y) - x
    return -0.6 if d < -3 else (d + 3) * 0.05 - 0.6 if d < 15 else 0.3


def sand_col(x, y, z):
    d = shore(y) - x
    if d < 0:
        return '#d9c79a'
    if d < 1.5:
        return '#d6bf8e'
    return M.jitter('#f1ddb0', x, y, 0.03)


def build():
    rnd = random.Random(22)
    sc = bpy.context.scene
    # ---------------- ground ----------------
    M.grid_mesh('water', 30, 700, -1300, 220, 180, lambda x, y: 0.0, water_col, mat=M.vcol_mat('water_m', 0.95), smooth_col=True)
    M.flat('far_sea', [(695, 220), (5000, 220), (5000, -6000), (695, -6000)], -0.02, '#3a8cc6')
    M.flat('far_sea2', [(30, -1295), (700, -1295), (700, -6000), (30, -6000)], -0.02, '#3a8cc6')
    M.grid_mesh('sand', 21, 62, END - 30, 220, 24, sand_h, sand_col)
    M.strip('foam', [(shore(y) + 0.3, y) for y in range(220, int(END) - 31, -1)], 0.5, 0.04, '#f8f6ee')
    M.strip('foam2', [(shore(y) + 3.0 + 0.5 * math.sin(y / 4), y) for y in range(220, int(END) - 31, -1)], 0.3, 0.03, '#d4f2ea')
    M.flat('city', [(-2500, 220), (21, 220), (21, -3000), (-2500, -3000)], 0.55, '#d4ccbd')
    M.flat('road', [(-12, 220), (12, 220), (12, END), (-12, END)], 0.6, '#5a5f66')
    M.flat('median', [(-3.6, 220), (3.6, 220), (3.6, END), (-3.6, END)], 0.64, '#79a957')
    for tx in (-1.8, 1.8):
        M.flat('ballast', [(tx - 1.1, 220), (tx + 1.1, 220), (tx + 1.1, END), (tx - 1.1, END)], 0.66, '#a59a8a')
        for sx in (-0.72, 0.72):
            G.box(None, 'rail', (0.09, 220 - END, 0.12), MT.solid('#8c9096', rough=0.5, name='rail'), (tx + sx, (220 + END) / 2, 0.72))
        for k in range(0, 260):
            y = 140 - k * 1.0
            G.box(None, 'sleeper', (2.0, 0.24, 0.05), MT.solid('#7a6a58', name='sleeper'), (tx, y, 0.685))
    for k in range(int((220 - END) / 30)):                        # overhead-wire poles + wires on the median
        y = 200 - k * 30
        G.cyl(None, 'ocpole', 0.14, 7.0, MT.solid('#5c636a', name='ocpole'), (0, y, 0.64), seg=8)
        G.rod(None, (-2.6, y, 6.6), (2.6, y, 6.6), 0.06, MT.solid('#5c636a', name='ocpole'), name='ocarm', seg=6)
    for tx in (-1.8, 1.8):
        G.rod(None, (tx, 220, 6.5), (tx, END, 6.5), 0.025, MT.solid('#2a2e33', name='wire'), name='wire', seg=4)
    white = MT.solid('#f4f1e6', name='roadline'); yel = MT.solid('#f2c230', name='roadyel')
    for lx in (-8.4, 8.4):
        for k in range(int((220 - END) / 6)):
            G.box(None, 'dash', (0.16, 2.6, 0.02), white, (lx, 220 - k * 6, 0.61))
    for lx in (-3.75, 3.75):
        G.box(None, 'edge', (0.16, 220 - END, 0.02), yel, (lx, (220 + END) / 2, 0.61))
    M.flat('sidewalk_r', [(-18.5, 220), (-12, 220), (-12, END), (-18.5, END)], 0.62, '#cfc8ba')
    M.flat('promenade', [(12, 220), (21, 220), (21, END), (12, END)], 0.62, '#e8e1d2')
    for k in range(int((220 - END) / 4)):                          # promenade paving bands
        G.box(None, 'pave', (9, 0.15, 0.01), MT.solid('#d8cfbd', name='pave'), (16.5, 220 - k * 4, 0.625))
    G.box(None, 'seawall', (0.6, 220 - END, 0.9), MT.solid('#efe9dc', name='seawall'), (21.3, (220 + END) / 2, 0.45))
    # ---------------- right side: wall of towers in blocks, side streets between ----------------
    occ_side = []                                                 # sidewalk props (x, y, hw, hd)
    occ_prom = []
    streets = []
    y = 150.0; blocks = []
    while y > END + 40:
        L = rnd.uniform(32, 46)
        blocks.append((y, y - L)); y -= L
        streets.append(y - 7); y -= 14
    gl = ['#7fa9cc', '#6f9cc6', '#8db3d2', '#5f97c8', '#9cc0d8', '#79a6c4']
    walls = ['#f4ede1', '#efe2cf', '#e8dfd0', '#f2e6dc', '#e9e4da']
    for bi, (y0, y1) in enumerate(blocks):
        L = y0 - y1; cy = (y0 + y1) / 2
        # front row: one or two buildings per block
        n = 1 if L < 38 else 2
        seg = L / n
        for j in range(n):
            yy = y0 - seg * (j + 0.5); w = seg - 5.0
            kind = (bi * 2 + j) % 5
            h = rnd.uniform(34, 92) * (0.75 if abs(yy) < 60 else 1.0)
            if kind == 1 and w >= 16:
                d = 16; MP.balcony_hotel('fh%d_%d' % (bi, j), (-21 - d / 2 - 1.5, yy, 0.55), w=min(w, 22), d=d, floors=int(h / 3.2), rot=90,
                                         wall=walls[bi % 5], accent=['#e07a5f', '#5fa8a0', '#e8b94a'][bi % 3])
            elif kind == 3:
                r = min(w / 2 - 1, 10.5); MP.round_tower('fr%d_%d' % (bi, j), (-20.5 - r - 1, yy, 0.55), r=r, h=h, glass=gl[bi % 6])
            else:
                d = rnd.uniform(16, 22)
                MP.tower('ft%d_%d' % (bi, j), (-21 - d / 2, yy, 0.55), d, w, h, glass=gl[(bi + j) % 6], frame=['#eef0ee', '#f4eadc', '#e6e9ec'][kind % 3], setback=kind != 4)
        # back rows (fill the skyline, no empty ground between)
        for row, bx in enumerate((-62, -98, -136, -176)):
            for j in range(2):
                yy = y0 - L * (0.25 + 0.5 * j); w = L * 0.5 - 6
                h = rnd.uniform(28, 110) if row < 2 else rnd.uniform(40, 130)
                MP.tower('bt%d_%d_%d' % (bi, row, j), (bx, yy, 0.55), rnd.uniform(18, 26), w, h, glass=gl[(bi + row + j) % 6],
                         frame=['#eef0ee', '#f4eadc', '#e6e9ec'][(row + j) % 3], setback=(bi + j + row) % 2 == 0)
    for sy in streets:                                             # side streets (zebra at the mouth, lights, waiting cars)
        M.flat('sidestreet', [(-1500, sy - 5), (-12, sy - 5), (-12, sy + 5), (-1500, sy + 5)], 0.6, '#5a5f66')
        for k in range(6):
            G.box(None, 'zebra', (5.6, 0.9, 0.02), white, (-15.2, sy - 4 + k * 1.6, 0.63))
        for k in range(8):
            G.box(None, 'zebra', (1.2, 4.0, 0.02), white, (-10.8 + k * 3.1, sy, 0.62))
        occ_side.append((-15.2, sy, 3.3, 5.5))
        for j, cx in enumerate((-24, -31)):
            MP.car('sc%d_%d' % (int(sy), j), (cx, sy - 2.5, 0.6), 0, col=['#f2c230', '#3f6fa8', '#e8e4da', '#d8352a'][(j + int(sy)) % 4])
        for (x, yy) in ((-12.6, sy - 6), (-12.6, sy + 6), (12.6, sy - 6)):
            traffic_light((x, yy), green=(x > 0)); (occ_side if x < 0 else occ_prom).append((x, yy, 0.4, 0.4))
    # street trees + lamps on the right sidewalk, lamps + palms + benches on the promenade
    for k in range(int((220 - END) / 12)):
        y = 200 - k * 12
        if any(abs(y - sy) < 8 for sy in streets):
            continue
        street_tree((-16.2, y), rnd); occ_side.append((-16.2, y, 0.6, 0.6))
        if all(abs(y + 6 - sy) > 7.5 for sy in streets):
            lamp((-12.6, y + 6), 1); occ_side.append((-12.6, y + 6, 0.3, 0.3))
    for k in range(int((220 - END) / 8)):
        y = 216 - k * 8
        M.palm('ppalm%d' % k, (20.0, y, 0.62), h=rnd.uniform(6, 7.5), lean=rnd.uniform(3, 9), rot=rnd.uniform(0, 6.28), seed=k + 500)
        occ_prom.append((20.0, y, 0.9, 0.9))
        if k % 2:
            if all(abs(y - 4 - (sy - 6)) > 1.5 for sy in streets):
                lamp((12.6, y - 4), -1); occ_prom.append((12.6, y - 4, 0.3, 0.3))
        else:
            G.box(None, 'bench', (0.5, 1.8, 0.45), MT.solid('#8a6a46', name='bench'), (19.0, y - 4, 0.84))
            G.box(None, 'benchback', (0.08, 1.8, 0.5), MT.solid('#8a6a46', name='bench'), (19.3, y - 4, 1.32))
            occ_prom.append((19.0, y - 4, 0.5, 1.1))
    for k, y in enumerate((60, -40, -150, -260, -360)):
        MP.kiosk('pk%d' % k, (16.5, y, 0.62), rot=90, body=['#7fc3e0', '#f2b33d', '#f08fb0'][k % 3], sign=['#f08fb0', '#f6f1e4', '#58b46a'][k % 3])
        occ_prom.append((16.5, y, 2.4, 2.4))
    shirts = ['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea', '#58b46a', '#f08fb0', '#2f3e5a']
    skins = ['#e8b896', '#c98e64', '#8a5a3c', '#f1c9a5']
    _crowd(rnd, 'pw', 260, (12.5, 21.0), (215, END + 10), occ_prom, 0.62, shirts, skins)
    _crowd(rnd, 'sw', 200, (-18.2, -12.6), (215, END + 10), occ_side, 0.62, shirts, skins)
    # ---------------- beach ----------------
    foot = []
    for k, y in enumerate((120, 20, -90, -200, -310)):
        x = shore(y) - 7
        MP.lifeguard_tower('lg%d' % k, (x, y, sand_h(x, y)), rot=-90, body='#e8574a'); foot.append((x, y, 2.2, 2.2))
    for k, y in enumerate((70, -250)):
        MP.volleyball('vb%d' % k, (32, y, sand_h(32, y)), rot=90); foot.append((32, y, 5.4, 5.4))
    ucols = ['#e2574c', '#f2b33d', '#3f8fd2', '#f08fb0', '#ffffff', '#58b46a', '#9b6fd0']
    n = 0
    for k in range(3000):
        if n >= 260:
            break
        y = rnd.uniform(END + 5, 215); x = rnd.uniform(24.0, shore(y) - 4)
        if any(abs(x - cx) < hw + 2.1 and abs(y - cy) < hd + 2.1 for cx, cy, hw, hd in foot):
            continue
        foot.append((x, y, 2.0, 2.0)); n += 1
        c = ucols[k % 7]; z = sand_h(x, y)
        tc = ucols[(k + 3) % 7]
        MP.beach_umbrella('umb%d' % n, (x, y, z), rnd.uniform(0, 360), c, ['#f8f5ee', '#f8f5ee', '#f2b33d', '#f8f5ee', '#3f8fd2', '#f8f5ee', '#f8f5ee'][k % 7] if c != '#ffffff' else '#3f8fd2', towel=tc, chair=k % 3 == 0)
    n = 0
    for k in range(6000):
        if n >= 520:
            break
        y = rnd.uniform(END + 5, 215); x = rnd.uniform(23, shore(y) + 12)
        if any(abs(x - cx) < hw + 0.35 and abs(y - cy) < hd + 0.35 for cx, cy, hw, hd in foot):
            continue
        foot.append((x, y, 0.3, 0.3)); n += 1
        z = -0.75 if x > shore(y) + 0.5 else sand_h(x, y)
        MP.person('bp%d' % n, (x, y, z), rnd.uniform(0, 360), shirt=shirts[n % 7], pants=['#2f3e5a', '#e8e4da', '#3f6fa8'][n % 3],
                  skin=skins[n % 4], sit=(n % 4 == 0 and z > 0))
    for k in range(16):
        y = rnd.uniform(-380, 180); x = shore(y) + rnd.uniform(16, 30)
        MP.floatie('fl%d' % k, (x, y, 0.0), col=['#f08fb0', '#f2b33d', '#58b46a', '#ffffff'][k % 4])
    MP.buoy_line('buoys', (shore(0) + 34, 200), (shore(0) + 34, -400), n=60)
    # ---------------- sea: boats, wind turbines, headland village ----------------
    for k in range(18):
        bx = rnd.uniform(110, 520); by = rnd.uniform(-780, 120)
        if abs(bx - 230) < 50 and abs(by + 420) < 20 or math.hypot(bx - HX, by - HY) < 90:
            continue
        if k % 3 == 1:
            MP.motorboat('mb%d' % k, (bx, by, 0.05), rnd.uniform(0, 360), L=rnd.uniform(5, 8), stripe=['#e2574c', '#2f6b9a', '#f2b33d'][k % 3])
        else:
            MP.sailboat('sb%d' % k, (bx, by, 0.05), rnd.uniform(0, 360), L=rnd.uniform(6.5, 10), sail=['#ffffff', '#ffffff', '#f6e3c4'][k % 3])
    MP.cruise_ship('ferry', (230, -420, 0.0), rot=95, L=70)
    for k in range(14):                                            # regatta: colourful sails in two loose lines far out
        sail = ['#e2574c', '#f2b33d', '#3f8fd2', '#58b46a', '#f08fb0', '#ffffff', '#9b6fd0'][k % 7]
        MP.sailboat('reg%d' % k, (330 + (k % 7) * 38 + rnd.uniform(-6, 6), -640 - (k // 7) * 70 + rnd.uniform(-8, 8), 0.05), 200 + rnd.uniform(-15, 15), L=8.0, sail=sail)
    MP.lighthouse('hl_light', (HX + 52, HY - 18, _ground_z(HX + 52, HY - 18) - 0.3), h=16)
    island('headland', HX, HY, 70, 70, 30, 2.0)
    for k in range(40):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0.15, 0.7)
        hx, hy = HX + math.cos(a) * 70 * r, HY + math.sin(a) * 70 * r
        hz = _ground_z(hx, hy)
        if hz < 2:
            continue
        house('hs%d' % k, (hx, hy, hz - 0.4), rnd.uniform(0, 360), rnd)
    # ---------------- end: plaza, fountain roundabout, the domed brick hotel, skyline + hills ----------------
    M.flat('endland', [(21, END), (62, END), (62, END - 150), (21, END - 150)], 0.55, '#d4ccbd')
    G.box(None, 'seawall2', (0.6, 150, 0.9), MT.solid('#efe9dc', name='seawall'), (62.3, END - 75, 0.45))
    G.box(None, 'seawall3', (41, 0.6, 0.9), MT.solid('#efe9dc', name='seawall'), (41.5, END + 0.3, 0.45))
    M.flat('plaza', [(-60, END), (60, END), (60, END - 75), (-60, END - 75)], 0.62, '#e8e1d2')
    G.cyl(None, 'rb_ring', 15, 0.05, MT.solid('#5a5f66', name='road_m2'), (0, END - 22, 0.6), seg=40)
    G.cyl(None, 'rb_grass', 10, 0.3, MT.solid('#79a957', name='rbgrass'), (0, END - 22, 0.6), seg=40)
    fountain((0, END - 22, 0.9))
    sea_gate('gate', (0, END - 70, 0.62))
    for k in range(10):
        px = [-45, -38, -31, -24, -19, 19, 24, 31, 38, 45][k]
        M.palm('plz%d' % k, (px, END - 40, 0.62), h=6.5, lean=4, rot=k, seed=800 + k)
    occ_pz = [(0, END - 22, 15.5, 15.5), (0, END - 52, 17, 12)] + [(px, END - 40, 1.0, 1.0) for px in (-45, -38, -31, -24, -19, 19, 24, 31, 38, 45)]
    _crowd(rnd, 'pz', 90, (-56, 56), (END - 2, END - 44), occ_pz, 0.62, shirts, skins)
    for k in range(14):                                            # skyline behind the hotel
        MP.tower('far%d' % k, (-270 + k * 20 + rnd.uniform(-2, 2), END - 170 - (k % 3) * 40, 0.55), rnd.uniform(18, 26), rnd.uniform(18, 26),
                 rnd.uniform(40, 120), glass=gl[k % 6], setback=k % 2 == 0)
    M.grid_mesh('hills', -1600, 400, -1900, -900, 90, _hills, _hills_col)
    for k, (x, y, z, s) in enumerate([(-150, -700, 150, 60), (60, -780, 165, 70), (260, -650, 140, 55), (-380, -820, 170, 65),
                                      (420, -900, 180, 70), (160, -1100, 230, 90), (-220, -1150, 240, 85),
                                      (180, -420, 215, 38), (-120, -380, 225, 34)]):
        MP.cloud_soft('cloud%d' % k, (x, y, z), size=s, seed=k + 20)
    # ---------------- traffic ----------------
    _traffic(rnd)
    # ---------------- light ----------------
    M.light([(0.5, '#a8d4f0'), (0.508, '#7fc0ee'), (0.535, '#4fa3e6'), (0.6, '#2f86d8'), (1.0, '#1f6ccc')], 42, 120, shade_az=300)
    sc.cycles.volume_bounces = 2
    # same POV as map 1 (approved): high, centred, ~27 deg down, 22 mm, slow 14 m push
    return dict(cam=[(1, (6, 92, 110), (6, -112, 0)),
                     (96, (6, 85, 105.5), (6, -115, 1)),
                     (192, (6, 78, 101), (6, -118, 2))], lens=22)


# ---------------- helpers ----------------
def _ground_z(x, y):
    r = math.sqrt(((x - HX) / 70) ** 2 + ((y - HY) / 70) ** 2)
    n = noise.noise(Vector((x * 0.03 + 2.0, y * 0.03, 0.5)))
    base = max(0.0, 1.0 - r * (1 + 0.2 * n))
    return -1.2 + 2.0 * min(1, base * 6) + 30 * base ** 1.6 * (1 + 0.3 * n)


def _hills(x, y):
    n = noise.noise(Vector((x * 0.004, y * 0.004, 1.0)))
    return max(0.0, (-900 - y) * 0.12 + 50 * n)


def _hills_col(x, y, z):
    return M.jitter('#6f9a6a' if z < 80 else '#7f9c86', x, y, 0.05)


def _crowd(rnd, tag, n_want, xr, yr, occ, z, shirts, skins):
    n = 0
    for k in range(n_want * 15):
        if n >= n_want:
            break
        x = rnd.uniform(*xr); y = rnd.uniform(min(yr), max(yr))
        if any(abs(x - cx) < hw + 0.35 and abs(y - cy) < hd + 0.35 for cx, cy, hw, hd in occ):
            continue
        occ.append((x, y, 0.3, 0.3)); n += 1
        MP.person('%s%d' % (tag, n), (x, y, z), rnd.choice((90, 270)) + rnd.uniform(-20, 20), shirt=shirts[n % 7],
                  pants=['#2f3e5a', '#e8e4da', '#3f6fa8'][n % 3], skin=skins[n % 4])


def lamp(p, d):
    x, y = p
    pole = MT.solid('#4a5058', name='lamppole')
    G.cyl(None, 'lamp', 0.08, 5.5, pole, (x, y, 0.62), seg=6)
    G.rod(None, (x, y, 6.1), (x + d * 1.2, y, 6.1), 0.05, pole, name='lamparm', seg=5)
    G.box(None, 'lamphd', (0.35, 0.5, 0.18), MT.solid('#fff4d6', name='lamphead'), (x + d * 1.2, y, 6.0))


def traffic_light(p, green=False):
    x, y = p
    G.cyl(None, 'tlpole', 0.09, 4.2, MT.solid('#4a5058', name='lamppole'), (x, y, 0.62), seg=6)
    G.box(None, 'tlhead', (0.3, 0.35, 1.0), MT.solid('#2a2e33', name='tlhead'), (x, y, 4.4))
    for j, c in enumerate(('#e2574c', '#f2b33d', '#58c46a')):
        on = j == (2 if green else 0)
        G.box(None, 'tl', (0.32, 0.2, 0.2), MT.emission(c, 2.0 if on else 0.2, name='tl_%s_%d' % (c, on)), (x, y, 4.75 - j * 0.32))


def street_tree(p, rnd):
    x, y = p
    G.cyl(None, 'trunk', 0.14, 3.2, MT.solid('#7a5a3c', name='trunk'), (x, y, 0.62), seg=6)
    G.box(None, 'treepit', (1.2, 1.2, 0.05), MT.solid('#6a5440', name='treepit'), (x, y, 0.64))
    for k in range(3):
        b = G.ball(None, 'canopy', rnd.uniform(1.2, 1.6), MT.solid(['#5d9a44', '#4c8a3c', '#6fa84e'][k], rough=0.95, name='tree_%d' % k),
                   (x + rnd.uniform(-0.4, 0.4), y + rnd.uniform(-0.5, 0.5), 4.3 + k * 0.5), seg=10, rings=7)
        b['facet_deg'] = 40


def house(name, loc, rot, rnd):
    """village house: white/cream walls with a window grid, terracotta hip roof, chimney"""
    R = G.root(name, loc, rot)
    w, d, h = rnd.uniform(6, 9), rnd.uniform(5, 7), rnd.uniform(4, 6.5)
    G.box(R, 'walls', (w, d, h), MP.window_grid('house_win', '#5f7f99', '#4f6f89', ['#f6f1e4', '#f2e6cf', '#eadfcc'][rnd.randint(0, 2)], cols=1.8, rows=2.6), (0, 0, h / 2))
    me = bpy.data.meshes.new('roof')
    me.from_pydata([(-w / 2 - 0.3, -d / 2 - 0.3, h), (w / 2 + 0.3, -d / 2 - 0.3, h), (w / 2 + 0.3, d / 2 + 0.3, h), (-w / 2 - 0.3, d / 2 + 0.3, h),
                    (-w * 0.2, 0, h + 2.2), (w * 0.2, 0, h + 2.2)], [], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    MP._link(R, me, 'roof', MT.solid(['#c8623e', '#b9553a', '#d47a4a'][rnd.randint(0, 2)], name='terracotta'))
    G.box(R, 'chimney', (0.6, 0.6, 1.4), MT.solid('#e6dccb', name='chimney'), (w * 0.25, d * 0.15, h + 1.4))
    return R


def wind_turbine(name, loc, h=58, phase=0.0):
    R = G.root(name, loc)
    wm = MT.solid('#f4f6f7', name='turbine')
    G.cyl(R, 'base', 3.0, 3.0, MT.solid('#f2c230', name='tbase'), (0, 0, -1.0), seg=12)
    G.cyl(R, 'mast', 1.8, h, wm, (0, 0, 2.0), r2=1.0, seg=12)
    G.box(R, 'nacelle', (2.2, 6.0, 2.2), wm, (0, 1.0, h + 2.0), bevel=0.5)
    hub = G.root(name + '_hub', (0, -2.4, h + 2.0)); hub.parent = R
    G.ball(hub, 'spinner', 1.0, wm, (0, 0, 0), seg=10, rings=8)
    for k in range(3):
        a = k * 2 * math.pi / 3
        bl = G.box(hub, 'blade', (1.6, 0.4, h * 0.46), wm, (math.sin(a) * h * 0.23, 0, math.cos(a) * h * 0.23), rot=(0, a, 0))
    hub.rotation_euler = (0, phase, 0); hub.keyframe_insert('rotation_euler', frame=1)
    hub.rotation_euler = (0, phase + 2 * math.pi * 1.6, 0); hub.keyframe_insert('rotation_euler', frame=192)
    _linear(hub)
    return R


def fountain(loc):
    R = G.root('fountain', loc)
    stone = MT.solid('#efe9dc', name='seawall'); wat = MT.solid('#7ad9e6', rough=0.6, name='poolshallow')
    G.cyl(R, 'basin', 6.0, 0.8, stone, (0, 0, 0), seg=32)
    G.cyl(R, 'bwater', 5.5, 0.82, wat, (0, 0, 0.01), seg=32)
    G.cyl(R, 'stem', 0.8, 3.0, stone, (0, 0, 0.8), seg=16)
    G.cyl(R, 'bowl', 2.4, 0.5, stone, (0, 0, 3.4), r2=1.2, seg=24)
    G.cyl(R, 'bowlw', 2.2, 0.52, wat, (0, 0, 3.42), r2=1.1, seg=24)
    G.cyl(R, 'jet', 0.25, 2.2, MT.solid('#d8f4f8', rough=0.6, name='jet'), (0, 0, 3.9), r2=0.05, seg=10)
    for k in range(8):                                             # flower ring on the roundabout grass
        a = k * math.pi / 4
        G.ball(R, 'flowers', 0.9, MT.solid(['#f08fb0', '#f2b33d', '#e2574c', '#f6f3ea'][k % 4], rough=0.95, name='flower_%d' % (k % 4)),
               (math.cos(a) * 8.0, math.sin(a) * 8.0, 0.2), scale=(1, 1, 0.5), seg=10, rings=6)


def sea_gate(name, loc):
    """our own landmark closing the boulevard: two slim cream towers with teal glass, stepped crowns, joined high up by a
    glass sky-bridge with a rooftop garden, and a big open arch frame between them at the base over a palm court"""
    R = G.root(name, loc)
    stone = MT.solid('#f4eee2', name=name + '_stone'); teal = MP.window_grid(name + '_win', '#5fb3b0', '#4c9b98', '#f4eee2', cols=2.0, rows=3.0)
    acc = MT.solid('#e07a5f', name=name + '_acc')
    H = 96.0
    for sx in (-1, 1):
        x = sx * 30
        T = G.root(name + '_t%d' % sx, (x, 0, 0)); T.parent = R
        MP.storefronts(T, name + str(sx), 26, 26, '#efe4d2', H=6.0)
        G.box(T, 'shaft', (24, 24, H - 6), teal, (0, 0, 6 + (H - 6) / 2))
        for k in range(int((H - 6) // 6)):
            G.box(T, 'band', (24.4, 24.4, 0.4), stone, (0, 0, 9 + k * 6))
        for cx in (-12, 12):                                   # corner fins
            for cy in (-12, 12):
                G.box(T, 'fin', (1.2, 1.2, H - 6), stone, (cx, cy, 6 + (H - 6) / 2))
        G.box(T, 'crown1', (19, 19, 8), teal, (0, 0, H + 4)); G.box(T, 'c1cap', (20, 20, 0.6), stone, (0, 0, H + 8.3))
        G.box(T, 'crown2', (12, 12, 7), teal, (0, 0, H + 12)); G.box(T, 'c2cap', (13, 13, 0.6), stone, (0, 0, H + 15.8))
        G.cyl(T, 'mast', 0.35, 14, stone, (0, 0, H + 16), r2=0.08, seg=8)
        G.ball(T, 'beacon', 0.6, acc, (0, 0, H + 30), seg=8, rings=6)
    # sky-bridge between the towers
    G.box(R, 'bridge', (36, 18, 9), MP.window_grid(name + '_bglass', '#7fc7d6', '#66b2c4', '#f4eee2', cols=1.6, rows=3.0), (0, 0, H - 18))
    G.box(R, 'bfloor', (37, 19, 0.8), stone, (0, 0, H - 22.8)); G.box(R, 'broof', (37, 19, 0.8), stone, (0, 0, H - 13.1))
    for k in range(6):
        b = G.ball(R, 'bgarden', 1.4, MT.solid('#5d9a44', rough=0.95, name='shrub_#5d9a44'), (-14 + k * 5.6, 0, H - 12.0), seg=10, rings=7); b['facet_deg'] = 40
    # open arch frame at the base (orange accent) over a palm court
    G.box(R, 'archL', (1.6, 4.0, 30), acc, (-13.5, 8, 15)); G.box(R, 'archR', (1.6, 4.0, 30), acc, (13.5, 8, 15))
    G.box(R, 'archT', (28.6, 4.0, 3.0), acc, (0, 8, 31.5))
    for k in range(4):
        M.palm(name + '_palm%d' % k, (loc[0] - 9 + k * 6, loc[1] + 2, loc[2]), h=7, lean=4, rot=k, seed=900 + k)
    return R


def domed_hotel(name, loc):
    """grand brick hotel closing the boulevard: long red-brick wings with window grids and white stone bands,
    a projecting centre pavilion with columns, a drum + green dome + lantern, corner towers with small domes, slate roofs"""
    R = G.root(name, loc)
    brick = MP.window_grid(name + '_win', '#5b7d99', '#4c6d88', '#b5553c', cols=2.3, rows=3.2)
    stone = MT.solid('#f2ece0', name=name + '_stone'); slate = MT.solid('#6c737c', name=name + '_slate')
    dome = MT.solid('#7fb3a0', rough=0.8, name=name + '_dome')
    W, D, H = 110.0, 30.0, 36.0
    MP.storefronts(R, name, W, D, '#efe4d2', H=6.0)
    G.box(R, 'wings', (W - 0.4, D - 0.4, H - 6), brick, (0, 0, 6 + (H - 6) / 2))
    for z in (6.3, 15.0, 24.0):
        G.box(R, 'band', (W + 0.3, D + 0.3, 0.45), stone, (0, 0, z))
    G.box(R, 'cornice', (W + 0.8, D + 0.8, 0.8), stone, (0, 0, H + 0.4))
    me = bpy.data.meshes.new('slate')
    me.from_pydata([(-W / 2, -D / 2, H + 0.8), (W / 2, -D / 2, H + 0.8), (W / 2, D / 2, H + 0.8), (-W / 2, D / 2, H + 0.8),
                    (-W / 2 + 8, 0, H + 7), (W / 2 - 8, 0, H + 7)], [], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    MP._link(R, me, 'slate', slate)
    for k in range(10):                                            # dormers
        x = -W / 2 + 12 + k * (W - 24) / 9
        if abs(x) < 16:
            continue
        G.box(R, 'dormer', (2.2, 1.6, 2.0), brick, (x, D / 2 - 3.6, H + 2.4))
        G.box(R, 'dormer', (2.2, 1.6, 2.0), brick, (x, -D / 2 + 3.6, H + 2.4))
    # centre pavilion (faces +y, the boulevard)
    G.box(R, 'pav', (30, D + 8, H + 6), brick, (0, 4, (H + 6) / 2))
    G.box(R, 'pavcorn', (31, D + 9, 0.9), stone, (0, 4, H + 6.4))
    for k in range(8):
        G.cyl(R, 'column', 0.7, 14, stone, (-12.25 + k * 3.5, D / 2 + 8.6, 6.4), seg=12)
    G.box(R, 'portico', (30, 2.6, 1.4), stone, (0, D / 2 + 8.6, 21.1))
    me = bpy.data.meshes.new('ped'); px, py = 15.5, D / 2 + 9.9
    me.from_pydata([(-px, py, 21.8), (px, py, 21.8), (0, py, 26.5)], [], [(0, 1, 2)])
    MP._link(R, me, 'pediment', stone)
    G.cyl(R, 'drum', 10.0, 8.0, stone, (0, 4, H + 6.8), seg=32)
    for k in range(16):
        a = k * math.pi / 8
        G.box(R, 'drumwin', (1.2, 0.3, 4.0), MT.solid('#4c6d88', rough=0.5, name='drumwin'), (math.cos(a) * 10.05, 4 + math.sin(a) * 10.05, H + 10.8), rot=(0, 0, a + math.pi / 2))
    G.ball(R, 'dome', 10.4, dome, (0, 4, H + 14.8), scale=(1, 1, 1.15), seg=32, rings=16)
    G.cyl(R, 'lantern', 2.0, 4.0, stone, (0, 4, H + 26.0), seg=12)
    G.ball(R, 'ldome', 2.2, dome, (0, 4, H + 30.0), seg=12, rings=8)
    G.cyl(R, 'spire', 0.2, 4.0, MT.solid('#e8b94a', name='gold'), (0, 4, H + 31.8), seg=6)
    for sx in (-1, 1):                                             # corner towers
        x = sx * (W / 2 - 6)
        G.box(R, 'ctower', (12, D + 2, H + 10), brick, (x, 0, (H + 10) / 2))
        G.box(R, 'ccorn', (13, D + 3, 0.8), stone, (x, 0, H + 10.4))
        G.cyl(R, 'cdrum', 4.6, 3.0, stone, (x, 0, H + 10.8), seg=20)
        G.ball(R, 'cdome', 4.8, dome, (x, 0, H + 13.8), scale=(1, 1, 1.2), seg=20, rings=10)
        G.cyl(R, 'cspire', 0.15, 3.0, MT.solid('#e8b94a', name='gold'), (x, 0, H + 19.4), seg=6)
    # front steps + planters
    for k in range(4):
        G.box(R, 'step', (22 - k, 1.0, 0.2), stone, (0, D / 2 + 11.5 - k * 0.6, 0.1 + k * 0.2))
    return R


def tram(name, loc, rot, col='#e2574c'):
    """3-car low-floor tram: rounded body sections with window bands, white roof pods, pantograph to the wire.
    Local length along +x."""
    R = G.root(name, loc, rot)
    body = MT.solid(col, rough=0.8, name='tram_%s' % col); glass = MT.solid('#2c3e50', rough=0.4, name='busglass')
    roof = MT.solid('#f2f2ee', name='tramroof')
    for k, x in enumerate((-10.2, 0.0, 10.2)):
        G.box(R, 'tcar', (9.6, 2.6, 3.0), body, (x, 0, 0.35 + 1.5), bevel=0.3)
        G.box(R, 'twin', (8.8, 2.64, 1.0), glass, (x, 0, 2.3))
        G.box(R, 'tpod', (4.0, 1.8, 0.5), roof, (x, 0, 3.6), bevel=0.15)
        G.box(R, 'tskirt', (9.6, 2.62, 0.4), MT.solid('#3a3f46', name='tramskirt'), (x, 0, 0.55))
    for x in (-5.1, 5.1):
        G.box(R, 'joint', (0.8, 2.3, 2.6), MT.solid('#3a3f46', name='tramskirt'), (x, 0, 1.75))
    G.rod(R, (0, 0, 3.85), (1.2, 0, 5.0), 0.05, MT.solid('#2a2e33', name='wire'), name='panto', seg=4)
    G.rod(R, (1.2, 0, 5.0), (0, 0, 6.35), 0.05, MT.solid('#2a2e33', name='wire'), name='panto', seg=4)
    G.box(R, 'shoe', (0.2, 1.2, 0.06), MT.solid('#2a2e33', name='wire'), (0, 0, 6.38))
    return R


def _traffic(rnd):
    """4 lanes; every vehicle in a lane moves the same distance (no catching up), spaced >= 9 m nose-to-tail."""
    cols = ['#f2c230', '#f6f3ea', '#d8352a', '#3f6fa8', '#2f3e48', '#e8e4da', '#58b46a', '#f2c230']
    lanes = [(-10.2, +1, 46.0), (-6.6, +1, 40.0), (6.6, -1, 42.0), (10.2, -1, 50.0)]
    for li, (lx, dirn, dist) in enumerate(lanes):
        y = 200.0 if dirn < 0 else 205.0
        lo = END + 8 + (dist if dirn < 0 else 0)                   # cars heading to the plaza never reach it
        k = 0; bus_done = False
        while y > lo:
            is_bus = not bus_done and ((li == 2 and 20 > y > -15) or (li == 1 and -60 > y > -100))
            bus_done = bus_done or is_bus
            L = 10.5 if is_bus else 4.2
            yc = y - L / 2
            if is_bus:
                ob = MP.bus('bus%d' % li, (lx, yc, 0.6), 90 if dirn > 0 else -90, col=['#2fa39a', '#f2b33d'][li % 2], double=False)
            else:
                c = cols[(k + li) % 8]
                ob = MP.car('car%d_%d' % (li, k), (lx, yc, 0.6), 90 if dirn > 0 else -90, col=c, taxi=c == '#f2c230')
            ob.keyframe_insert('location', frame=1)
            ob.location.y += dirn * dist; ob.keyframe_insert('location', frame=192); _linear(ob)
            y -= L + rnd.uniform(9, 22); k += 1
    for ti, (tx, ty, dirn) in enumerate(((1.8, -40.0, -1), (-1.8, -260.0, +1))):
        t = tram('tram%d' % ti, (tx, ty, 0.68), 90 if dirn > 0 else -90, col=['#f2c230', '#f2c230'][ti])
        t.keyframe_insert('location', frame=1); t.location.y += dirn * 36; t.keyframe_insert('location', frame=192); _linear(t)


def _linear(ob):
    for fc in M._fcurves(ob.animation_data):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
