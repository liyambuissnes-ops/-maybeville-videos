"""OUTSIDE THE HOUSE (27-35) + the Christmas living room. Sets only, own layouts; sky + sun from the presets."""
import math, random
import bpy
from mathutils import Vector
import rk
from rk import m, wood
import geo as G, mats as MT, tex2 as TX, props as P, props2 as P2, props3 as P3


def _Lout(cam, c=(0, 1.5, 1.0), size=(8, 8, 4), **kw):
    d = dict(c=c, size=size, cam=cam, window=None, lamps=[])
    d.update(kw)
    return d


def _porch_house(variant, halloween=False):
    night = variant in ('outnight', 'night')
    Y = 2.6; found = 0.45; dk = 1.7
    h = rk.house_front('house', -3.4, 3.4, Y, h=3.2, siding_col='#e2c896' if not halloween else '#b9a27a', door=0.0,
                       door_col='#2f6b6b' if not halloween else '#4a2a3a', night=night, found=found,
                       windows=((-1.75, found + 1.45, 0.95, 1.2), (1.75, found + 1.45, 0.95, 1.2)), shutters='#2f4f55' if not halloween else '#2b2522', eave=False)
    rk.gable_body('house', -3.4, 3.4, Y, 3.2, depth=7.5, pitch=34, siding=P2.siding('#e2c896' if not halloween else '#b9a27a'), roof_col='#6a3a2a')
    # wide shot: neighbours either side, sidewalk + street in the foreground
    rk.neighbour('nb_l', -13.0, -8.0, Y + 1.2, col='#9fb8c8', roof='#3a3a44', night=night, seed=1)
    rk.neighbour('nb_r', 8.0, 13.0, Y + 0.8, col='#e8b8a0', roof='#5a3a2a', night=night, seed=2)
    P2.curb_sidewalk2(None, -30, 30, -6.6, walk_w=1.6, road_w=8.0)
    rk.tree('street_tree_l', (-6.0, -5.75, 0), 0, None, h=5.2, leaf='#5a8a40' if not halloween else '#c4742a')
    rk.tree('yard_tree_r', (6.2, 3.8, 0), 0, None, h=5.8, leaf='#4f7a3a' if not halloween else '#a8502a')
    P2.porch2('porch', (0, Y - dk, 0), 0, None, w=4.6, d=dk, deck_h=found, wood='#9a6a3e', rail='#efe4cc')
    for sx in (-1, 1):
        G.box(None, 'porch_post', (0.14, 0.14, 2.45), m('#efe4cc', 0.6), (sx * 2.2, Y - dk + 0.1, found + 1.22), bevel=0.008)
    G.box(None, 'porch_beam', (4.7, 0.18, 0.22), m('#efe4cc', 0.6), (0, Y - dk + 0.1, found + 2.5), bevel=0.008)
    G.box(None, 'porch_roof', (4.9, dk + 0.4, 0.08), MT.stripes('#6a3a2a', '#5a2f22', freq=7.0, axis='Y', name='porch_shingle'),
          (0, Y - dk / 2, found + 2.75), rot=(math.radians(-12), 0, 0))
    G.box(None, 'porch_ceiling', (4.6, dk, 0.03), m('#9fc4c8', 0.8), (0, Y - dk / 2 + 0.05, found + 2.58))
    on = night
    P2.porch_light2(h.F['back'], 0.75, found + 1.75, 0.0, on=on, power=45)
    G.box(None, 'mat', (0.8, 0.5, 0.015), MT.weave('#b98a4a', 90.0, bump=0.4), (0, Y - 0.35, found + 0.008))
    P2.mailbox2('mailbox', (1.0, Y - 0.08, found + 1.1), 0, None, colour='#2b2522', flag_up=False) if False else None
    G.box(h.F['back'], 'house_number', (0.3, 0.02, 0.12), m('#2b2522', 0.6), (-0.75, -0.03, found + 1.9))
    G.text(h.F['back'], '27', 0.09, m('#e9c46a', 0.5), (-0.75, -0.045, found + 1.9))
    rk.path_slabs(0.0, -4.95, Y - dk - 0.9)
    rk.ground(rk.lawn(False), 0, 8.4, w=70, d=30)
    for sx in (-1, 1):
        rk.bush('bush%d' % sx, (sx * 2.9, Y - 0.35, 0), r=0.55, flowers=None if halloween else ('#e9573f', '#f6c453'), seed=3 + sx)
    rk.tree('tree', (-4.2, 0.8, 0), 0, None, h=5.0, leaf='#5a8a40' if not halloween else '#b8642a')
    rk.backdrop(15.0, night=night)
    rk.grass_tufts(-4.5, -0.65, -4.9, 1.6, n=6000, seed=7)
    rk.grass_tufts(0.65, 4.5, -4.9, 1.6, n=6000, seed=8)
    P2.fence2('fence', (2.6, -0.6, 0), 0, None, L=3.0, h=0.9, colour='#efe4cc')
    return h, Y, dk, found, night


# ============================================================ 27. front porch
def build_porch(variant='sun'):
    """warm clapboard house with a teal door under a porch roof: two rocking chairs, planters, porch light, house
    number, flower bushes, stone path, picket fence, tree. Night: porch light + glowing windows."""
    h, Y, dk, found, night = _porch_house(variant)
    for k, sx in enumerate((-1.45, 1.4)):
        rc = rk.rocker2('porch_rocker%d' % k, (sx, Y - 0.75, found), -15 * (1 if sx < 0 else -1) + 0, wood_='#efe4cc', cushion='#c4532f')
    G.box(None, 'side_table', (0.35, 0.35, 0.45), wood('#8a5530'), (-0.95, Y - 0.6, found + 0.225), bevel=0.004)
    P.mug('porch_mug', (-0.95, Y - 0.6, found + 0.45), 0, None, col='#2f6b9a')
    for k, sx in enumerate((-0.65, 0.65)):
        P2.planter2('planter%d' % k, (sx, Y - dk + 0.25, found), 0, None, pot='#c4532f', flower=('#e9573f', '#f6c453')[k])
    rk.mailbox('mailbox', (2.5, -0.6, 0), 0, col='#2f4f6f')
    G.rod(None, (-0.3, Y - 0.1, found), (-0.3, Y - 0.1, found + 0.01), 0.01, m('#000000'), 'x', seg=4)
    cam = ((2.1, -7.3, 1.6), (-0.2, 2.0, 1.75), 20)
    return dict(L=_Lout(cam[0], c=(0, Y - 1, 1.2), sun_az=215, sun_el=40), cam=cam, focus=(0, Y - 1.0, 1.2), fstop=6.0)


# ============================================================ 34. Halloween porch
def build_halloween_porch(variant='outnight'):
    """same kind of porch dressed for Halloween: carved lit pumpkins on the steps, cobwebs, orange string lights,
    bat cut-outs on the siding, a candy bowl on a stool, hay bale + scarecrow scarf, purple door."""
    h, Y, dk, found, night = _porch_house(variant, halloween=True)
    for k, (x, y, z, r_) in enumerate(((-0.45, Y - dk - 0.2, found * 0.25, 0.17), (0.48, Y - dk - 0.5, found * 0.5 - 0.1, 0.14), (-0.5, Y - dk - 0.55, 0.0, 0.2),
                                        (1.2, Y - 0.5, found, 0.22), (-1.3, Y - 0.6, found, 0.18))):
        P2.pumpkin2('pumpkin%d' % k, (x, y, z), 0, None, r=r_, face=True, lit=True)
    P2.cobweb2(None, (-2.15, Y - dk + 0.12, found + 2.4), 0.5); P2.cobweb2(None, (2.15, Y - dk + 0.12, found + 2.4), 0.4)
    pts = [Vector(p) for p in G.sag(Vector((-2.2, Y - dk + 0.05, found + 2.42)), Vector((2.2, Y - dk + 0.05, found + 2.42)), 22, 0.18)]
    G.tube(None, [tuple(p) for p in pts], 0.004, m('#2b2522'), 'light_wire')
    for k, p in enumerate(pts[1:-1]):
        G.ball(None, 'bulb', 0.025, MT.emission(('#ff8a2a', '#b05aff')[k % 2], 8.0), (p.x, p.y, p.z - 0.03), seg=8, rings=6)
    G.point_light(None, 'string_glow', (0, Y - dk, found + 2.2), 40 if night else 6, (1.0, 0.55, 0.25), 1.0)
    for k, (u, z, s) in enumerate(((-2.4, 2.6, 0.25), (-1.0, 2.9, 0.2), (2.5, 2.4, 0.3), (1.2, 2.95, 0.18))):
        me = bpy.data.meshes.new('bat')
        me.from_pydata([(-s, 0, 0), (-s * 0.5, 0, s * 0.25), (0, 0, 0.05 * s), (s * 0.5, 0, s * 0.25), (s, 0, 0), (s * 0.4, 0, -s * 0.15), (0, 0, -s * 0.25), (-s * 0.4, 0, -s * 0.15)], [], [tuple(range(8))])
        ob = bpy.data.objects.new('bat', me); bpy.context.scene.collection.objects.link(ob); ob.parent = h.F['back']; ob.location = (u, -0.03, z); me.materials.append(m('#1c1418', 0.8))
    G.box(None, 'hay_bale', (0.8, 0.45, 0.42), MT.stripes('#d9b25a', '#c49a4a', freq=40.0, axis='Z', name='hay'), (1.55, Y - 0.6, found + 0.21), bevel=0.02)
    G.cyl(None, 'candy_stool', 0.16, 0.5, wood('#5a361e'), (-0.95, Y - 0.55, found), seg=14)
    G.cyl(None, 'candy_bowl', 0.16, 0.08, m('#ff8a2a', 0.6), (-0.95, Y - 0.55, found + 0.5), r2=0.11, seg=18)
    for k in range(8):
        G.box(None, 'candy', (0.04, 0.025, 0.02), m(('#c4322a', '#e9c46a', '#7a3b52', '#3f7a46')[k % 4]), (-0.95 + math.cos(k) * 0.08, Y - 0.55 + math.sin(k) * 0.08, found + 0.59), rot=(0, 0, k))
    cam = ((2.0, -7.2, 1.55), (-0.2, 2.0, 1.65), 20)
    return dict(L=_Lout(cam[0], c=(0, Y - 1, 1.2), sun_az=230, sun_el=8), cam=cam, focus=(0, Y - 1.2, 1.0), fstop=6.0)


def _yard(variant, snow=False):
    night = variant == 'outnight'
    rk.ground(rk.lawn(snow), 0, 2)
    # back fence with neighbour houses beyond
    P2.fence2('fence_back', (-5.0, 5.0, 0), 0, None, L=10.0, h=1.4, colour='#b98a5a', picket=False)
    P2.fence2('fence_side', (3.6, 5.0, 0), -90, None, L=11.0, h=1.4, colour='#b98a5a', picket=False)
    P2.fence2('fence_side_l', (-5.0, -6.0, 0), 90, None, L=11.0, h=1.4, colour='#b98a5a', picket=False)
    for k, (x, col, roof) in enumerate(((-3.2, '#c9a27a', '#6a3a2a'), (2.4, '#9fb8a8', '#4a3a3a'), (-9.0, '#e8b8a0', '#5a3a2a'), (8.2, '#e2c896', '#3a3a44'))):
        nb = rk.house_front('neighbour%d' % k, x - 2.4, x + 2.4, 10.0 + (k % 2) * 0.6, h=3.6, siding_col=col, roof_col=roof, night=night,
                            windows=((-1.1, 2.0, 0.8, 1.0), (1.1, 2.0, 0.8, 1.0)), boxes=False, shutters=None, eave=False)
        rk.gable_body('neighbour%d' % k, x - 2.4, x + 2.4, 10.0 + (k % 2) * 0.6, 3.6, depth=6.5, pitch=33, siding=P2.siding(col), roof_col=roof, chimney=k % 2 == 0)
    # patio by the back door (foreground of the wide shot)
    pv = P2.concrete('#b9b0a2')
    for i in range(5):
        for j in range(3):
            G.box(None, 'paver', (0.78, 0.78, 0.05), pv, (-1.6 + i * 0.8, -4.6 + j * 0.8, -0.013), bevel=0.01)   # Dec 11: near flush (1.2 cm up): feet stood 2.5 cm in
    if not snow:
        gr = G.root('grill', (3.1, -0.6, 0))
        for a in range(3):
            G.rod(gr, (0, 0, 0.55), (math.cos(a * 2.09) * 0.25, math.sin(a * 2.09) * 0.25, 0.0), 0.012, m('#2b2522'), 'grill_leg', seg=6)
        G.ball(gr, 'kettle', 0.3, MT.matte('#2b2522', 0.5, 0.03), (0, 0, 0.75), scale=(1, 1, 0.85), seg=20, rings=12)
        G.cyl(gr, 'kettle_handle', 0.04, 0.06, wood('#8a5530'), (0, 0, 1.0), seg=10)
        for k, (x, r_) in enumerate(((-2.6, 60), (-0.6, -30))):
            ch = G.root('lawn_chair%d' % k, (x, -3.2 if k == 0 else -3.6, 0), r_)
            cc = ('#2f6b9a', '#c4322a')[k]
            G.box(ch, 'seat', (0.55, 0.5, 0.05), m(cc, 0.6), (0, 0, 0.38), rot=(math.radians(-6), 0, 0), bevel=0.01)
            G.box(ch, 'back', (0.55, 0.05, 0.6), m(cc, 0.6), (0, 0.28, 0.68), rot=(math.radians(-18), 0, 0), bevel=0.01)
            for sx in (-1, 1):
                G.box(ch, 'arm', (0.07, 0.55, 0.03), m(cc, 0.6), (sx * 0.31, 0.0, 0.58), bevel=0.006)
                for sy in (-1, 1):
                    G.box(ch, 'leg', (0.04, 0.04, 0.58), m(cc, 0.6), (sx * 0.3, sy * 0.22, 0.29), bevel=0.004)
    for k, (x, y, hh) in enumerate(((-6.0, 7.5, 5.5), (5.5, 8.0, 6.0), (0.0, 9.0, 4.5))):
        rk.tree('bg_tree%d' % k, (x, y, 0), 0, None, h=hh, leaf='#5f8a44', snow=snow)
    if snow:
        G.box(None, 'fence_snow', (10.0, 0.08, 0.06), m('#f4f6f8', 0.9), (0.0, 5.02, 1.43), bevel=0.02)
    # big tree with a tire swing on the left
    rk.tree('big_tree', (-2.4, 2.4, 0), 0, None, h=5.5, leaf='#6a9a46', snow=snow)
    G.rod(None, (-1.9, 2.3, 3.4), (-1.9, 2.3, 0.75), 0.01, m('#c9a06a'), 'swing_rope', seg=6)
    G.torus(None, 'tire_swing', 0.3, 0.1, m('#2b2a28', 0.8), (-1.9, 2.3, 0.6), rot=(math.radians(90), 0, 0), seg=24, rseg=8)
    G.tube(None, [(-2.4, 2.4, 2.9), (-1.6, 2.35, 3.45), (-1.2, 2.3, 3.5)], 0.07, MT.noisy('#5e3d26', '#7a5236', 9.0, 0.9, name='bark'), 'swing_branch')
    rk.backdrop(17.0, snow=snow, night=night)
    rk.tree('yard_tree_l', (-4.2, -1.8, 0), 0, None, h=4.4, leaf='#5a8a40', snow=snow, kind='tall')
    if not snow:
        rk.grass_tufts(-4.8, 3.5, -3.6, 3.0, n=12000, seed=5)
    return night


# ============================================================ 28. backyard with fence + tree
def build_backyard(variant='sun'):
    """summer back yard: tall plank fence, big tree with a tire swing, picnic table with lemonade, raised veggie bed,
    clothesline with laundry, kid's bike on the grass, hose reel, stepping stones, neighbours' roofs beyond."""
    _yard(variant)
    rk.picnic_table('picnic', (1.0, 1.6, 0), -15)
    G.cyl(None, 'lemonade', 0.08, 0.22, m('#f6e27a', 0.3), (0.9, 1.55, 0.77), seg=16)
    for k in range(3):
        G.cyl(None, 'cup', 0.035, 0.1, m(('#c4322a', '#2f6b9a', '#3f7a46')[k], 0.5), (1.2 + k * 0.15, 1.75 - k * 0.05, 0.77), seg=12)
    bed = G.root('veg_bed', (2.4, 3.9, 0))
    G.box(bed, 'bed_frame', (1.8, 0.8, 0.3), wood('#8a5530', 4), (0, 0, 0.15), bevel=0.006)
    G.box(bed, 'soil', (1.7, 0.7, 0.05), m('#4a3020', 0.95), (0, 0, 0.29))
    for k in range(8):
        G.ball(bed, 'veg', 0.12, m('#5a9a3a', 0.85), (-0.7 + k * 0.2, (k % 2) * 0.2 - 0.1, 0.38), seg=10, rings=6)
        if k % 3 == 0:
            G.ball(bed, 'tomato', 0.04, m('#c4322a', 0.6), (-0.68 + k * 0.2, (k % 2) * 0.2 - 0.05, 0.48), seg=8, rings=6)
    for x in (-0.6, 3.0):
        G.rod(None, (x, 4.3, 0), (x, 4.3, 1.9), 0.03, wood('#8a5530'), 'line_post', seg=8)
    G.tube(None, [tuple(p) for p in G.sag(Vector((-0.6, 4.3, 1.85)), Vector((3.0, 4.3, 1.85)), 12, 0.12)], 0.004, m('#efe6d2'), 'clothesline')
    for k, (x, c, w_, hh) in enumerate(((-0.2, '#c4322a', 0.4, 0.5), (0.4, '#f2ead8', 0.6, 0.45), (1.1, '#2f6b9a', 0.35, 0.55), (1.7, '#e9c46a', 0.5, 0.4), (2.4, '#f2b6c4', 0.4, 0.5))):
        G.box(None, 'laundry', (w_, 0.01, hh), MT.weave(c, 160.0), (x, 4.3, 1.82 - hh / 2 - 0.1 * math.sin(k)), bevel=0.003)
    bk = P.bike('bike', (0.0, 0.2, 0.05), 20, None, paint='#2f6b9a')
    bk.rotation_euler = (math.radians(82), 0, math.radians(20))
    G.cyl(None, 'hose_reel', 0.22, 0.12, m('#3f7a46', 0.6), (3.2, 2.6, 0.3), rot=(0, math.radians(90), 0), seg=18)
    for k in range(6):
        G.cyl(None, 'stepping_stone', 0.22, 0.04, P2.concrete('#b9b2a4'), (0.4 - k * 0.15, -0.8 + k * 0.55, -0.018), seg=14)   # Dec 11: 1.2 cm up
    G.ball(None, 'ball', 0.11, MT.stripes('#e9573f', '#f6e7c8', freq=10.0), (-0.9, 0.8, 0.11), seg=14, rings=8)
    cam = ((2.3, -6.2, 1.75), (-0.2, 3.5, 1.45), 20)
    return dict(L=_Lout(cam[0], c=(0.5, 2.5, 1.0), sun_az=200, sun_el=42 if variant == 'sun' else 9), cam=cam, focus=(0.6, 1.8, 0.8), fstop=7.0)


# ============================================================ 29. backyard in snow
def build_backyard_snow(variant='snow'):
    """same yard under fresh snow: snowman with a red scarf, sled with a rope, snow-capped fence and picnic table,
    bird feeder, footprints, frosted trees, overcast sky (or blue night with lit neighbour windows)."""
    night = _yard(variant, snow=True)
    rk.snowman('snowman', (0.5, 1.6, 0))
    rk.sled('sled', (1.3, 0.8, 0), -30)
    G.tube(None, [(1.15, 0.3, 0.15), (1.0, -0.2, 0.02), (0.6, -0.5, 0.02)], 0.008, m('#c4322a'), 'sled_rope')
    rk.picnic_table('picnic', (2.2, 2.6, 0), -15)
    G.box(None, 'table_snow', (1.62, 0.75, 0.08), m('#f4f6f8', 0.9), (2.2, 2.6, 0.81), rot=(0, 0, math.radians(-15)), bevel=0.03)
    G.rod(None, (-0.9, 2.8, 0), (-0.9, 2.8, 1.6), 0.025, wood('#6a4024'), 'feeder_pole', seg=8)
    G.box(None, 'feeder', (0.3, 0.3, 0.22), wood('#b98552'), (-0.9, 2.8, 1.7), bevel=0.01)
    G.box(None, 'feeder_roof', (0.42, 0.42, 0.05), m('#f4f6f8', 0.9), (-0.9, 2.8, 1.84), bevel=0.02)
    G.ball(None, 'cardinal', 0.04, m('#c4322a', 0.6), (-0.82, 2.66, 1.62), scale=(1, 1.3, 1), seg=8, rings=6)
    for k in range(9):
        G.ball(None, 'footprint', 0.06, m('#c9d0d8', 0.9), (-0.2 + k * 0.08 * (1 if k % 2 else 0.6), -1.2 + k * 0.33, 0.0), scale=(0.7, 1.2, 0.1), seg=8, rings=4)
    if night:
        for x in (-3.2, 1.6):
            G.point_light(None, 'nb_glow', (x, 9.5, 2.0), 60, (1.0, 0.72, 0.42), 0.5)
    cam = ((2.3, -6.2, 1.75), (-0.2, 3.5, 1.4), 20)
    return dict(L=_Lout(cam[0], c=(0.5, 2.5, 1.0), sun_az=200), cam=cam, focus=(0.6, 1.6, 0.8), fstop=7.0)


# ============================================================ 30. driveway with the family car
def build_driveway(variant='sun'):
    """driveway up to a two-car garage door: family hatchback, basketball hoop over the door, chalk hopscotch, kid's
    scooter, trash bins, side door, lawn + flower beds, mailbox at the curb."""
    found = 0.0
    h = rk.house_front('garage_front', -3.2, 3.2, 5.0, h=3.0, siding_col='#d9bf96', door=2.55, door_col='#7a2e2a', found=0.0,
                       windows=(), boxes=False, view_kind='interior', extra_holes=((-0.4, 2.8, -0.05, 2.2),), eave=False)
    rk.gable_body('garage_front', -3.2, 3.2, 5.0, 3.0, depth=6.0, pitch=28, siding=P2.siding('#d9bf96'), roof_col='#5a3a2a', chimney=False)
    gd = G.root('gdoor_frame', (0, 5.0, 0))
    P2.garage_door2(gd, -0.4, 0.0, w=2.8, h=2.2, colour='#efe6d2', open_frac=0.0)
    # wide shot: the main two-window house beside the garage, a neighbour, sidewalk + street in front
    night = variant == 'outnight'
    rk.house_front('main_house', -9.8, -3.2, 5.6, h=3.6, siding_col='#d9bf96', roof_col='#5a3a2a', door=-1.0, door_col='#2f6b6b', night=night,
                   windows=((-2.3, 2.0, 0.95, 1.15), (1.6, 2.0, 0.95, 1.15)), found=0.45, eave=False)
    rk.gable_body('main_house', -9.8, -3.2, 5.6, 3.6, depth=7.5, pitch=34, siding=P2.siding('#d9bf96'), roof_col='#5a3a2a')
    rk.path_slabs(-7.5, -3.0, 5.4)
    rk.neighbour('nb_r', 7.5, 12.5, 6.0, col='#9fb8c8', roof='#3a3a44', night=night, seed=3)
    P2.curb_sidewalk2(None, -30, 30, -5.6, walk_w=1.6, road_w=8.0)
    rk.ground(rk.lawn(False), 0, 9.4, w=70, d=30)
    G.box(None, 'driveway', (3.4, 8.0, 0.03), P2.concrete('#bfb6a6'), (-0.4, 1.0, 0.005))
    G.box(None, 'driveway_apron', (3.4, 1.3, 0.03), P2.concrete('#bfb6a6'), (-0.4, -3.65, 0.005))
    rk.tree('street_tree', (-5.0, -4.75, 0), 0, None, h=5.4, leaf='#5a8a40')
    for k in range(5):
        G.box(None, 'joint', (3.4, 0.015, 0.004), m('#8a8276'), (-0.4, -2.0 + k * 1.6, 0.022))
    P2.car2('car', (-0.5, 1.6, 0), 90, None, colour='#2f6b9a')
    hp = G.root('hoop', (-0.4, 4.85, 2.9))
    G.box(hp, 'backboard', (1.0, 0.04, 0.65), m('#f2efe8', 0.6), (0, 0, 0.3), bevel=0.01)
    G.box(hp, 'board_square', (0.4, 0.045, 0.3), m('#c4322a', 0.6), (0, 0, 0.22))
    G.torus(hp, 'rim', 0.22, 0.012, m('#e9732a', 0.5), (0, -0.25, 0.05), seg=24, rseg=6)
    for k in range(10):
        a = k * 0.628
        G.rod(hp, (math.cos(a) * 0.22, -0.25 + math.sin(a) * 0.22, 0.05), (math.cos(a) * 0.13, -0.25 + math.sin(a) * 0.13, -0.3), 0.003, m('#f2efe8'), 'net', seg=4)
    for k, (x, y) in enumerate(((0.6, -1.2), (0.6, -1.6), (0.3, -2.0), (0.9, -2.0), (0.6, -2.4))):
        for (dx, dy, L_, W_) in ((0, 0.18, 0.36, 0.02), (0, -0.18, 0.36, 0.02), (0.18, 0, 0.02, 0.36), (-0.18, 0, 0.02, 0.36)):
            G.box(None, 'chalk', (L_, W_, 0.002), m(('#f2b6c4', '#9fd0e8', '#f6e27a')[k % 3], 0.9), (x + dx, y + dy, 0.022))
    G.box(None, 'chalk_sun', (0.01, 0.01, 0.01), m('#000000'), (0, 0, -1))
    sc = G.root('scooter', (1.0, 0.2, 0), 30)
    G.box(sc, 'deck', (0.12, 0.6, 0.03), m('#e9573f'), (0, 0, 0.08)); G.rod(sc, (0, 0.28, 0.08), (0, 0.3, 0.85), 0.015, MT.metal('#b9bcc0'), 'stem', seg=8)
    G.rod(sc, (-0.18, 0.3, 0.85), (0.18, 0.3, 0.85), 0.015, MT.metal('#b9bcc0'), 'bars', seg=8)
    for y in (-0.28, 0.28):
        G.cyl(sc, 'wheel', 0.05, 0.03, m('#2b2522'), (0, y, 0.05), rot=(0, math.radians(90), 0), seg=12)
    for k, c in enumerate(('#3f7a46', '#2f4f6f')):
        G.box(None, 'bin', (0.55, 0.6, 1.0), m(c, 0.6), (-2.6 + k * 0.62, 4.4, 0.5), bevel=0.03)
        G.box(None, 'bin_lid', (0.58, 0.64, 0.05), m(c, 0.6), (-2.6 + k * 0.62, 4.4, 1.02), bevel=0.02)
    for sx in (-1, 1):
        rk.bush('bush%d' % sx, (sx * 2.6, 3.0, 0), r=0.5, flowers=('#f2b6c4', '#fbf8f1'), seed=8 + sx)
    rk.mailbox('mailbox', (2.4, -0.4, 0), 0, col='#c4322a')
    rk.tree('tree', (3.8, 2.0, 0), 0, None, h=5.0)
    P2.porch_light2(h.F['back'], -2.1, 2.3, 0.0, on=variant == 'outnight', power=40)
    rk.backdrop(15.0)
    rk.grass_tufts(1.35, 5.0, -4.3, 3.5, n=7000, seed=9)
    rk.grass_tufts(-5.0, -2.15, -4.3, 3.5, n=4500, seed=10)
    cam = ((3.6, -7.2, 1.85), (-1.5, 3.0, 1.6), 20)
    return dict(L=_Lout(cam[0], c=(0, 2, 1.0), sun_az=240, sun_el=38 if variant == 'sun' else 9), cam=cam, focus=(-0.4, 1.6, 0.9), fstop=7.0)


# ============================================================ 31. sidewalk + street with houses
def build_street(variant='sun'):
    """looking down a quiet street: three different house fronts behind lawns and picket fences, sidewalk slabs,
    curb, road with a centre line, street trees, a streetlight, a parked car, fire hydrant, mailbox."""
    night = variant == 'outnight'
    P2.curb_sidewalk2(None, -40, 24, 0.0, walk_w=1.6, road_w=9.0)
    rk.ground(rk.lawn(False), -8, 10, w=80, d=20)
    houses = (('#e2c896', '#7a3a2a', '#2f6b6b'), ('#9fb8c8', '#3a3a44', '#c4322a'), ('#e8b8a0', '#5a3a2a', '#3f6b45'),
              ('#d9d0b0', '#4a3a3a', '#2f4f6f'), ('#c9a27a', '#6a3a2a', '#7a2e2a'))
    for k, (col, roof, door) in enumerate(houses):
        x = (-6.5, -0.3, 5.9, -12.7, -18.9)[k]
        rk.house_front('house%d' % k, x - 2.4, x + 2.4, 7.0, h=3.4, siding_col=col, roof_col=roof, door=0.0, door_col=door, night=night,
                       windows=((-1.4, 1.9, 0.85, 1.1), (1.4, 1.9, 0.85, 1.1)), found=0.4, eave=False)
        rk.gable_body('house%d' % k, x - 2.4, x + 2.4, 7.0, 3.4, depth=6.5, pitch=32, siding=P2.siding(col), roof_col=roof, chimney=k != 1)
        G.box(None, 'porch_step', (1.4, 0.5, 0.2), P2.concrete('#b9b0a2'), (x, 6.72, 0.1), bevel=0.01)
        G.box(None, 'porch_step', (1.4, 0.3, 0.2), P2.concrete('#b9b0a2'), (x, 6.82, 0.3), bevel=0.01)
        rk.path_slabs(x, 2.5, 6.5)
        P2.fence2('fence%d' % k, (x - 2.4, 2.6, 0), 0, None, L=1.9, h=0.8, colour='#efe4cc')
        P2.fence2('fenceb%d' % k, (x + 0.5, 2.6, 0), 0, None, L=1.9, h=0.8, colour='#efe4cc')
        rk.bush('hb%d' % k, (x - 1.4, 6.45, 0), r=0.5, flowers=('#e9573f', '#f6c453'), seed=k)
        rk.bush('hc%d' % k, (x + 1.5, 6.45, 0), r=0.42, flowers=('#f2b6c4',), seed=k + 5)
    # street trees: one framing the left edge, the rest stand in the front yards between houses (open sky on top)
    rk.tree('street_tree0', (-3.4, 1.2, 0), 0, None, h=5.5, leaf='#5a8a40')
    rk.tree('yard_tree2', (-9.6, 4.6, 0), 0, None, h=5.2, leaf='#4f7a3a')
    rk.tree('yard_tree3', (-15.8, 4.8, 0), 0, None, h=5.6, leaf='#5a8a40', kind='tall')
    rk.tree('yard_tree4', (2.8, 4.9, 0), 0, None, h=5.0, leaf='#6a9a48')
    rk.tree('street_tree5', (-11.0, 1.2, 0), 0, None, h=5.2, leaf='#6a9a48')
    P2.streetlight2('streetlight', (-1.6, 0.45, 0), 180, None, on=night, power=220)
    P2.streetlight2('streetlight2', (-8.0, 0.45, 0), 180, None, on=night, power=220)
    P2.car2('parked_car', (-9.5, -1.2, 0), 0, None, colour='#c4532f')   # parked down the block, out of frame (Dec 9)
    rk.hydrant('hydrant', (2.4, 0.5, 0))
    rk.mailbox('mailbox', (-0.6, 0.5, 0), 0, col='#2f4f6f')
    rk.backdrop(16.0, night=night)
    rk.grass_tufts(-8.0, 5.0, 0.18, 0.84, n=5000, seed=11, z=0.12)
    rk.grass_tufts(-4.0, 5.0, 2.9, 4.5, n=5000, seed=12)
    cam = ((4.6, -3.8, 1.7), (-3.5, 4.5, 1.9), 20)
    return dict(L=_Lout(cam[0], c=(-1, 3, 1.5), size=(14, 10, 5), sun_az=235), cam=cam, focus=(-1.0, 3.0, 1.2), fstop=8.0)


# ============================================================ 32. park with swings and a slide
def build_park(variant='sun'):
    """neighbourhood park: red swing set, blue slide tower, wood-chip play area with a border, benches, curving path,
    lamp post, trash can, big shade trees, picnic table, distant fence and treeline."""
    rk.ground(rk.lawn(False), 0, 4, w=40, d=40)
    G.cyl(None, 'woodchips', 3.2, 0.04, MT.noisy('#a8743f', '#8a5a32', 30.0, 0.95, name='woodchips'), (0.2, 3.0, 0.0), seg=40)
    G.torus(None, 'border', 3.2, 0.08, wood('#7a4a2a', 1), (0.2, 3.0, 0.05), seg=48, rseg=6)
    rk.swing_set('swings', (-0.8, 3.6, 0), 0, col='#c4322a')
    rk.slide('slide', (1.6, 2.6, 0), -110, col='#2f6b9a')
    for k, (x, y, r_) in enumerate(((-1.5, -0.6, 25), (2.6, -0.2, -30))):
        rk.park_bench('bench%d' % k, (x, y, 0), r_)
    for k in range(9):
        a = k * 0.35
        G.box(None, 'path', (1.4, 0.9, 0.03), P2.concrete('#c9bfae'), (-3.6 + math.sin(a) * 1.2 + k * 0.1, -3.0 + k * 1.1, 0.01), rot=(0, 0, a * 0.3))
    P2.streetlight2('lamp_post', (-3.2, 1.0, 0), 0, None, on=variant == 'outnight', power=150)
    G.cyl(None, 'trash_can', 0.25, 0.8, m('#3f6b45', 0.6), (-2.2, 0.2, 0), seg=16)
    for k, (x, y, hh) in enumerate(((-4.2, 5.5, 6.5), (4.5, 6.5, 7.0), (0.5, 9.5, 6.0), (-7.0, 9.0, 5.0), (7.5, 2.0, 5.5))):
        rk.tree('park_tree%d' % k, (x, y, 0), 0, None, h=hh, leaf=('#5a8a40', '#4f7a3a', '#6a9a48')[k % 3])
    rk.picnic_table('picnic', (3.8, 4.0, 0), 25)
    P2.fence2('far_fence', (-10, 12, 0), 0, None, L=20, h=1.0, colour='#efe4cc')
    G.ball(None, 'ball', 0.11, MT.stripes('#e9573f', '#f6e7c8', freq=10.0), (0.6, 1.0, 0.11), seg=14, rings=8)
    rk.bush('bush1', (-2.6, 3.8, 0), r=0.6, flowers=('#f2b6c4',), seed=2)
    rk.backdrop(19.0, night=variant == 'outnight')
    rk.grass_tufts(-1.6, 5.5, -6.0, -0.2, n=11000, seed=13)
    cam = ((2.4, -5.2, 1.7), (-0.2, 3.6, 1.5), 20)
    return dict(L=_Lout(cam[0], c=(0, 3, 1.0), size=(10, 10, 5), sun_az=210, sun_el=45 if variant == 'sun' else 8), cam=cam, focus=(0.0, 2.8, 1.0), fstop=8.0)


# ============================================================ 33. school bus stop
def build_bus_stop(variant='sun'):
    """school bus stop on a quiet street: the yellow bus pulled up at the curb side-on, door folded open next to a
    little wooden shelter with a bench and a forgotten backpack, BUS STOP sign, crosswalk, a row of houses and
    street trees running off into the distance, hazy treeline. Our own layout; reel style + light only."""
    snow = variant == 'snow'
    P2.curb_sidewalk2(None, -32, 14, 0.0, walk_w=2.0, road_w=7.0, snow=snow)
    rk.ground(rk.lawn(snow), -9, 9, w=50, d=14)
    if snow:
        G.box(None, 'walk_snow', (46, 2.0, 0.03), m('#eef0f2', 0.9), (-9, 1.86, 0.135))
        G.box(None, 'curb_snow', (46, 0.5, 0.05), m('#e8ecf0', 0.9), (-9, 0.4, 0.14), bevel=0.02)
    # crosswalk just past the bus nose
    for k in range(7):
        G.box(None, 'crosswalk', (1.6, 0.5, 0.004), m('#ece6d6', 0.85), (5.2, -0.6 - k * 0.95, 0.003))
    rk.school_bus('school_bus', (-1.2, -1.45, 0), 0, snow=snow, door_open=True)
    # shelter beside the open door
    sh = G.root('shelter', (-1.4, 2.35, 0.12))
    wm = wood('#7a4a2a', 3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(sh, 'post', (0.1, 0.1, 2.3), wm, (sx * 1.0, sy * 0.5, 1.15), bevel=0.006)
    G.box(sh, 'back_wall', (2.0, 0.05, 1.6), wood('#9a6a3e', 4), (0, 0.5, 1.0), bevel=0.004)
    for sx in (-1, 1):
        G.box(sh, 'side_wall', (0.04, 0.9, 1.1), wood('#9a6a3e', 5), (sx * 1.0, 0.05, 1.2), bevel=0.004)
    G.box(sh, 'roof', (2.4, 1.4, 0.08), m('#3f6b45', 0.6), (0, 0, 2.35), rot=(math.radians(-6), 0, 0), bevel=0.01)
    G.box(sh, 'roof_trim', (2.42, 0.06, 0.14), m('#efe4cc', 0.6), (0, -0.7, 2.3), bevel=0.01)
    if snow:
        G.box(sh, 'roof_snow', (2.4, 1.4, 0.08), m('#f4f6f8', 0.9), (0, 0, 2.43), rot=(math.radians(-6), 0, 0), bevel=0.03)
    G.box(sh, 'bench', (1.6, 0.38, 0.05), wm, (0, 0.25, 0.45), bevel=0.006)
    for sx in (-0.7, 0.7):
        G.box(sh, 'bench_leg', (0.05, 0.3, 0.42), wm, (sx, 0.25, 0.22))
    G.box(sh, 'poster', (0.6, 0.01, 0.8), m('#efe6d2', 0.7), (0.5, 0.47, 1.3))
    G.plane(sh, 'map', 0.5, 0.65, MT.image_mat('bus_map', rk.poster_image('map', 3), 192, 264, 0.9, alpha=False), (0.5, 0.464, 1.3))
    G.box(sh, 'timetable', (0.4, 0.01, 0.5), m('#f6e7c8', 0.7), (-0.45, 0.47, 1.35))
    for k in range(6):
        G.box(sh, 'tt_line', (0.3, 0.012, 0.02), m('#5a5650', 0.8), (-0.45, 0.462, 1.5 - k * 0.06))
    P3.backpack('left_backpack', (-1.0, 2.55, 0.62), 10, None, col='#c4322a')
    G.box(None, 'lunchbox', (0.26, 0.1, 0.2), m('#2f6b9a', 0.6), (-1.85, 2.5, 0.67), bevel=0.02)
    # BUS STOP sign on the curb near the door
    sg = G.root('bus_sign', (1.9, 1.0, 0.12))
    G.rod(sg, (0, 0, 0), (0, 0, 2.5), 0.03, MT.metal('#9a9ea2', 0.5), 'sign_pole', seg=10)
    G.box(sg, 'sign', (0.03, 0.5, 0.6), m('#e9c46a', 0.6), (0, 0, 2.25), bevel=0.01)
    G.box(sg, 'sign_band', (0.035, 0.5, 0.12), m('#c4322a', 0.6), (0, 0, 2.49), bevel=0.005)
    G.text(sg, 'BUS', 0.15, m('#2b2522', 0.6), (0.02, 0, 2.3), rot=(math.radians(90), 0, math.radians(90)), font='C:/Windows/Fonts/arialbd.ttf')
    G.text(sg, 'STOP', 0.12, m('#2b2522', 0.6), (0.02, 0, 2.12), rot=(math.radians(90), 0, math.radians(90)), font='C:/Windows/Fonts/arialbd.ttf')
    G.cyl(None, 'trash_can', 0.25, 0.8, m('#2f4f6f', 0.6), (0.4, 2.7, 0.12), seg=16)
    G.cyl(None, 'trash_lid', 0.27, 0.05, m('#243c55', 0.6), (0.4, 2.7, 0.92), seg=16)
    G.box(None, 'storm_drain', (0.9, 0.35, 0.01), MT.stripes('#3a3836', '#1c1b1a', freq=30.0, axis='X', name='grate'), (3.6, -0.2, 0.006))
    # houses + street trees running off down the street (-X), lawns, fences
    houses = (('#e2c896', '#7a3a2a', '#2f6b6b'), ('#9fb8c8', '#3a3a44', '#c4322a'), ('#e8b8a0', '#5a3a2a', '#3f6b45'), ('#d9d0b0', '#4a3a3a', '#2f4f6f'))
    for k, (col, roof, door) in enumerate(houses):
        x = 4.0 - k * 6.4
        rk.house_front('house%d' % k, x - 2.5, x + 2.5, 7.5, h=3.4, siding_col=col, roof_col=roof, door=-0.8, door_col=door,
                       windows=((-2.0 + 0.2, 1.9, 0.85, 1.1), (1.3, 1.9, 0.85, 1.1)), found=0.4)
        rk.path_slabs(x - 0.8, 2.9, 7.5)
        P2.fence2('fence%d' % k, (x - 3.1, 3.2, 0), 0, None, L=1.8, h=0.8, colour='#efe4cc')
        P2.fence2('fenceb%d' % k, (x - 0.1, 3.2, 0), 0, None, L=2.6, h=0.8, colour='#efe4cc')
        rk.tree('street_tree%d' % k, (x + 2.9, 4.6, 0), 0, None, h=5.6, leaf=('#6a9a46', '#5f8a44', '#74a24c', '#628f46')[k], snow=snow)
        rk.bush('hb%d' % k, (x + 1.5, 6.9, 0), r=0.5, flowers=('#e9573f', '#f6c453'), seed=k + 4)
    P2.streetlight2('streetlight', (-8.0, 0.45, 0), 180, None, on=False, power=220)
    # sidewalk life: chalk hopscotch, a few fallen leaves, a scooter left by the sign
    for k, (x, y) in enumerate(((4.6, 1.6), (4.6, 2.05), (4.15, 2.5), (5.05, 2.5), (4.6, 2.95))):
        for (dx, dy, L_, W_) in ((0, 0.2, 0.4, 0.02), (0, -0.2, 0.4, 0.02), (0.2, 0, 0.02, 0.4), (-0.2, 0, 0.02, 0.4)):
            if 0.9 < y + dy < 2.85:
                G.box(None, 'chalk', (L_, W_, 0.002), m(('#f2b6c4', '#9fd0e8', '#f6e27a')[k % 3], 0.9), (x + dx, y + dy, 0.122))
    if not snow:
        rl = random.Random(2)
        for k in range(26):
            G.box(None, 'leaf', (0.07, 0.045, 0.004), m(('#c4532f', '#e9a03a', '#b8642a', '#d9b25a')[k % 4], 0.8),
                  (rl.uniform(-2, 7), rl.uniform(0.95, 1.4) if k % 3 else rl.uniform(0.2, 0.8), 0.124), rot=(0, 0, rl.uniform(0, 3.1)))
    sc = G.root('scooter', (2.6, 1.45, 0.12), 70)
    G.box(sc, 'deck', (0.12, 0.6, 0.03), m('#3f9a8a'), (0, 0, 0.08), bevel=0.01); G.rod(sc, (0, 0.28, 0.08), (0, 0.3, 0.85), 0.015, MT.metal('#b9bcc0'), 'stem', seg=8)
    G.rod(sc, (-0.18, 0.3, 0.85), (0.18, 0.3, 0.85), 0.018, m('#2b2522'), 'bars', seg=8)
    for y in (-0.28, 0.28):
        G.cyl(sc, 'wheel', 0.05, 0.03, m('#e9c46a'), (0, y, 0.05), rot=(0, math.radians(90), 0), seg=12)
    # far end of the street: treeline + hill so the road doesn't run into blank sky
    rnd = random.Random(9); lm = rk.leaf_mat('#7f9a78' if not snow else '#cfd8e0', snow, scale=1.6)
    for k in range(14):
        y = -14 + k * 2.4 + rnd.uniform(-0.6, 0.6); s = rnd.uniform(1.8, 3.0)
        rk.clump(None, 'far_tree', s, lm, (-34 + rnd.uniform(-1.5, 1.5), y, s * 0.9), scale=(0.8, 1, 1.15), seed=k + 40, lumpy=0.22, sub=2)
    rk.backdrop(16.0, x0=-30, x1=14, snow=snow)
    if not snow:
        rk.grass_tufts(-3.0, 7.0, 0.18, 0.84, n=4000, seed=3, z=0.12)
        rk.grass_tufts(2.0, 8.0, 2.9, 5.0, n=4000, seed=4)
    cam = ((8.2, 2.0, 1.5), (-2.5, -0.8, 1.75), 20)
    return dict(L=_Lout(cam[0], c=(0, 0.5, 1.2), size=(12, 8, 5), sun_az=150, sun_el=40), cam=cam, focus=(1.2, 0.2, 1.4), fstop=8.0)


# ============================================================ 35. Christmas living room (interior)
def build_christmas_living(variant='night'):
    """cosy Christmas: tree with warm lights + presents, brick fireplace with a fire, stockings and garland on the
    mantel, wreath on the snowy window, armchair with a plaid throw, cocoa + cookies for Santa, paper chains."""
    night = variant == 'night'
    r = rk.Room('xmas', W=4.2, D=4.2, H=2.6, WY=1.4, wall=TX.wallpaper_motif('#a8443a', '#e9c46a', '#e9c46a', size=0.38, kind='star'),
                floor=rk.floor_wood('#9a643a', '#6e4426', board=0.13))
    r.window('right', 0.6, 1.5, w=1.0, h=1.15, view='snow', night=night, curtain='#2f5f3a', curtain_kind='solid', seed=35)
    r.build()
    r.wainscot('#2f4a36', h=0.9, kind='panel', walls=('back', 'left'))
    r.baseboard(); r.crown()
    # fireplace on the back wall
    fp = r.F['back']; brick = TX.tiles_square('#9a4a34', '#d9c4a8', tile=0.12, size=0.6, var=0.12, name='brick')
    G.box(fp, 'chimney', (1.5, 0.35, 1.25), brick, (-0.3, -0.175, 0.625))
    G.box(fp, 'firebox', (0.75, 0.3, 0.65), m('#1c1410', 0.9), (-0.3, -0.21, 0.4))
    G.box(fp, 'hearth', (1.8, 0.5, 0.08), m('#5a4a42', 0.8), (-0.3, -0.42, 0.04), bevel=0.01)
    G.box(fp, 'mantel', (1.8, 0.28, 0.08), wood('#5a361e', 2), (-0.3, -0.24, 1.29), bevel=0.008)
    for k in range(3):
        G.box(fp, 'log', (0.5, 0.1, 0.1), wood('#6a4024', k), (-0.3, -0.25, 0.17 + k * 0.05), rot=(0, 0, 0.3 * (k - 1)), bevel=0.02)
    G.ball(fp, 'fire', 0.18, MT.emission('#ff9a3a', 8.0), (-0.3, -0.26, 0.32), scale=(1.3, 0.5, 0.9), seg=12, rings=8)
    G.point_light(fp, 'fire_light', (-0.3, -0.5, 0.4), 90 if night else 25, (1.0, 0.55, 0.25), 0.15)
    pts = [Vector(p) for p in G.sag(Vector((0, 0, 0)), Vector((1.7, 0, 0)), 9, 0.1)]
    for k, p in enumerate(pts):
        G.ball(fp, 'garland', 0.06, m('#2f5f3a', 0.85), (-1.15 + p.x, -0.38, 1.27 + p.z), seg=10, rings=6)
        if k % 2:
            G.ball(fp, 'garland_bulb', 0.018, MT.emission(('#ffcf6a', '#ff5a4a', '#6ad0ff')[k % 3], 8.0), (-1.15 + p.x, -0.43, 1.25 + p.z), seg=6, rings=4)
    P2.stockings2(fp, -0.95, 1.12, -0.36, n=4)
    rk.candle('mantel_candle', tuple(r.world('back', -0.9, 0.24, 1.33)), lit=True); rk.candle('mantel_candle2', tuple(r.world('back', 0.3, 0.24, 1.33)), lit=True)
    r.frame('back', -0.3, 1.85, w=0.6, h=0.42, picture='landscape', seed=151, moulding='#b08a4a')
    G.torus(r.F['right'], 'wreath', 0.2, 0.06, m('#2f5f3a', 0.85), (0.6, -0.1, 1.55), rot=(math.radians(90), 0, 0), seg=20, rseg=8)
    G.ball(r.F['right'], 'wreath_bow', 0.05, m('#c4322a', 0.6), (0.6, -0.15, 1.38), scale=(1.6, 0.5, 1), seg=8, rings=6)
    P2.xmas_tree2('tree', tuple(r.world('back', 1.35, 0.55, 0)), 0, None, h=2.1, lights_on=True, seed=3)
    G.point_light(None, 'tree_glow', tuple(r.world('back', 1.35, 0.9, 1.1)), 60 if night else 15, (1.0, 0.72, 0.42), 0.4)
    for k, (dx, dy, c, s) in enumerate(((-0.3, 0.9, '#c4322a', (0.3, 0.25, 0.22)), (0.25, 1.0, '#2f6b9a', (0.25, 0.25, 0.3)), (0.0, 1.25, '#e9c46a', (0.35, 0.28, 0.18)), (0.5, 0.75, '#3f7a46', (0.2, 0.2, 0.2)))):
        P3.gift('gift%d' % k, tuple(r.world('back', 1.35 + dx, dy, 0)), 15 * k, None, size=s, col=c, ribbon='#f6e7c8')
    ac = P2.armchair2('armchair', (0, 0, 0), 0, None, colour='#7a2e2a'); r.place('left', ac, 0.4, 0.6, rot=15)
    rk.throw_blanket('plaid', tuple(r.world('left', 0.4, 0.55, 0.75)), rot=105, col='#2f5f3a')
    st = P2.side_table2('side', (0, 0, 0), 0, None, wood='#5a361e'); r.place('left', st, -0.45, 0.35)
    P.mug('cocoa', tuple(r.world('left', -0.4, 0.3, 0.55)), 0, None, col='#c4322a')
    P.plate_food('cookies', tuple(r.world('left', -0.55, 0.4, 0.55)), 0, None, food='pancakes')
    rk.bunting(None, (r.x0 + 0.1, 0.0, 2.45), (r.x1 - 0.1, 0.0, 2.45), n=15, cols=('#c4322a', '#3f7a46', '#e9c46a', '#f6e7c8'), droop=0.2)
    rk.rug('rug', (0.1, -0.4, 0), w=2.0, d=1.4, kind='braided', cols=('#7a2e2a', '#2f5f3a', '#e9c46a', '#efe4cc', '#c4532f'))
    r.switch('left', 1.2, 1.15)
    cam = ((0.5, -2.7, 1.4), (0.1, 0.6, 1.05), 24)
    L = dict(c=(0, r.WY - r.D / 2, 1.2), size=(r.W, r.D, r.H), cam=cam[0], window=r.window_info, lamps=r.lamps, sun_el=20)
    return dict(L=L, cam=cam, focus=(0.2, 0.5, 0.9), fstop=5.0)
