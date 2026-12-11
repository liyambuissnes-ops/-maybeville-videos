"""Map 1: Golden Hour Beach (own design). A curved bay with a broad sweep of water: turquoise shallows fading to deep blue,
a pale sand crescent with a foam line, dunes and palms behind, a boardwalk, a lifeguard hut, umbrellas and towels,
a few small sailboats on the water. Low warm sun. Camera: high over the water, glides in along the bay and settles
lower, turning slightly toward the beach (broad water framing)."""
import math, random
import bpy
from mathutils import Vector, noise
import map_common as M
import mats as MT, geo as G
import map_props as MP

TITLE = 'Golden Hour Beach'


def shore(x):
    """shoreline y as a gentle bay"""
    return 10.0 * math.cos(x / 34.0) + 2.0 * math.sin(x / 9.0) - 6.0


def land_h(x, y):
    d = y - shore(x)                                   # >0 = land side
    if d < 0:
        return max(-3.0, d * 0.12)                     # seabed slopes down under the water
    dune = 1.4 * max(0.0, min(1.0, (d - 10) / 14)) * (0.6 + 0.4 * noise.noise(Vector((x * 0.08, y * 0.08, 1.0))))
    hills = max(0.0, (d - 40) * 0.12) * (0.7 + 0.5 * noise.noise(Vector((x * 0.03, y * 0.03, 2.0))))
    return d * 0.035 + dune + hills


def land_col(x, y, z):
    d = y - shore(x)
    if d < 0:
        return '#d9c79a'
    if d < 1.2:
        return '#cdb88a'                               # wet sand
    if d < 13 + 3 * noise.noise(Vector((x * 0.1, 0, 0))):
        return M.jitter('#ecd6a4', x, y, 0.03)          # dry sand
    if d < 17:
        return M.jitter('#a9b46a', x, y, 0.05)          # dune grass edge
    return M.jitter('#8db35a' if z < 6 else '#7aa452', x, y, 0.07)


WATER = [(0, '#9fe8da'), (3, '#6fd3cf'), (10, '#45b6c8'), (26, '#2f95c0'), (70, '#2878b0')]


def water_col(x, y, z):
    """smooth per-vertex ramp: turquoise shallows -> deep blue"""
    d = shore(x) - y + 1.5 * noise.noise(Vector((x * 0.05, y * 0.05, 3.0)))
    return M.mix(WATER, d)


def build():
    rnd = random.Random(7)
    M.grid_mesh('land', -120, 120, -60, 120, 140, land_h, land_col)
    wm = M.vcol_mat('water_m', rough=0.95)
    M.grid_mesh('water', -160, 160, -200, 40, 220, lambda x, y: 0.0 if y < shore(x) + 2 else -0.5, water_col, mat=wm, smooth_col=True)
    # foam: two thin white lines hugging the shore
    xs = [x * 1.5 for x in range(-80, 81)]
    M.strip('foam', [(x, shore(x) - 0.4) for x in xs], 0.45, 0.03, '#f4f1e6')
    M.strip('foam2', [(x, shore(x) - 2.6 + 0.4 * math.sin(x / 5)) for x in xs], 0.25, 0.02, '#cdeee8')
    # boardwalk along the back of the beach
    bw = [(x, shore(x) + 15.5) for x in [x * 2.0 for x in range(-30, 31)]]
    wood = MT.solid('#a3784a', rough=0.95, name='boardwalk_m')
    M.strip('boardwalk', bw, 2.2, lambda x, y: land_h(x, y) + 0.25, '#a3784a', mat=wood)
    # palms along the dunes
    for k in range(26):
        x = -70 + k * 5.5 + rnd.uniform(-1.5, 1.5); y = shore(x) + rnd.uniform(18, 26)
        M.palm('palm%d' % k, (x, y, land_h(x, y) - 0.1), h=rnd.uniform(4.5, 6.5), lean=rnd.uniform(5, 18), rot=rnd.uniform(0, 6.28), seed=k)
    # umbrellas + towels on the sand
    cols = ['#e2574c', '#f2b33d', '#3f8fd2', '#f08fb0', '#ffffff', '#58b46a']
    for k in range(18):
        x = -45 + k * 5 + rnd.uniform(-1.5, 1.5); y = shore(x) + rnd.uniform(4, 10); z = land_h(x, y)
        c = cols[k % len(cols)]
        R = G.root('umb%d' % k, (x, y, z))
        G.cyl(R, 'pole', 0.04, 2.2, MT.solid('#f2efe6', name='pole_m'), (0, 0, 0), seg=6)
        G.cyl(R, 'canopy', 1.2, 0.45, MT.solid(c, rough=0.9, name='umb_%s' % c), (0, 0, 1.85), r2=0.05, seg=10, smooth=False)
        tc = cols[(k + 2) % len(cols)]
        G.box(R, 'towel', (0.9, 1.8, 0.02), MT.solid(tc, rough=0.95, name='towel_%s' % tc), (1.1, 0.3, 0.01), rot=(0, 0, rnd.uniform(-0.4, 0.4)))
    # lifeguard tower (detailed) facing the sea
    x, y = 8.0, shore(8.0) + 7.0
    MP.lifeguard_tower('lifeguard', (x, y, land_h(x, y)), rot=0.0)
    # boats: sailboats + motorboats, varied sizes, heading different ways
    sails = ['#ffffff', '#f2b33d', '#ffffff', '#e2574c', '#ffffff']
    stripes = ['#2f6b9a', '#e2574c', '#2f8a6a', '#2f6b9a', '#f2b33d']
    spots = [(-30, -30), (12, -42), (34, -24), (-8, -62), (55, -55), (-48, -55), (24, -80), (-20, -18)]
    for k, (bx, by) in enumerate(spots):
        if k in (2, 7):
            MP.motorboat('mboat%d' % k, (bx, by, 0.05), rnd.uniform(0, 6.28), L=rnd.uniform(4.0, 5.0), stripe=stripes[k % 5])
        else:
            MP.sailboat('sboat%d' % k, (bx, by, 0.05), rnd.uniform(0, 6.28), L=rnd.uniform(5.0, 7.5), sail=sails[k % 5], stripe=stripes[k % 5])
    # tree clumps on the hills behind
    tm = [MT.solid(h, rough=0.9, name='hilltree_%s' % h) for h in ('#4f8a3c', '#5d9a44', '#467d36')]
    trunk = MT.solid('#6e4c2e', name='hilltrunk')
    for k in range(140):
        x = rnd.uniform(-110, 110); y = shore(x) + rnd.uniform(30, 110)
        if abs(noise.noise(Vector((x * 0.04, y * 0.04, 5.0)))) < 0.12:
            continue
        z = land_h(x, y); s = rnd.uniform(1.6, 2.8)
        R = G.root('ht%d' % k, (x, y, z))
        G.cyl(R, 'trunk', 0.18 * s / 2, s * 0.6, trunk, (0, 0, 0), seg=6)
        G.ball(R, 'crown', s, tm[k % 3], (0, 0, s * 1.1), scale=(1, 1, 1.15), seg=8, rings=6)
    # wooden pier into the water
    px = -14.0; py0 = shore(px) + 3
    pm = MT.solid('#9a6e42', rough=0.95, name='pier_m')
    R = G.root('pier', (px, 0, 0))
    G.box(R, 'deck', (2.4, 34, 0.2), pm, (0, py0 - 17, 1.1))
    for k in range(12):
        for sx in (-1.1, 1.1):
            G.cyl(R, 'post', 0.12, 2.6, MT.solid('#6e4c2e', name='post_m'), (sx, py0 - 1 - k * 3, -1.4), seg=6)
    # square platform at the pier end, café on it
    G.box(R, 'platform', (7.0, 7.0, 0.2), pm, (0, py0 - 37, 1.1))
    for sx in (-3.3, 0, 3.3):
        for sy in (-3.3, 0, 3.3):
            G.cyl(R, 'ppost', 0.14, 2.6, MT.solid('#6e4c2e', name='post_m'), (sx, py0 - 37 + sy, -1.4), seg=6)
    MP.pier_cafe('pier_cafe', (px, py0 - 38.2, 1.2), rot=math.pi)
    rail = MT.solid('#f2ead8', name='pier_rail')
    for sx in (-1.15, 1.15):
        G.rod(R, (sx, py0 - 0.5, 2.05), (sx, py0 - 33, 2.05), 0.04, rail, name='pier_rail', seg=6)
        for k in range(12):
            G.rod(R, (sx, py0 - 0.5 - k * 2.85, 1.2), (sx, py0 - 0.5 - k * 2.85, 2.05), 0.035, rail, name='pier_bal', seg=5)
    for k in range(17):
        G.box(R, 'plank_gap', (2.4, 0.03, 0.02), MT.solid('#6e4c2e', name='gap_m'), (0, py0 - 1 - k * 2.0, 1.21))
    # golden hour: low warm sun from the sea side-left, peach-gold sky
    M.sky([(0.5, '#ffe2a8'), (0.53, '#ffc993'), (0.6, '#f6b3a6'), (0.75, '#b9c6e4'), (0.95, '#8fb0de')], strength=1.6)
    M.sun(16, 200, 6.0, (1.0, 0.78, 0.55))
    # silk camera: 8 s @ 24 fps. Starts high over the sea, glides toward the beach and down, easing in and out.
    return dict(cam=[(1, (-70, -70, 46), (-20, -6, 0)),
                     (96, (-30, -58, 26), (-4, -4, 0)),
                     (192, (8, -62, 11), (-13, -30, 2))], lens=24)
