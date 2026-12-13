"""Map 3: Lake Town. Layout idea from the user's reference reel 3 (own models + colours, nothing copied):
same high centred POV as the approved maps, from above an alpine hotel's roof terrace.
Left: autumn-maple promenade, a big clear lake with wooden docks, a paddle steamer, sailboats, pedal boats.
Middle: the lakeside road running away from the camera.
Right: streets of chalets (white walls, dark-wood balconies, steep coloured roofs), gardens, a church spire.
Far: across the lake wooded hills with a village + terraced vineyards, and a big twin-summit snowy peak behind.
Camera: one slow silk push, 8 s. G.root rot is in DEGREES."""
import math, random
import bpy
from mathutils import Vector, noise
import map_common as M
import mats as MT, geo as G
import map_props as MP
from map_beach import roof_detail

TITLE = 'Lake Town'
FAR = -760.0                      # town ends here, lake head beyond


def shore(y):
    return 22 + 3.0 * math.sin(y / 31.0) + 1.2 * math.sin(y / 11.0)


LAKE = [(-1, '#9fe0d6'), (3, '#6fcbd0'), (14, '#4fb4cc'), (60, '#3e98c2'), (300, '#3b8bbd'), (1500, '#4a93c2')]


def lake_col(x, y, z):
    return M.mix(LAKE, x - shore(y) + 3.0 * noise.noise(Vector((x * 0.02, y * 0.02, 4.0))))


def far_h(x, y):
    """hills across the lake (x > 380) and around the lake head (y < FAR - 200), mountains far behind"""
    n = noise.noise(Vector((x * 0.004, y * 0.004, 2.0))); n2 = noise.noise(Vector((x * 0.015, y * 0.015, 5.0)))
    hill = 0.0
    d_across = x - (430 + 40 * math.sin(y / 120.0))
    if d_across > 0:
        hill = min(1.0, d_across / 220.0) * (150 + 70 * n) + 10 * n2
    d_head = (FAR - 260) - y
    if d_head > 0:
        hill = max(hill, min(1.0, d_head / 260.0) * (170 + 80 * n) + 10 * n2)
    if x < -430:                                     # beyond the town: slope up to the right
        hill = max(hill, (-430 - x) * 0.35 + 20 * n * (-430 - x) / 300.0)
    # the big twin-summit peak + range
    for (px, py, ph, pr) in ((260, -2700, 620, 900), (-120, -2850, 560, 850), (900, -2400, 420, 700), (-800, -2500, 480, 800)):
        r = math.hypot(x - px, (y - py) * 1.2) / pr
        if r < 1:
            hill = max(hill, ph * (1 - r) ** 1.7 * (1 + 0.15 * n2) + 30)
    return hill - 0.8


def far_col(x, y, z):
    n = noise.noise(Vector((x * 0.02, y * 0.02, 9.0)))
    if z < 1.0:
        return '#cfc2a0'
    if z > 330 + 40 * n:
        return M.jitter('#f6f8fa', x, y, 0.02)
    if z > 250 + 30 * n:
        return M.jitter('#8e9690', x, y, 0.05)
    if z > 175:
        return M.jitter('#4c6e52', x, y, 0.05)
    # vineyards: terraced stripes on the south-facing hills across the lake
    if 380 < x < 900 and -500 < y < 150 and 20 < z < 120:
        return '#9cb456' if int(z / 6) % 2 else '#7f9a44'
    return M.jitter('#4e7d45' if n > -0.1 else '#5f8f4c', x, y, 0.06)


def build():
    rnd = random.Random(33)
    sc = bpy.context.scene
    # ---------------- ground ----------------
    M.grid_mesh('lake', 10, 3000, -2000, 260, 160, lambda x, y: 0.0, lake_col, mat=M.vcol_mat('lake_m', 0.95), smooth_col=True)
    M.grid_mesh('far', -3500, 3500, -4200, 400, 170, lambda x, y: far_h(x, y) - (4.0 if 380 < x < 1100 and -800 < y < 300 else 0.0), far_col)
    M.grid_mesh('hills_near', 380, 1100, -800, 300, 150, far_h, far_col)
    M.flat('town', [(-420, 260), (16, 260), (16, FAR - 40), (-420, FAR - 40)], 0.55, '#d8d2c4')
    M.strip('quay', [(shore(y) - 0.6, y) for y in range(260, int(FAR) - 41, -2)], 1.4, 0.7, '#e9e4d8')
    M.flat('promenade', [(5, 46), (16, 46), (16, FAR - 40), (5, FAR - 40)], 0.62, '#e2d9c6')
    M.flat('promenade2', [(13.5, 260), (16, 260), (16, 46), (13.5, 46)], 0.62, '#e2d9c6')
    for k in range(int((46 - FAR) / 3)):
        G.box(None, 'pave', (11, 0.12, 0.01), MT.solid('#d3c8b2', name='pave'), (10.5, 44 - k * 3, 0.625))
    # strip of lawn + gravel between promenade and the water
    M.strip('lawn', [((16 + shore(y) - 1.3) / 2, y) for y in range(260, int(FAR) - 41, -2)], 4.0, 0.6, '#86b45e')
    M.flat('road', [(-5, 46), (5, 46), (5, FAR - 40), (-5, FAR - 40)], 0.6, '#5d6168')
    white = MT.solid('#f4f1e6', name='roadline')
    for k in range(int((46 - FAR) / 6)):
        G.box(None, 'dash', (0.15, 2.6, 0.02), white, (0, 42 - k * 6, 0.61))
    M.flat('sidewalk', [(-8.5, 46), (-5, 46), (-5, FAR - 40), (-8.5, FAR - 40)], 0.62, '#cdc6b8')
    # ---------------- foreground: alpine hotel roof terrace (centred under the camera) ----------------
    hotel_terrace(rnd)
    M.flat('xroad', [(-420, 46), (16, 46), (16, 56), (-420, 56)], 0.605, '#5d6168')
    for k in range(7):
        G.box(None, 'zebra', (1.0, 4.0, 0.02), white, (-4.2 + k * 1.4, 43.5, 0.63))
    # ---------------- promenade: autumn maples, lamps, benches, docks ----------------
    occ_p = []
    leaf = [MT.solid(h, rough=0.95, name='maple_%s' % h) for h in ('#e0782f', '#d9542e', '#f0a83a', '#c8402a', '#e8b84a')]
    trunk = MT.solid('#6b4a32', name='trunk')
    for k in range(int((44 - FAR) / 9)):
        y = 40 - k * 9
        maple((12.8, y), rnd, leaf, trunk); occ_p.append((12.8, y, 0.8, 0.8))
        if k % 2:
            lamp((6.0, y - 4.5)); occ_p.append((6.0, y - 4.5, 0.3, 0.3))
        else:
            G.box(None, 'bench', (0.5, 1.8, 0.45), MT.solid('#6b4a32', name='bench'), (14.6, y - 4.5, 0.84))
            G.box(None, 'benchback', (0.08, 1.8, 0.5), MT.solid('#6b4a32', name='bench'), (14.9, y - 4.5, 1.32))
            occ_p.append((14.6, y - 4.5, 0.5, 1.1))
    deck = MT.solid('#a3784a', rough=0.95, name='pierdeck'); post = MT.solid('#6e4c2e', name='post_m')
    boats = []
    for k, y in enumerate((-20, -130, -250, -380, -520, -650)):
        x0 = shore(y) - 1; Lp = [34, 26, 40, 28, 32, 24][k]
        G.box(None, 'dock', (Lp, 3.0, 0.3), deck, (x0 + Lp / 2, y, 0.9))
        G.box(None, 'dockT', (3.0, 14, 0.3), deck, (x0 + Lp - 1.5, y, 0.9))
        for j in range(int(Lp / 4) + 1):
            for sy in (-1.3, 1.3):
                G.cyl(None, 'post', 0.14, 2.6, post, (x0 + j * 4, y + sy, -1.6), seg=6)
        for j, sy in enumerate((-4.5, 4.5)):                       # boats moored along the T
            if (k + j) % 2:
                MP.motorboat('dm%d_%d' % (k, j), (x0 + Lp - 4.5, y + sy, 0.05), 0, L=5.0, stripe=['#e2574c', '#2f6b9a', '#f2b33d'][k % 3])
            else:
                MP.sailboat('ds%d_%d' % (k, j), (x0 + Lp - 4.5, y + sy, 0.05), 0, L=6.5)
            boats.append((x0 + Lp - 4.5, y + sy, 4.0))
        _crowd(rnd, 'dp%d' % k, 6, (x0 + 2, x0 + Lp - 2), (y - 1.0, y + 1.0), [], 1.05)
        boats.append((x0 + Lp / 2, y, Lp / 2 + 4))
    # paddle steamer + boats out on the lake (kept clear of each other + the docks)
    paddle_steamer('steamer', (150, -300, 0.0), rot=100)
    boats.append((150, -300, 34))
    for k in range(26):
        for t in range(40):
            bx = rnd.uniform(60, 600); by = rnd.uniform(-900, 120)
            if all(math.hypot(bx - cx, by - cy) > cr + 10 for cx, cy, cr in boats):
                break
        boats.append((bx, by, 5))
        if k % 4 == 0:
            pedal_boat('pb%d' % k, (bx, by, 0.0), rnd.uniform(0, 360), col=['#f6f3ea', '#f2b33d', '#3f8fd2'][k % 3])
        elif k % 4 == 1:
            MP.motorboat('lm%d' % k, (bx, by, 0.05), rnd.uniform(0, 360), L=5.5, stripe=['#e2574c', '#2f6b9a'][k % 2])
        else:
            MP.sailboat('ls%d' % k, (bx, by, 0.05), rnd.uniform(0, 360), L=rnd.uniform(6, 9), sail=['#ffffff', '#f6e3c4', '#e2574c', '#ffffff'][k % 4])
    # ---------------- right side: chalet streets ----------------
    occ_s = []
    streets = [56 - 50 * k for k in range(1, 17)]                   # cross streets every 50 m
    for sy in streets:
        M.flat('street', [(-420, sy - 4), (-5, sy - 4), (-5, sy + 4), (-420, sy + 4)], 0.605, '#5d6168')
        occ_s.append((-6.75, sy, 1.9, 4.2))
    col_roof = ['#9a3b2e', '#3e5f6b', '#5a5f66', '#7a3a2a', '#4f6e4a', '#b5553c']
    for bi in range(len(streets)):
        y0 = 52 if bi == 0 else streets[bi - 1] - 4
        y1 = streets[bi] + 4
        if y0 - y1 < 20:
            continue
        for col_i, cx in enumerate((-20, -40, -62, -84, -108, -132, -158, -186, -216, -248, -282, -318, -356, -396)):
            if (bi + col_i) % 9 == 4 and col_i > 1:
                garden((cx, (y0 + y1) / 2), (y0 - y1) / 2 - 1.5, rnd)       # a park block now and then
                continue
            if bi == 4 and col_i == 2:
                church('church', (cx, (y0 + y1) / 2, 0.55))
                continue
            for j in range(2):
                yy = y0 - (y0 - y1) * (0.27 + 0.46 * j)
                chalet('ch%d_%d_%d' % (bi, col_i, j), (cx + rnd.uniform(-1, 1), yy, 0.55), 90 if j == 0 else 270, rnd, col_roof)
    for k in range(int((44 - FAR) / 10)):
        y = 40 - k * 10
        if any(abs(y - sy) < 6 for sy in streets):
            continue
        street_tree((-7.6, y), rnd); occ_s.append((-7.6, y, 0.6, 0.6))
    shirts = ['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea', '#58b46a', '#f08fb0', '#2f3e5a']
    _crowd(rnd, 'pw', 240, (5.5, 16.0), (40, FAR - 30), occ_p, 0.62)
    _crowd(rnd, 'sw', 120, (-8.3, -5.4), (40, FAR - 30), occ_s, 0.62)
    # ---------------- across the lake: village, church, scattered forest trees on the near slopes ----------------
    for k in range(70):
        x = rnd.uniform(450, 640); y = rnd.uniform(-120, 160)
        z = far_h(x, y)
        if 6 < z < 90:
            chalet('vc%d' % k, (x, y, z - 0.6), rnd.uniform(0, 360), rnd, col_roof, small=True)
    for k in range(260):
        x = rnd.uniform(440, 1400); y = rnd.uniform(-1100, 250)
        z = far_h(x, y)
        if 25 < z < 260 and not (380 < x < 900 and -500 < y < 150 and z < 120) and not (440 < x < 650 and -130 < y < 170):
            pine('pn%d' % k, (x, y, z - 1), rnd.uniform(8, 14))
    for k in range(120):
        x = rnd.uniform(-600, 500); y = rnd.uniform(FAR - 600, FAR - 280)
        z = far_h(x, y)
        if 15 < z < 260:
            pine('ph%d' % k, (x, y, z - 1), rnd.uniform(8, 14))
    # ---------------- traffic ----------------
    _traffic(rnd)
    # ---------------- sky ----------------
    for k, (x, y, z, s) in enumerate([(-200, -1400, 260, 90), (300, -1500, 300, 100), (700, -1200, 240, 80), (-650, -1300, 280, 85),
                                      (80, -1900, 380, 130), (1000, -1700, 340, 110), (-50, -900, 180, 45), (450, -800, 190, 50)]):
        MP.cloud_soft('cloud%d' % k, (x, y, z), size=s, seed=k + 40)
    M.light([(0.5, '#a8d4f0'), (0.508, '#7fc0ee'), (0.535, '#4fa3e6'), (0.6, '#2f86d8'), (1.0, '#1f6ccc')], 40, 130, shade_az=300)
    sc.cycles.volume_bounces = 2
    # same POV as the approved maps: high, centred, ~27 deg down, 22 mm, slow 14 m push
    return dict(cam=[(1, (-4, 130, 106), (-4, -78, 0)),
                     (96, (-4, 123, 101.5), (-4, -81, 1)),
                     (192, (-4, 116, 97), (-4, -84, 2))], lens=22)


# ---------------- pieces ----------------
def hotel_terrace(rnd):
    """alpine hotel roof terrace: larch deck, restaurant tables with parasols, flower troughs, a glass winter-garden
    pavilion, a telescope + loungers at the lake side, little firs in tubs, timber balustrade with flower boxes"""
    W, D, H = 46.0, 36.0, 15.0
    R = G.root('hotel', (-12, 78, 0.55))
    MP.storefronts(R, 'hotel', W, D, '#efe4d2', H=5.0)
    G.box(R, 'block', (W - 0.4, D - 0.4, H - 5), MP.window_grid('hotel_win', '#7aa7c7', '#6a96b6', '#f6f0e4', cols=2.2, rows=3.0), (0, 0, 5 + (H - 5) / 2))
    # balconies on every floor, all four sides: slab, glass rail with wood top, dividers between rooms, flower boxes
    slab = MT.solid('#f6f0e4', name='balslab'); woodm = MT.solid('#6b4a32', name='woodband')
    gl = MT.solid('#b4d3e4', rough=0.4, name='railglass'); bl = [MT.solid(h, rough=0.95, name='flower_%s' % h) for h in ('#e2574c', '#f08fb0', '#f2b33d')]
    for fz in (5.2, 8.5, 11.8):
        for (L, ax, sgn) in ((W, 'x', -1), (W, 'x', 1), (D, 'y', -1), (D, 'y', 1)):
            off = (D if ax == 'x' else W) / 2 + 0.7
            def bx(nm, size, m, u, out, z):
                if ax == 'x':
                    G.box(R, nm, size, m, (u, sgn * (off + out), z))
                else:
                    G.box(R, nm, (size[1], size[0], size[2]), m, (sgn * (off + out), u, z))
            bx('bslab', (L - 1.0, 1.4, 0.18), slab, 0, 0, fz)
            bx('bglass', (L - 1.0, 0.05, 0.9), gl, 0, 0.66, fz + 0.55)
            bx('btop', (L - 1.0, 0.12, 0.1), woodm, 0, 0.66, fz + 1.05)
            n = int(L / 4.6)
            for k in range(n + 1):
                bx('bdiv', (0.12, 1.4, 2.2), woodm, -L / 2 + 0.5 + k * (L - 1.0) / n, 0, fz + 1.15)
            for k in range(n):
                bx('bflw', (2.6, 0.26, 0.26), bl[k % 3], -L / 2 + 0.5 + (k + 0.5) * (L - 1.0) / n, 0.8, fz + 1.12)
    G.box(R, 'eave', (W + 3.0, D + 3.0, 0.35), woodm, (0, 0, H + 0.05))
    Z = H + 0.4
    G.box(R, 'roof', (W + 0.4, D + 0.4, 0.4), MT.solid('#e3d6bf', name='roofdeck'), (0, 0, H + 0.2))
    G.box(R, 'larch', (40, 28, 0.06), MT.solid('#c39a6b', name='timber'), (0, -1, Z + 0.03))
    for k in range(40):
        G.box(R, 'plank', (0.05, 28, 0.065), MT.solid('#a87f55', name='plankline'), (-19.5 + k, -1, Z + 0.035))
    occ = []
    # winter-garden pavilion (glass + white frame) at the back centre
    G.box(R, 'pav', (16, 8, 3.6), MP.window_grid('pav_glass', '#a9d2e2', '#93c0d4', '#f6f6f2', cols=1.2, rows=1.8), (0, 12, Z + 1.8))
    me = bpy.data.meshes.new('pavroof')
    me.from_pydata([(-8.3, 7.7, Z + 3.6), (8.3, 7.7, Z + 3.6), (8.3, 16.3, Z + 3.6), (-8.3, 16.3, Z + 3.6), (-8.3, 12, Z + 5.6), (8.3, 12, Z + 5.6)],
                   [], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])
    MP._link(R, me, 'pavroof', MT.solid('#d6ecf4', rough=0.4, name='pavroof'))
    occ.append((0, 12, 8.4, 4.4))
    # restaurant tables with parasols in a grid
    cloth = ['#f6f3ea', '#e2574c', '#f6f3ea', '#58b46a']
    shirts = ['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea', '#58b46a', '#f08fb0', '#2f3e5a']
    for i in range(5):
        for j in range(3):
            x = -16 + i * 8; y = -11 + j * 6.5
            if abs(x) < 9 and j == 2:
                continue
            G.cyl(R, 'table', 0.75, 0.75, MT.solid('#f6f3ea', name='daybed'), (x, y, Z), seg=14)
            for a in range(4):
                ang = a * math.pi / 2 + 0.4
                G.box(R, 'chair', (0.45, 0.45, 0.45), MT.solid('#6b4a32', name='bench'), (x + math.cos(ang) * 1.2, y + math.sin(ang) * 1.2, Z + 0.22))
                if (i + j + a) % 3 == 0:
                    MP.person('din%d_%d_%d' % (i, j, a), (x + math.cos(ang) * 1.2, y + math.sin(ang) * 1.2, Z + 0.15), math.degrees(ang) + 180,
                              shirt=shirts[(i + j + a) % 7], skin=['#e8b896', '#c98e64', '#8a5a3c', '#f1c9a5'][a], sit=True)
            G.cyl(R, 'ppole', 0.05, 2.5, MT.solid('#8a6a46', name='ppole'), (x, y, Z), seg=6)
            G.cyl(R, 'parasol', 1.9, 0.55, MT.solid(cloth[(i + j) % 4], rough=0.9, name='parasol_c%d' % ((i + j) % 4)), (x, y, Z + 2.2), r2=0.06, seg=8, smooth=False)
            occ.append((x, y, 1.9, 1.9))
    # lake-side front (y = -D/2 side): telescope + loungers between flower troughs
    flw = [MT.solid(h, rough=0.95, name='flower_%s' % h) for h in ('#f08fb0', '#e2574c', '#f2b33d', '#f6f3ea', '#9b6fd0')]
    trough = MT.solid('#6b4a32', name='bench'); soil = MT.solid('#6a8f3e', rough=1.0, name='plantbed')
    for k in range(7):
        x = -19.5 + k * 6.5
        G.box(R, 'trough', (3.6, 0.9, 0.6), trough, (x, -D / 2 + 1.0, Z + 0.3))
        for j in range(5):
            b = G.ball(R, 'flower', 0.3, flw[(k + j) % 5], (x - 1.4 + j * 0.7, -D / 2 + 1.0, Z + 0.72), seg=8, rings=6); b['facet_deg'] = 40
        occ.append((x, -D / 2 + 1.0, 2.0, 0.6))
    G.cyl(R, 'tscope_leg', 0.06, 1.2, MT.solid('#3a3f46', name='tankleg'), (3.2, -D / 2 + 2.6, Z), seg=6)
    G.cyl(R, 'tscope', 0.15, 0.9, MT.solid('#3a3f46', name='tankleg'), (3.2, -D / 2 + 2.6, Z + 1.2), rot=(math.radians(70), 0, 0), seg=8)
    occ.append((3.2, -D / 2 + 2.6, 0.5, 0.5))
    # little firs in tubs along both sides
    fir = MT.solid('#2f6b45', rough=0.95, name='fir'); tub = MT.solid('#c9b28a', name='firtub')
    for sx in (-1, 1):
        for k in range(6):
            y = -12 + k * 5
            G.cyl(R, 'tub', 0.7, 0.8, tub, (sx * 20.8, y, Z), seg=10)
            G.cyl(R, 'fir', 1.1, 3.4, fir, (sx * 20.8, y, Z + 0.8), r2=0.05, seg=8, smooth=False)
            occ.append((sx * 20.8, y, 1.2, 1.2))
    roof_detail(R, 10, 5, Z, random.Random(9), at=(-14, 14.5), floor=False); occ.append((-14, 14.5, 5.2, 2.7))
    # timber balustrade
    rail = MT.solid('#6b4a32', name='woodband')
    for (cx, cy, sx, sy) in ((0, -D / 2, W, 0.12), (0, D / 2, W, 0.12), (-W / 2, 0, 0.12, D), (W / 2, 0, 0.12, D)):
        G.box(R, 'rail', (sx, sy, 0.12), rail, (cx, cy, Z + 1.05))
        G.box(R, 'railglass', (sx, sy * 0.4, 0.9), MT.solid('#b4d3e4', rough=0.4, name='railglass'), (cx, cy, Z + 0.55))
    MP.merge_children(R)
    n = 0
    while n < 26:
        x = rnd.uniform(-19.5, 19.5); y = rnd.uniform(-16.5, 17)
        if not all(abs(x - cx) > hw + 0.45 or abs(y - cy) > hd + 0.45 for cx, cy, hw, hd in occ):
            continue
        occ.append((x, y, 0.3, 0.3)); n += 1
        MP.person('hw%d' % n, (x, y, Z), rnd.uniform(0, 360), shirt=shirts[n % 7], skin=['#e8b896', '#c98e64', '#8a5a3c', '#f1c9a5'][n % 4])
    return R


def _windows(R, w, d, z0, h, nfx, nfy, glass, frame, shutter, box=None, sill=None):
    """real modelled windows on all 4 faces of a w x d storey: frame, glass, two shutters, sill, optional flower box"""
    for face, (L, n, ax, sgn) in enumerate(((w, nfx, 'x', -1), (w, nfx, 'x', 1), (d, nfy, 'y', -1), (d, nfy, 'y', 1))):
        if n <= 0:
            continue
        off = (d if ax == 'x' else w) / 2
        for k in range(n):
            u = -L / 2 + L * (k + 0.5) / n
            zc = z0 + h * 0.55
            if ax == 'x':
                pos = lambda dx, out: (u + dx, sgn * (off + out), 0)
                sz = lambda a, b, c: (a, b, c)
            else:
                pos = lambda dx, out: (sgn * (off + out), u + dx, 0)
                sz = lambda a, b, c: (b, a, c)
            p = pos(0, 0.04); G.box(R, 'wframe', sz(1.2, 0.08, 1.5), frame, (p[0], p[1], zc))
            p = pos(0, 0.07); G.box(R, 'wglass', sz(0.95, 0.04, 1.25), glass, (p[0], p[1], zc))
            p = pos(0, 0.07); G.box(R, 'wmull', sz(0.07, 0.05, 1.25), frame, (p[0], p[1], zc))
            for sx in (-0.95, 0.95):
                p = pos(sx, 0.06); G.box(R, 'shutter', sz(0.55, 0.05, 1.45), shutter, (p[0], p[1], zc))
            p = pos(0, 0.12); G.box(R, 'sill', sz(1.35, 0.2, 0.08), frame, (p[0], p[1], zc - 0.8))
            if box is not None:
                p = pos(0, 0.28); G.box(R, 'fbox', sz(1.1, 0.28, 0.28), sill or frame, (p[0], p[1], zc - 0.95))
                p = pos(0, 0.3); b = G.box(R, 'fbloom', sz(1.05, 0.3, 0.22), box, (p[0], p[1], zc - 0.72), bevel=0.08)


def chalet(name, loc, rot, rnd, col_roof, small=False):
    """detailed alpine chalet (Dec 12): grey stone plinth, plastered ground floor, dark larch upper floor, modelled windows
    with frames + mullions + painted shutters + sills + flower boxes, slatted wooden balcony on brackets, front door with a
    little porch roof, steep gable roof with overhang, fascia boards, ridge cap, chimney with cap, solar panels or a dormer,
    garden with lawn, path, hedge + a small tree. Local x = width; front faces local -y."""
    R = G.root(name, loc, rot)
    w = rnd.uniform(9, 13) if not small else rnd.uniform(6, 8)
    d = rnd.uniform(9, 12) if not small else rnd.uniform(6, 8)
    h1 = rnd.uniform(3.2, 3.8); h2 = rnd.uniform(2.8, 3.3) if not small else 0.0
    wallc = ['#f6f1e4', '#f2e6cf', '#eadfcc', '#f4ece0'][rnd.randint(0, 3)]
    wall = MT.solid(wallc, rough=0.95, name='chwall_%s' % wallc)
    woodc = ['#6b4a32', '#7a5536', '#5a3e2a'][rnd.randint(0, 2)]
    wood = MT.solid(woodc, name='chwood_%s' % woodc)
    stone = MT.solid('#9a958c', rough=1.0, name='chstone')
    glass = MT.solid('#3f5f78', rough=0.4, name='chglass'); frame = MT.solid('#f8f5ee', name='chframe')
    shc = ['#3f6f52', '#a8413a', '#3f6fa8', '#6b4a32'][rnd.randint(0, 3)]; shutter = MT.solid(shc, name='chshut_%s' % shc)
    bloom = MT.solid(['#e2574c', '#f08fb0', '#f2b33d', '#d9542e'][rnd.randint(0, 3)], rough=0.95, name='chbloom')
    G.box(R, 'plinth', (w + 0.3, d + 0.3, 0.7), stone, (0, 0, 0.35))
    G.box(R, 'ground', (w, d, h1 - 0.7), wall, (0, 0, 0.7 + (h1 - 0.7) / 2))
    nfx = max(1, int(w / 3.2)); nfy = max(1, int(d / 3.4))
    _windows(R, w, d, 0.7, h1 - 0.7, nfx, nfy, glass, frame, shutter)
    # front door + porch roof (on the front, between windows)
    G.box(R, 'door', (1.1, 0.12, 2.1), wood, (w * 0.32 if nfx > 1 else w * 0.38, -d / 2 - 0.06, 0.7 + 1.05))
    G.box(R, 'porch', (1.8, 1.2, 0.12), wood, (w * 0.32 if nfx > 1 else w * 0.38, -d / 2 - 0.6, 0.7 + 2.45), rot=(math.radians(-12), 0, 0))
    G.box(R, 'step', (1.5, 0.7, 0.2), stone, (w * 0.32 if nfx > 1 else w * 0.38, -d / 2 - 0.35, 0.1))
    hh = h1
    if h2:
        G.box(R, 'upper', (w, d, h2), wood, (0, 0, h1 + h2 / 2))
        for k in range(int(h2 / 0.45)):                       # horizontal plank lines
            G.box(R, 'plank', (w + 0.04, d + 0.04, 0.04), MT.solid('#4a3222', name='chplank'), (0, 0, h1 + 0.3 + k * 0.45))
        _windows(R, w, d, h1, h2, nfx, nfy, glass, frame, shutter, box=bloom, sill=wood)
        # slatted balcony on brackets across the front
        bw = w * 0.86
        G.box(R, 'balc', (bw, 1.3, 0.16), wood, (0, -d / 2 - 0.65, h1 + 0.08))
        for sx in (-bw / 2 + 0.3, 0, bw / 2 - 0.3):
            G.box(R, 'bracket', (0.14, 1.1, 0.14), wood, (sx, -d / 2 - 0.55, h1 - 0.35), rot=(math.radians(35), 0, 0))
        G.box(R, 'baltop', (bw, 0.12, 0.1), wood, (0, -d / 2 - 1.26, h1 + 1.0))
        for k in range(int(bw / 0.32)):
            G.box(R, 'slat', (0.12, 0.05, 0.86), wood, (-bw / 2 + 0.16 + k * 0.32, -d / 2 - 1.26, h1 + 0.55))
        G.box(R, 'balflowers', (bw * 0.9, 0.25, 0.25), bloom, (0, -d / 2 - 1.36, h1 + 1.15), bevel=0.08)
        hh = h1 + h2
    # roof: gable with overhang, fascia, ridge cap, chimney, solar or dormer
    rr = MT.solid(col_roof[rnd.randint(0, len(col_roof) - 1)], name='chroof')
    o = 0.9; rh = w * 0.42
    me = bpy.data.meshes.new('roof')
    me.from_pydata([(-w / 2 - o, -d / 2 - o, hh - 0.1), (w / 2 + o, -d / 2 - o, hh - 0.1), (w / 2 + o, d / 2 + o, hh - 0.1), (-w / 2 - o, d / 2 + o, hh - 0.1),
                    (0, -d / 2 - o, hh + rh), (0, d / 2 + o, hh + rh)], [], [(1, 2, 5, 4), (3, 0, 4, 5)])
    MP._link(R, me, 'roof', rr)
    me = bpy.data.meshes.new('gable')
    me.from_pydata([(-w / 2, -d / 2, hh), (w / 2, -d / 2, hh), (0, -d / 2, hh + rh - 0.3),
                    (w / 2, d / 2, hh), (-w / 2, d / 2, hh), (0, d / 2, hh + rh - 0.3)], [], [(0, 1, 2), (3, 4, 5)])
    MP._link(R, me, 'gable', wood)
    slope = math.atan2(rh, w / 2 + o); sl = math.hypot(rh, w / 2 + o)
    for sx in (-1, 1):
        G.box(R, 'fascia', (0.12, d + 2 * o, 0.3), MT.solid('#f8f5ee', name='chframe'), (sx * (w / 2 + o), 0, hh - 0.15))
    G.box(R, 'ridge', (0.35, d + 2 * o + 0.1, 0.25), MT.solid('#3a3f46', name='ridgecap'), (0, 0, hh + rh + 0.05))
    G.box(R, 'gableX', (0.18, 0.12, 1.6), frame, (0, -d / 2 - o, hh + rh - 0.9))      # little gable cross-beam detail
    G.box(R, 'chimney', (0.8, 0.8, 2.2), MT.solid('#e6dccb', name='chimney'), (-w * 0.22, d * 0.22, hh + rh * 0.5))
    G.box(R, 'chcap', (1.0, 1.0, 0.15), MT.solid('#3a3f46', name='ridgecap'), (-w * 0.22, d * 0.22, hh + rh * 0.5 + 1.2))
    if not small and rnd.random() < 0.45:
        pw = d * 0.55
        for k in range(2):
            G.box(R, 'solar', (sl * 0.36, pw / 2 - 0.1, 0.05), MT.solid('#2f4a6e', rough=0.5, name='solar'),
                  ((w / 2 + o) * (0.45), -pw / 4 + k * pw / 2 - d * 0.05, hh - 0.1 + rh * 0.55 + 0.06), rot=(0, -slope, 0))
    elif not small:
        G.box(R, 'dormer', (2.0, 1.8, 1.4), wall, (w * 0.22, 0, hh + rh * 0.42))
        G.box(R, 'dwin', (0.06, 1.1, 0.8), glass, (w * 0.22 + 1.02, 0, hh + rh * 0.42))
        G.box(R, 'droof', (2.4, 2.2, 0.12), rr, (w * 0.22, 0, hh + rh * 0.42 + 0.8))
    if not small:
        G.box(R, 'garden', (w + 3, 4.0, 0.04), MT.solid('#86b45e', name='lawnm'), (0, d / 2 + 2.2, 0.03))
        G.box(R, 'gpath', (1.0, 4.0, 0.05), MT.solid('#e2d9c6', name='pathm'), (-w * 0.3, d / 2 + 2.2, 0.035))
        b = G.ball(R, 'hedge', 1.0, MT.solid('#4c8a3c', rough=0.95, name='tree_1'), (w / 2 - 0.5, d / 2 + 2.2, 0.8), seg=10, rings=7); b['facet_deg'] = 40
        G.cyl(R, 'gtrunk', 0.1, 1.6, MT.solid('#6b4a32', name='trunk'), (w * 0.1, d / 2 + 2.6, 0), seg=6)
        b = G.ball(R, 'gtree', 1.1, MT.solid(['#e0782f', '#f0a83a', '#5d9a44'][rnd.randint(0, 2)], rough=0.95, name='gtree'), (w * 0.1, d / 2 + 2.6, 2.3), seg=10, rings=7); b['facet_deg'] = 40
    MP.merge_children(R)
    return R


def church(name, loc):
    R = G.root(name, loc)
    wall = MT.solid('#f4efe4', name='churchwall'); roof = MT.solid('#5a5f66', name='churchroof')
    G.box(R, 'nave', (12, 26, 10), MP.window_grid('church_win', '#5f7f99', '#4f6f89', '#f4efe4', cols=2.6, rows=4.5), (0, 2, 5))
    me = bpy.data.meshes.new('nroof'); w, d, h = 12, 26, 10
    me.from_pydata([(-w / 2 - 0.5, -11.5, h), (w / 2 + 0.5, -11.5, h), (w / 2 + 0.5, 15.5, h), (-w / 2 - 0.5, 15.5, h), (0, -11.5, h + 6), (0, 15.5, h + 6)],
                   [], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)])
    MP._link(R, me, 'nroof', roof)
    G.box(R, 'tower', (6, 6, 26), wall, (0, -14, 13))
    G.box(R, 'clock', (2.2, 0.1, 2.2), MT.solid('#f2c230', name='clockface'), (0, -17.06, 20))
    G.cyl(R, 'spire', 4.3, 16, MT.solid('#3e6f5e', name='spire_green'), (0, -14, 26), r2=0.15, seg=4, rot=(0, 0, math.pi / 4), smooth=False)
    G.ball(R, 'ball', 0.4, MT.solid('#e8b94a', name='gold'), (0, -14, 42.4), seg=8, rings=6)
    G.box(R, 'yard', (20, 40, 0.04), MT.solid('#86b45e', name='lawnm'), (0, 0, 0.03))
    return R


def garden(c, hd, rnd):
    x, y = c
    G.box(None, 'park', (18, hd * 2, 0.06), MT.solid('#86b45e', name='lawnm'), (x, y, 0.58))
    G.box(None, 'path', (2.0, hd * 2, 0.07), MT.solid('#e2d9c6', name='pathm'), (x, y, 0.585))
    for k in range(6):
        maple((x + (-5 if k % 2 else 5), y - hd + 3 + k * (hd * 2 - 6) / 5), rnd,
              [MT.solid(h, rough=0.95, name='maple_%s' % h) for h in ('#e0782f', '#d9542e', '#f0a83a')], MT.solid('#6b4a32', name='trunk'))


def maple(p, rnd, leaf, trunk):
    x, y = p
    G.cyl(None, 'trunk', 0.16, 3.0, trunk, (x, y, 0.62), seg=6)
    for k in range(4):
        b = G.ball(None, 'maple', rnd.uniform(1.3, 1.9), leaf[rnd.randint(0, len(leaf) - 1)],
                   (x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(-0.6, 0.6), 4.0 + rnd.uniform(0, 1.4)), seg=10, rings=7)
        b['facet_deg'] = 40


def street_tree(p, rnd):
    x, y = p
    G.cyl(None, 'trunk', 0.13, 3.0, MT.solid('#6b4a32', name='trunk'), (x, y, 0.62), seg=6)
    for k in range(3):
        b = G.ball(None, 'canopy', rnd.uniform(1.0, 1.3), MT.solid(['#f0a83a', '#e0782f', '#e8b84a'][k], rough=0.95, name='maple_s%d' % k),
                   (x + rnd.uniform(-0.3, 0.3), y + rnd.uniform(-0.4, 0.4), 4.0 + k * 0.45), seg=10, rings=7)
        b['facet_deg'] = 40


def pine(name, loc, h):
    G.cyl(None, 'pine', h * 0.28, h, MT.solid('#2f5e3e', rough=0.95, name='pine'), loc, r2=0.1, seg=7, smooth=False)


def lamp(p):
    x, y = p
    pole = MT.solid('#2f3a34', name='lamppole2')
    G.cyl(None, 'lamp', 0.07, 4.2, pole, (x, y, 0.62), seg=6)
    G.cyl(None, 'lanternbox', 0.25, 0.55, MT.solid('#fff1c8', name='lamphead2'), (x, y, 4.8), r2=0.15, seg=6)
    G.cyl(None, 'lanterncap', 0.32, 0.25, pole, (x, y, 5.35), r2=0.02, seg=6)


def pedal_boat(name, loc, rot, col='#f6f3ea'):
    R = G.root(name, loc, rot)
    G.box(R, 'hull', (2.6, 1.6, 0.5), MT.solid(col, name='pedal_%s' % col), (0, 0, 0.2), bevel=0.2)
    G.box(R, 'seat', (0.8, 1.2, 0.4), MT.solid('#3f8fd2', name='pedalseat'), (-0.2, 0, 0.6), bevel=0.1)
    G.ball(R, 'swanneck', 0.35, MT.solid('#f8f5ee', name='swan'), (1.2, 0, 1.0), scale=(0.6, 0.6, 1.6), seg=8, rings=6)
    for k in range(2):
        MP.person(name + '_p%d' % k, (-0.2, -0.3 + k * 0.6, 0.45), 0, shirt=['#e2574c', '#f2b33d'][k], sit=True).parent = R
    return R


def paddle_steamer(name, loc, rot=0.0):
    """white lake paddle steamer: long hull, two decks with window bands, red-banded funnel, side paddle boxes, flag"""
    R = G.root(name, loc, rot)
    MP.hull(R, 48, 9, 3.2, col='#f6f3ea', stripe='#2f4a6e')
    deck = MT.solid('#f8f5ee', name='steamdeck'); glass = MT.solid('#2c3e50', rough=0.4, name='busglass')
    for k, (L, W, z) in enumerate(((34, 7.4, 2.4), (24, 6.6, 5.0))):
        G.box(R, 'deckh', (L, W, 2.4), deck, (-2, 0, z + 1.2), bevel=0.2)
        G.box(R, 'dwin', (L * 0.92, W + 0.04, 0.9), glass, (-2, 0, z + 1.4))
        G.box(R, 'droof', (L + 1, W + 0.6, 0.2), MT.solid('#c9a77c', name='steamroof'), (-2, 0, z + 2.5))
    for sy in (-1, 1):
        G.cyl(R, 'paddlebox', 3.2, 1.4, MT.solid('#f8f5ee', name='steamdeck'), (2, sy * 4.6, 1.0), rot=(math.pi / 2, 0, 0), seg=16)
    G.cyl(R, 'funnel', 1.2, 5.0, MT.solid('#2a2e33', name='funnel'), (1, 0, 7.5), seg=12)
    G.cyl(R, 'fband', 1.25, 0.9, MT.solid('#d8352a', name='funnelband'), (1, 0, 11.0), seg=12)
    for k in range(10):
        MP.person(name + '_pp%d' % k, (-12 + k * 2.6, (-1) ** k * 2.6, 7.6), 0, shirt=['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea'][k % 4]).parent = R
    return R


def _crowd(rnd, tag, n_want, xr, yr, occ, z):
    shirts = ['#e2574c', '#3f8fd2', '#f2b33d', '#f6f3ea', '#58b46a', '#f08fb0', '#2f3e5a']
    skins = ['#e8b896', '#c98e64', '#8a5a3c', '#f1c9a5']
    n = 0
    for k in range(n_want * 15):
        if n >= n_want:
            break
        x = rnd.uniform(*xr); y = rnd.uniform(min(yr), max(yr))
        if any(abs(x - cx) < hw + 0.35 and abs(y - cy) < hd + 0.35 for cx, cy, hw, hd in occ):
            continue
        occ.append((x, y, 0.3, 0.3)); n += 1
        MP.person('%s%d' % (tag, n), (x, y, z), rnd.choice((90, 270)) + rnd.uniform(-25, 25), shirt=shirts[n % 7],
                  pants=['#2f3e5a', '#e8e4da', '#3f6fa8'][n % 3], skin=skins[n % 4])


def _traffic(rnd):
    """2 lanes on the lakeside road; each lane moves as one (no catching up), >= 9 m gaps; a little yellow post bus"""
    cols = ['#f6f3ea', '#d8352a', '#3f6fa8', '#2f3e48', '#e8e4da', '#58b46a', '#f2b33d', '#9b6fd0']
    for li, (lx, dirn, dist) in enumerate(((-2.5, +1, 36.0), (2.5, -1, 34.0))):
        y = 44.0 - (dist + 1 if dirn > 0 else 0); k = 0; bus_done = False      # road starts at the cross street (y 46)
        lo = FAR - 30 + (dist if dirn < 0 else 0)
        while y > lo:
            is_bus = not bus_done and li == 1 and 0 > y > -40
            bus_done = bus_done or is_bus
            L = 10.5 if is_bus else 4.2
            if is_bus:
                ob = MP.bus('postbus', (lx, y - L / 2, 0.6), 90 if dirn > 0 else -90, col='#f2c230', double=False)
            else:
                ob = MP.car('car%d_%d' % (li, k), (lx, y - L / 2, 0.6), 90 if dirn > 0 else -90, col=cols[(k + li * 3) % 8])
            ob.keyframe_insert('location', frame=1); ob.location.y += dirn * dist; ob.keyframe_insert('location', frame=192)
            for fc in M._fcurves(ob.animation_data):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
            y -= L + rnd.uniform(10, 28); k += 1
