"""HOME, OTHER (17-23): bathroom, laundry, office, attic, basement, garage, empty bedroom. Rooms only."""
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


# ============================================================ 17. bathroom
def build_bathroom(variant='day'):
    """mint square tiles to chair height, butter wallpaper above, clawfoot tub under a frosted window with a striped
    curtain, blue vanity + mirror cabinet, toilet, towel rail, bath mat, duck, plant, shelf of jars."""
    night = variant == 'night'
    r = rk.Room('bath', W=3.0, D=3.6, H=2.5, WY=1.2, wall=TX.wallpaper_motif('#e8cf8e', '#f6ead0', '#c98a52', size=0.28, kind='stripe'),
                floor=rk.checker('#2f4f55', '#efe6d4', 0.15))
    r.window('back', -0.55, 1.65, w=0.7, h=0.75, view='garden', night=night, panes=(2, 2), seed=24)
    r.build()
    for w_ in ('back', 'left', 'right'):
        a, b = r.span(w_)
        G.box(r.F[w_], 'tiles', (b - a, 0.012, 1.15), TX.tiles_square('#8cc2b0', '#eef2e6', tile=0.1, size=0.6), ((a + b) / 2, -0.006, 0.575))
        G.box(r.F[w_], 'tile_cap', (b - a, 0.035, 0.04), m('#efe6d4', 0.5), ((a + b) / 2, -0.017, 1.17), bevel=0.005)
    r.crown()
    tub = P2.tub2('tub', (0, 0, 0), 0, None, colour='#f4efe4', L=1.55, feet=True, water=False); r.place('back', tub, -0.55, 0.42)
    G.rod(r.F['back'], (-1.4, -0.75, 2.1), (0.3, -0.75, 2.1), 0.012, MT.metal('#c9a45a', 0.35), 'shower_rod', seg=8)
    for k in range(6):
        G.box(r.F['back'], 'shower_curtain', (0.09, 0.03 if k % 2 else 0.015, 1.25), MT.stripes('#fbf8f1', '#c4532f', freq=18.0, axis='X', name='shower_stripes'),
              (0.2 - k * 0.075, -0.75 + (0.012 if k % 2 else 0), 1.45), bevel=0.005)
    G.ball(None, 'duck', 0.045, m('#f2c94c', 0.6), tuple(r.world('back', -1.05, 0.25, 0.63)), seg=10, rings=6)
    G.ball(None, 'duck_head', 0.03, m('#f2c94c', 0.6), tuple(r.world('back', -1.05, 0.22, 0.69)), seg=10, rings=6)
    van = P2.vanity2('vanity', (0, 0, 0), 0, None, w=0.8, colour='#2f6b9a'); r.place('right', van, 0.3, 0.5)
    r.mirror('right', 0.3, 1.55, w=0.6, h=0.7, frame='#e9c46a')
    r.sconce('right', -0.2, 1.7, on=True, power=14 if night else 6, shade='#f6e7c8'); r.sconce('right', 0.8, 1.7, on=True, power=14 if night else 6, shade='#f6e7c8')
    to = P2.toilet2('toilet', (0, 0, 0), 0, None); r.place('right', to, -0.75, 0.68)
    P2.towel_rail2(r.F['left'], 0.1, 1.0, 0.0, w=0.55, towels=('#c4532f', '#e9c46a'))
    sh = G.root('bath_shelf'); r.place('left', sh, -0.6, 0.0, z=1.45)
    G.box(sh, 'board', (0.6, 0.16, 0.025), wood('#8a5530'), (0, -0.08, 0))
    for k, (c, lid) in enumerate((('#f2b6c4', '#efe6d4'), ('#9fc4e0', '#2f6b9a'), ('#efe6d4', '#c4532f'))):
        rk.jar('bjar%d' % k, (-0.2 + k * 0.2, -0.08, 0.012), col=c, lid=lid, h=0.1 + 0.02 * k, r=0.04).parent = sh
    rk.plant('plant', tuple(r.world('back', -0.15, 0.08, 1.27)), size=0.35, pot='#c4532f', seed=6)
    G.box(None, 'bath_mat', (0.7, 0.45, 0.012), MT.weave('#e9c46a', 90.0, bump=0.5), (-0.5, r.WY - 1.0, 0.006))
    r.switch('left', 1.0, 1.35); r.clock('left', -0.6, 2.05, r=0.1, rim='#2f6b9a', hour=7, minute=15)
    cam = ((0.65, -2.2, 1.45), (-0.25, 0.5, 1.0), 24)
    return dict(L=_L(r, cam[0], sun_el=30), cam=cam, focus=(-0.3, 0.3, 0.9), fstop=5.0)


# ============================================================ 18. laundry room
def build_laundry(variant='day'):
    """sunny utility room: washer + dryer under a wood counter, upper cabinets, deep sink, folded towels, basket,
    ironing board, drying rack with clothes, pegs, checker linoleum, window over the sink."""
    night = variant == 'night'
    r = rk.Room('laundry', W=3.2, D=3.6, H=2.5, WY=1.2, wall=TX.plaster('#9fc0b0', amount=0.1),
                floor=rk.checker('#c98a52', '#efe4cc', 0.22))
    r.window('back', 0.85, 1.6, w=0.8, h=0.8, view='garden', night=night, curtain='#e9c46a', curtain_kind='gingham', seed=25)
    r.build()
    r.baseboard(); r.crown()
    for k, (u, dry) in enumerate(((-1.1, False), (-0.45, True))):
        wsh = rk.washer('washer%d' % k, dryer=dry); r.place('back', wsh, u, 0.62)
    G.box(r.F['back'], 'counter', (1.5, 0.66, 0.04), wood('#b98552', 4), (-0.78, -0.33, 0.9), bevel=0.004)
    sink = P2.counter2('sink', (0, 0, 0), 0, None, w=0.8, colour='#efe4cc', top='#e6dcc8', sink=True); r.place('back', sink, 0.85, 0.31)
    up = P2.upper_cab2('upper', (0, 0, 0), 0, None, w=1.4, colour='#efe4cc'); r.place('back', up, -0.78, 0.0, z=1.55)
    for k, c in enumerate(('#f2ead8', '#2f6b9a', '#c4532f')):
        G.box(None, 'towel', (0.32, 0.24, 0.06), MT.weave(c, 180.0), tuple(r.world('back', -1.2, 0.3, 0.95 + k * 0.06)), bevel=0.02)
    rk.jar('detergent', tuple(r.world('back', -0.65, 0.2, 0.92)), col='#2f6b9a', lid='#f2ead8', h=0.22, r=0.06)
    rk.jar('softener', tuple(r.world('back', -0.48, 0.25, 0.92)), col='#f2b6c4', lid='#efe4cc', h=0.18, r=0.05)
    rk.plant('sill_plant', tuple(r.world('back', 0.65, 0.06, 1.17)), size=0.35, pot='#c4532f', seed=7)
    rk.laundry_basket('basket', (0.2, r.WY - 0.75, 0), 15)
    rk.ironing_board('iron_board', (-0.75, r.WY - 1.7, 0), 8)
    rk.drying_rack('rack', tuple(r.world('right', -0.2, 0.45, 0)), rot=-90)
    cr = rk.coat_rack('pegs', w=0.9, coats=(('#3f7a46', 'hood'),), bag=True); r.place('right', cr, 0.7, 0.0, z=1.65)
    r.calendar('left', 0.4, 1.5); r.switch('left', -0.3, 1.15); r.outlet('back', 0.3, 1.1)
    r.clock('back', 0.0, 2.1, r=0.11, rim='#c4532f', hour=10, minute=25)
    P2.pendant2('pendant', (0, 0.0, r.H), 0, None, shade='#efe4cc', drop=0.35, power=40 if night else 10, on=True)
    cam = ((0.5, -2.3, 1.45), (-0.25, 0.5, 1.0), 24)
    return dict(L=_L(r, cam[0], sun_el=32), cam=cam, focus=(-0.2, 0.3, 0.9), fstop=5.0)


# ============================================================ 19. home office / desk corner
def build_office(variant='day'):
    """mustard + walnut office corner: big desk under a window with a monitor + papers, cork board, filing cabinet,
    bookcase wall, swivel chair, plant, desk lamp, framed diplomas."""
    night = variant == 'night'
    r = rk.Room('office', W=3.4, D=3.8, H=2.6, WY=1.3, wall=TX.plaster('#c9a05a', amount=0.12),
                floor=rk.floor_wood('#8a5530', '#5e3a20', board=0.12))
    r.window('back', 0.45, 1.6, w=1.0, h=1.0, view='street', night=night, blinds=True, seed=26)
    r.build()
    r.wainscot('#4a2e1e', h=0.9, kind='panel', walls=('back', 'right'))
    r.baseboard(); r.crown()
    G.box(r.F['back'], 'desk_top', (1.7, 0.7, 0.04), wood('#6a4024', 5), (0.45, -0.35, 0.75), bevel=0.005)
    for sx in (-1, 1):
        G.box(r.F['back'], 'desk_side', (0.04, 0.66, 0.73), wood('#5a361e', 5), (0.45 + sx * 0.83, -0.35, 0.365))
    fc = rk.filing_cabinet('files', col='#7a8a6a', n=2); r.place('back', fc, 0.95, 0.62)
    mon = rk.monitor('monitor', tuple(r.world('back', 0.3, 0.3, 0.77)), on=True, img_kind='landscape')
    rk.table_lamp('desk_lamp', tuple(r.world('back', 1.1, 0.25, 0.77)), body='#2f5f62', on=night, power=16, lamps=r.lamps)
    P.mug('desk_mug', r.world('back', -0.2, 0.3, 0.77), 0, None, col='#c4532f')
    for k in range(3):
        P2.paper2(None, *r.world('back', -0.1 + k * 0.04, 0.45, 0.772 + k * 0.001), rot=0.1 * k)
    rk.stack_books('desk_books', tuple(r.world('back', -0.25, 0.15, 0.77)), n=3, seed=9)
    rk.office_chair('chair', tuple(r.world('back', 0.35, 1.05, 0)), rot=10)
    r.board('back', -0.85, 1.6, w=0.7, h=0.6, kind='cork', notes=9, seed=5)
    r.frame('back', 1.35, 1.95, w=0.3, h=0.24, picture='landscape', seed=101, moulding='#2b2522')
    bc = rk.bookcase('bookcase', w=0.9, h=2.1, seed=15, wood_='#5a361e'); r.place('left', bc, 0.55, 0.17)
    bc2 = rk.bookcase('bookcase2', w=0.9, h=2.1, seed=16, wood_='#5a361e'); r.place('left', bc2, -0.4, 0.17)
    r.frame('right', 0.4, 1.6, w=0.36, h=0.28, picture='sunset', seed=102); r.frame('right', -0.1, 1.6, w=0.36, h=0.28, picture='family', seed=103)
    rk.plant('plant', tuple(r.world('right', 0.95, 0.35, 0)), size=1.4, pot='#2f5f62', seed=8)
    r.switch('right', -0.8, 1.15); r.clock('right', 0.15, 2.1, r=0.12, hour=2, minute=50)
    rk.rug('rug', (0.2, -0.5, 0), w=1.6, d=1.2, kind='diamond', cols=('#5a3a2a', '#c9a05a', '#2f5f62', '#3a2418'))
    rk.basket('bin', tuple(r.world('back', -0.15, 0.4, 0)), col='#b98a4a', w=0.25, d=0.25, h=0.28)
    cam = ((0.7, -2.35, 1.45), (-0.1, 0.6, 1.05), 24)
    return dict(L=_L(r, cam[0], sun_el=28), cam=cam, focus=(0.2, 0.5, 0.9), fstop=5.0)


# ============================================================ 20. attic (packing up the childhood home)
def build_attic(variant='day'):
    """pitched-roof attic: rafters + plank roof, gable window, taped moving boxes with labels, old trunk, rocking
    horse, lamp without a shade, rolled rug, bare bulb, dust-moted sun."""
    golden = variant == 'golden'
    W, WY, D = 4.6, 1.6, 5.0
    r = rk.Room('attic', W=W, D=D, H=3.0, WY=WY, wall=MT.stripes('#a8743f', '#9a6a38', freq=1 / 0.18, axis='X', name='attic_planks'),
                floor=rk.floor_wood('#9a6a38', '#6e4426', board=0.18), walls=('back',), ceiling_on=False)
    r.window('back', 0.0, 2.0, w=0.65, h=0.65, view='golden' if golden else 'garden', panes=(2, 2), seed=27)
    r.build()
    G.torus(r.F['back'], 'round_trim', 0.46, 0.03, m('#efe4cc', 0.6), (0.0, -0.04, 2.0), rot=(math.radians(90), 0, 0), seg=32, rseg=6)
    # roof: two sloped plank planes + rafters (eave z 0.7 at x=+-2.3, ridge z 3.0)
    roof = MT.stripes('#b98a52', '#a8743f', freq=1 / 0.16, axis='Y', name='roof_planks')
    ang = math.atan2(3.0 - 0.7, W / 2)
    L = math.hypot(W / 2, 3.0 - 0.7)
    for s in (-1, 1):
        G.box(None, 'roof', (L + 0.2, D + 1.0, 0.04), roof, (s * W / 4, WY - D / 2, (3.0 + 0.7) / 2 + 0.03), rot=(0, s * ang, 0))
        for k in range(9):
            y = WY - 0.25 - k * 0.6
            G.box(None, 'rafter', (L + 0.1, 0.08, 0.16), wood('#7a4a2a', k), (s * W / 4 - s * 0.06 * math.sin(ang), y, (3.0 + 0.7) / 2 - 0.1), rot=(0, s * ang, 0))
        G.box(None, 'knee_wall', (0.05, D + 1.0, 0.7), MT.stripes('#a8743f', '#9a6a38', freq=1 / 0.18, axis='Y', name='attic_planks_y'), (s * (W / 2 - 0.3), WY - D / 2, 0.35))
    G.box(None, 'ridge', (0.12, D + 1.0, 0.18), wood('#6a4024'), (0, WY - D / 2, 2.98))
    G.box(None, 'collar', (1.4, 0.08, 0.12), wood('#6a4024'), (0, WY - 1.2, 2.35))
    # bare bulb on a cord
    G.rod(None, (0, WY - 2.0, 2.95), (0, WY - 2.0, 2.2), 0.004, m('#1f1c1a'), 'cord', seg=6)
    G.ball(None, 'bulb', 0.04, MT.emission('#ffe2b0', 10.0), (0, WY - 2.0, 2.16), seg=12, rings=8)
    G.point_light(None, 'bulb_light', (0, WY - 2.0, 2.1), 30 if not golden else 15, (1.0, 0.72, 0.45), 0.05)
    # stuff
    rnd = random.Random(4)
    labels = ('BOOKS', 'KIDS', 'XMAS', 'MOM', 'TOYS', 'PHOTOS', 'KITCHEN')
    spots = [(-1.3, WY - 0.6, 0), (-1.3, WY - 0.6, 0.38), (-0.8, WY - 0.5, 0), (1.25, WY - 0.7, 0), (1.25, WY - 0.7, 0.4), (0.9, WY - 1.5, 0), (-1.5, WY - 1.7, 0)]
    for i, (x, y, z) in enumerate(spots):
        rk.cardboard_box('box%d' % i, (x, y, z), rnd.uniform(-12, 12), size=(0.5, 0.4, 0.38), label=labels[i % len(labels)], open_=(i == 5))
    rk.trunk('trunk', (-0.2, WY - 0.55, 0), 4)
    rk.standing_frame('trunk_photo', (-0.3, WY - 0.55, 0.48), picture='family', seed=111)
    rk.stack_books('trunk_books', (0.0, WY - 0.55, 0.48), n=3, seed=10)
    hr = G.root('rocking_horse', (0.55, WY - 2.0, 0), 35)
    G.tube(hr, [(-0.35, -0.12, 0.04), (0, -0.12, 0.0), (0.35, -0.12, 0.04)], 0.02, wood('#8a5530'), 'rocker'); G.tube(hr, [(-0.35, 0.12, 0.04), (0, 0.12, 0.0), (0.35, 0.12, 0.04)], 0.02, wood('#8a5530'), 'rocker')
    G.box(hr, 'horse_body', (0.5, 0.18, 0.2), m('#efe4cc', 0.7), (0, 0, 0.42), bevel=0.06, seg=2)
    G.box(hr, 'horse_neck', (0.12, 0.12, 0.3), m('#efe4cc', 0.7), (0.24, 0, 0.6), rot=(0, math.radians(-25), 0), bevel=0.04)
    G.box(hr, 'horse_head', (0.22, 0.12, 0.12), m('#efe4cc', 0.7), (0.32, 0, 0.75), bevel=0.04)
    G.box(hr, 'saddle', (0.2, 0.2, 0.03), m('#c4322a', 0.7), (-0.02, 0, 0.53), bevel=0.01)
    for sx in (-0.18, 0.18):
        for sy in (-0.07, 0.07):
            G.rod(hr, (sx, sy, 0.04), (sx * 0.8, sy, 0.36), 0.018, wood('#8a5530'), 'horse_leg', seg=8)
    G.rod(None, (-1.65, WY - 1.0, 0.12), (-1.65, WY - 2.2, 0.12), 0.12, MT.weave('#7a3a2a', 120.0), 'rolled_rug', seg=14)
    lp = G.root('old_lamp', (1.55, WY - 1.7, 0)); G.cyl(lp, 'lamp_base', 0.12, 0.03, MT.metal('#8a6a3a'), (0, 0, 0), seg=14)
    G.rod(lp, (0, 0, 0.03), (0, 0, 1.3), 0.012, MT.metal('#8a6a3a'), 'lamp_pole', seg=8)
    G.cyl(None, 'shade_on_floor', 0.2, 0.25, m('#efe2c4', 0.8), (1.3, WY - 2.2, 0), r2=0.13, seg=20, cap=False)
    G.box(None, 'dust_sheet', (0.9, 0.6, 0.65), MT.weave('#e9dcc0', 120.0), (-0.95, WY - 2.4, 0.33), bevel=0.12, seg=3)
    cam = ((0.35, -2.35, 1.3), (-0.05, 0.9, 1.25), 24)
    L = _L(r, cam[0], sun_el=20 if not golden else 9, sun_k=4.0)
    L['c'] = (0, WY - 1.5, 1.0)
    return dict(L=L, cam=cam, focus=(0.0, 0.3, 0.8), fstop=5.0, preset=None)


# ============================================================ 21. basement playroom
def build_basement(variant='day'):
    """low-ceiling basement turned playroom: knotty pine panelling, high hopper windows, plaid sofa, low craft table
    with crayons and paper, toy shelves with bins, chalkboard wall, ceiling tiles, play tent."""
    night = variant == 'night'
    r = rk.Room('basement', W=4.2, D=4.4, H=2.3, WY=1.4, wall=MT.stripes('#b98a52', '#a8743f', freq=1 / 0.2, axis='X', name='pine_panel'),
                floor=MT.weave('#7a5a42', 160.0, bump=0.2), ceiling='#c2b294')
    for u in (-1.0, 0.7):
        r.window('back', u, 1.98, w=0.7, h=0.32, view='garden', night=night, panes=(2, 1), seed=28, depth=0.3)
    r.build()
    r.baseboard(colour='#6a4024')
    for k in range(-2, 3):
        G.box(None, 'ceiling_grid', (r.W, 0.025, 0.02), m('#968670'), (0, k * 0.6 - 0.3, r.H - 0.01))
    for k in range(-3, 4):
        G.box(None, 'ceiling_grid', (0.025, r.D + 2, 0.02), m('#968670'), (k * 0.6, r.WY - r.D / 2, r.H - 0.01))
    sofa = P2.couch2('sofa', (0, 0, 0), 0, None, colour='#7a3a2a', width=1.9, seats=2, pillows=('#e9c46a', '#3f6b45'), ribs=False)
    r.place('back', sofa, -0.25, 0.5)
    rk.throw_blanket('throw', (-1.0, r.WY - 0.5, 0.72), col='#3f6b45')
    r.board('left', 0.4, 1.35, w=1.4, h=0.8, kind='chalk', seed=7)
    tbl = G.root('craft_table', (0.35, -0.45, 0))
    G.box(tbl, 'top', (0.9, 0.6, 0.03), m('#e9c46a', 0.7), (0, 0, 0.5), bevel=0.005)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(tbl, 'leg', (0.04, 0.04, 0.49), m('#c4532f', 0.7), (sx * 0.4, sy * 0.25, 0.245))
    P2.crayon_box2(None, 0.2, -0.4, 0.515); P2.paper2(None, 0.45, -0.5, 0.515, rot=0.3); P2.paper2(None, 0.6, -0.35, 0.516, rot=-0.2)
    for k, (x, y, c) in enumerate(((0.35, 0.0, '#2f6b9a'), (-0.2, -0.45, '#3f7a46'))):
        st = G.root('kid_stool', (x, y, 0)); G.cyl(st, 'stool', 0.15, 0.3, m(c, 0.7), (0, 0, 0), seg=16)
    bc = rk.bookcase('toy_shelf', w=1.1, h=1.2, shelves=3, seed=21, wood_='#efe4cc', extras=False); r.place('right', bc, 0.3, 0.17)
    for k, c in enumerate(('#c4322a', '#2f6b9a', '#e9c46a')):
        rk.basket('bin%d' % k, tuple(r.world('right', -0.05 + k * 0.35, 0.18, 0.43)), col=c, w=0.3, d=0.25, h=0.2)
    tent = G.root('tent', (1.35, -1.25, 0), -30)
    for s in (-1, 1):
        G.box(tent, 'tent_side', (0.9, 0.02, 1.0), MT.stripes('#efe4cc', '#c4532f', freq=10.0, axis='X', name='tent_stripes'), (0, s * 0.28, 0.45), rot=(math.radians(s * 28), 0, 0))
    rk.toys('toys', (-0.6, -0.95, 0), 20, which=('truck', 'ball', 'blocks', 'duck'))
    rk.rug('rug', (0.2, -0.5, 0), w=2.0, d=1.5, kind='stripes', cols=('#3f6b45', '#e9c46a', '#c4532f', '#2f6b9a'))
    r.poster('right', -1.0, 1.5, w=0.42, h=0.56, kind='alphabet', seed=12)
    r.switch('right', 1.4, 1.1); r.outlet('left', -0.8, 0.3)
    for k, x in enumerate((-0.8, 0.8)):
        G.cyl(None, 'ceiling_light', 0.22, 0.05, MT.emission('#ffe9c8', 2.2 if night else 0.45), (x, -0.2, r.H - 0.05), seg=20)
        G.point_light(None, 'ceiling_light_l', (x, -0.2, r.H - 0.55), 34 if night else 10, (1.0, 0.82, 0.62), 0.2)
    cam = ((0.6, -2.55, 1.35), (-0.15, 0.6, 1.0), 24)
    return dict(L=_L(r, cam[0], sun_el=35, sun_k=2.5), cam=cam, focus=(0.0, -0.2, 0.7), fstop=5.0)


# ============================================================ 22. garage with workbench + pegboard
def _tool_chest(name, loc, rot=0, col='#c4322a'):
    """red rolling tool chest: 5-drawer cabinet on casters + lidded top box, chrome pulls"""
    R = G.root(name, loc, rot); rm = MT.matte(col, 0.5, 0.03); ch = MT.metal('#c7cacd', 0.3); dk = m('#2b2522', 0.7)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.cyl(R, 'caster', 0.04, 0.03, dk, (sx * 0.25, sy * 0.17, 0.04), rot=(0, math.radians(90), 0), seg=12)
    G.box(R, 'cabinet', (0.62, 0.46, 0.86), rm, (0, 0, 0.51), bevel=0.012)
    for k, hgt in enumerate((0.1, 0.13, 0.16, 0.2, 0.2)):
        z = 0.12 + sum((0.1, 0.13, 0.16, 0.2, 0.2)[:k]) + hgt / 2
        G.box(R, 'drawer', (0.56, 0.01, hgt - 0.018), MT.matte(TX._darker(col, 0.9), 0.5), (0, -0.232, 0.12 + 0.82 - (z - 0.12)), bevel=0.003)
        G.box(R, 'pull', (0.4, 0.02, 0.012), ch, (0, -0.245, 0.12 + 0.82 - (z - 0.12) + hgt / 2 - 0.03), bevel=0.004)
    G.box(R, 'top_box', (0.6, 0.42, 0.34), rm, (0, 0.01, 1.12), bevel=0.012)
    G.box(R, 'top_lid', (0.62, 0.44, 0.06), MT.matte(TX._darker(col, 0.85), 0.5), (0, 0.01, 1.31), bevel=0.012)
    for k in range(3):
        G.box(R, 'top_drawer', (0.54, 0.01, 0.07), MT.matte(TX._darker(col, 0.9), 0.5), (0, -0.2, 1.0 + k * 0.09), bevel=0.003)
        G.box(R, 'pull', (0.3, 0.02, 0.01), ch, (0, -0.212, 1.02 + k * 0.09), bevel=0.003)
    G.text(R, 'PRO', 0.05, ch, (-0.06, -0.236, 0.9), extrude=0.003)
    return R


def _garden_tool(name, base, top, kind, wd):
    """long-handled tool leaning on a wall: handle from base (head end) to top"""
    base, top = Vector(base), Vector(top)
    G.rod(None, tuple(base), tuple(top), 0.014, wd, name + '_handle', seg=8)
    d = (top - base).normalized()
    if kind == 'rake':
        G.box(None, name + '_head', (0.42, 0.03, 0.03), MT.metal('#3f6b45', 0.4), tuple(base), rot=(0, 0, math.atan2(d.y, d.x) + math.pi / 2), bevel=0.004)
        for k in range(11):
            off = (k - 5) * 0.038
            G.rod(None, tuple(base + Vector((-d.y, d.x, 0)).normalized() * off), tuple(base + Vector((-d.y, d.x, 0)).normalized() * off + Vector((0, 0, -0.07))), 0.004,
                  MT.metal('#3f6b45', 0.4), name + '_tine', seg=4)
    elif kind == 'shovel':
        G.box(None, name + '_blade', (0.24, 0.02, 0.3), MT.metal('#8a8f96', 0.4), tuple(base + Vector((0, 0, -0.12))), rot=(0, 0, math.atan2(d.y, d.x) + math.pi / 2), bevel=0.02)
        G.box(None, name + '_grip', (0.14, 0.03, 0.03), m('#2b2522'), tuple(top), rot=(0, 0, math.atan2(d.y, d.x) + math.pi / 2), bevel=0.008)
    else:   # push broom
        G.box(None, name + '_head', (0.5, 0.07, 0.06), wd, tuple(base), rot=(0, 0, math.atan2(d.y, d.x) + math.pi / 2), bevel=0.006)
        G.box(None, name + '_bristles', (0.48, 0.06, 0.06), m('#2b2522', 0.9), tuple(base + Vector((0, 0, -0.05))), rot=(0, 0, math.atan2(d.y, d.x) + math.pi / 2), bevel=0.01)


def _birdhouse(name, loc, rot=0):
    """half-built birdhouse on the bench: box, hole, perch, one roof panel on, the other lying beside it"""
    R = G.root(name, loc, rot); pw = wood('#d9b07a', 4); rf = MT.matte('#3f7a46', 0.7)
    G.box(R, 'bh_box', (0.16, 0.16, 0.2), pw, (0, 0, 0.1), bevel=0.003)
    rk.prism(R, 'bh_gable', [(-0.08, 0.2), (0.08, 0.2), (0.0, 0.29)], 0.16, pw, rot=(0, 0, math.radians(90)), bevel=0.002)
    G.box(R, 'bh_roof', (0.2, 0.012, 0.13), rf, (0, -0.045, 0.255), rot=(math.radians(-48), 0, 0), bevel=0.002)
    G.box(R, 'bh_roof_loose', (0.2, 0.13, 0.012), rf, (0.2, 0.06, 0.006), rot=(0, 0, math.radians(20)), bevel=0.002)
    G.cyl(R, 'bh_hole', 0.03, 0.004, m('#2b2522', 0.9), (0, -0.081, 0.13), rot=(math.radians(90), 0, 0), seg=16)
    G.rod(R, (0, -0.08, 0.085), (0, -0.13, 0.085), 0.005, pw, 'bh_perch', seg=6)
    return R


def build_garage(variant='garage'):
    """a dad's working garage, our own layout: camera looks into the back-right corner. Workbench under a full pegboard
    with a half-built birdhouse, red rolling tool chest, metal shelving with labelled bins, overhead storage rack with
    totes, opener rail + door tracks, sectional door rolled up with sun pouring in across the concrete, bike + helmet,
    recycling bins, garden tools leaning in the corner, licence plates on the wall, step ladder, shop vac."""
    night = variant == 'night'
    r = rk.Room('garage', W=4.6, D=5.0, H=2.7, WY=1.6, wall=TX.plaster('#c49a68', amount=0.1), floor=P2.concrete('#857c6e'), ceiling='#e2d6c0')
    r.holes['right'].append((0.0, 2.5, -0.05, 2.25))
    r.window('back', -1.55, 1.85, w=0.6, h=0.5, view='garden', night=night, panes=(2, 1), seed=29)
    r.build()
    open_frac = 0.0 if night else 0.62
    P2.garage_door2(r.F['right'], 0.0, 0.0, w=2.5, h=2.25, colour='#efe6d2', open_frac=open_frac, outside='night' if night else 'day')
    if not night:   # driveway + lawn through the gap under the door
        G.plane(r.F['right'], 'door_view', 2.5, 1.5, rk.view_mat('garden', False, 3, strength=1.3), (0.0, 0.5, 0.75))
    # control joints in the slab + oil stain + floor drain
    for x in (-1.15, 1.15):
        G.box(None, 'joint', (0.012, 5.0, 0.002), m('#6f685e', 0.9), (x, -0.9, 0.001))
    G.box(None, 'joint', (4.6, 0.012, 0.002), m('#6f685e', 0.9), (0, -0.9, 0.001))
    G.cyl(None, 'drain', 0.08, 0.004, MT.metal('#6a6e72', 0.5), (0.4, -0.5, 0.002), seg=16)
    # --- back wall: shelving | bench + pegboard | tool chest | corner tools
    ms = P2.metal_shelf2('shelf', (0, 0, 0), 0, None, w=0.9, h=1.8, boxes=True); r.place('back', ms, -1.75, 0.22)
    for k, lab in enumerate(('XMAS', 'CAMPING', 'TOYS')):
        rk.cardboard_box('lbl_box%d' % k, tuple(r.world('back', -2.0 + k * 0.28, 0.22, 1.47)), 0, size=(0.24, 0.3, 0.2), label=lab)
    wb = P2.workbench2('bench', (0, 0, 0), 0, None, w=1.9, wood='#a8723f'); r.place('back', wb, 0.2, 0.66)
    P2.pegboard2(r.F['back'], 0.2, 1.5, 0.0, w=1.9, h=0.95)
    F = r.F['back']; st = MT.metal('#9ea3a8', 0.35); y = -0.03
    for k in range(6):   # wrench set, small to large
        L_ = 0.12 + k * 0.025
        G.box(F, 'wrench_set', (0.018 + k * 0.002, 0.008, L_), st, (0.72 + k * 0.045, y, 1.62 - L_ / 2), bevel=0.003)
        G.torus(F, 'wrench_eye', 0.014 + k * 0.002, 0.005, st, (0.72 + k * 0.045, y, 1.62), rot=(math.radians(90), 0, 0), seg=12, rseg=4)
    for k, c in enumerate(('#c4322a', '#2f6b9a')):   # pliers
        for s in (-1, 1):
            G.box(F, 'plier_arm', (0.014, 0.008, 0.16), m(c, 0.6), (-0.35 + k * 0.1 + s * 0.012, y, 1.2), rot=(0, math.radians(s * 7), 0), bevel=0.003)
        G.box(F, 'plier_jaw', (0.03, 0.01, 0.06), st, (-0.35 + k * 0.1, y, 1.31), bevel=0.003)
    G.box(F, 'level', (0.6, 0.02, 0.05), m('#e9c46a', 0.5), (0.25, y, 1.9), bevel=0.004)
    G.box(F, 'level_bubble', (0.06, 0.022, 0.02), MT.emission('#b8e07a', 0.6), (0.25, y - 0.002, 1.9))
    G.cyl(F, 'tape_measure', 0.045, 0.035, m('#f2c94c', 0.5), (0.05, y, 1.25), rot=(math.radians(90), 0, 0), seg=16)
    G.box(F, 'goggles', (0.16, 0.02, 0.05), MT.matte('#9fc4d8', 0.3), (-0.62, y, 1.86), bevel=0.02)
    G.torus(F, 'ext_cord', 0.13, 0.016, m('#e9732f', 0.6), (1.42, -0.04, 1.55), rot=(math.radians(90), 0, 0), seg=24, rseg=6)
    G.torus(F, 'ext_cord', 0.11, 0.016, m('#e9732f', 0.6), (1.42, -0.07, 1.53), rot=(math.radians(90), 0, 0), seg=24, rseg=6)
    G.box(F, 'shelf_above', (1.9, 0.28, 0.03), wood('#a8723f', 2), (0.2, -0.14, 2.15))
    for k, c in enumerate(('#2f6b9a', '#c4322a', '#e9c46a', '#3f7a46', '#efe4cc')):
        rk.paint_can('can%d' % k, tuple(r.world('back', -0.55 + k * 0.22, 0.14, 2.165)), col=c)
    for k in range(4):
        G.cyl(F, 'screw_jar', 0.045, 0.11, m('#d9d0b8', 0.35), (0.6 + k * 0.12, -0.14, 2.165), seg=12)
        G.cyl(F, 'screw_lid', 0.047, 0.02, m(('#c4322a', '#3f6b9a', '#e9c46a', '#3f7a46')[k], 0.6), (0.6 + k * 0.12, -0.14, 2.275), seg=12)
    G.box(F, 'tube_housing', (1.3, 0.14, 0.06), m('#efe9de', 0.5), (0.2, -0.6, r.H - 0.04))
    G.box(F, 'tube', (1.2, 0.05, 0.035), MT.emission('#f3f6ff', 8.0 if not night else 3.0), (0.2, -0.6, r.H - 0.08))
    # bench dressing
    _birdhouse('birdhouse', tuple(r.world('back', 0.05, 0.45, 0.93)), rot=-15)
    G.box(None, 'plank', (0.6, 0.1, 0.02), wood('#d9b07a', 6), tuple(r.world('back', 0.55, 0.42, 0.94)), rot=(0, 0, math.radians(8)), bevel=0.002)
    G.box(None, 'pencil', (0.12, 0.008, 0.008), m('#f2c94c', 0.6), tuple(r.world('back', 0.45, 0.25, 0.938)), rot=(0, 0, math.radians(-25)))
    rk.mug('dad_mug', tuple(r.world('back', -0.15, 0.58, 0.93)), col='#2f6b9a')
    rk.radio('bench_radio', tuple(r.world('back', -0.4, 0.5, 0.93)), col='#3f6b45')
    for k in range(3):
        G.cyl(None, 'nail_jar', 0.04, 0.09, m('#d9d0b8', 0.35), tuple(r.world('back', 0.75 + k * 0.1, 0.2, 0.93)), seg=12)
    lamp_at = tuple(r.world('back', -0.15, 0.35, 1.3))
    G.cyl(None, 'work_lamp_shade', 0.09, 0.13, m('#2f5f62', 0.6), lamp_at, r2=0.035, seg=16, cap=False)
    G.rod(None, lamp_at, tuple(r.world('back', -0.3, 0.05, 1.45)), 0.008, MT.metal('#2b2522', 0.4), 'lamp_arm', seg=6)
    G.point_light(None, 'work_lamp', lamp_at, 30 if night else 22, (1.0, 0.72, 0.45), 0.05)
    G.cyl(None, 'shop_vac', 0.2, 0.45, m('#e9c46a', 0.5), tuple(r.world('back', -0.5, 0.95, 0.0)), seg=18)
    G.cyl(None, 'shop_vac_lid', 0.21, 0.12, m('#2b2522', 0.6), tuple(r.world('back', -0.5, 0.95, 0.45)), r2=0.16, seg=18)
    G.tube(None, [tuple(r.world('back', -0.35, 0.9, 0.5)), tuple(r.world('back', -0.15, 1.0, 0.25)), tuple(r.world('back', 0.1, 1.05, 0.03))], 0.025, m('#4a4a4a', 0.7), 'vac_hose')
    _tool_chest('tool_chest', tuple(r.world('back', 1.62, 0.3, 0.0)), 0)
    wd_ = wood('#c9a06a', 9)
    _garden_tool('rake', r.world('back', 2.05, 0.35, 0.08), r.world('back', 2.18, 0.08, 1.55), 'rake', wd_)
    _garden_tool('shovel', r.world('back', 1.95, 0.45, 0.15), r.world('back', 2.1, 0.06, 1.35), 'shovel', wd_)
    _garden_tool('broom', r.world('back', 2.15, 0.55, 0.05), r.world('back', 2.22, 0.05, 1.45), 'broom', wd_)
    for k, (txt, c) in enumerate((('MAPLE 7', '#2f6b9a'), ('SUNNY', '#c4322a'), ('DAD 1', '#3f7a46'))):
        u, z = 1.45 + (k % 2) * 0.36, 2.2 - (k // 2) * 0.22 + (0.03 if k == 1 else 0)
        G.box(F, 'plate', (0.3, 0.01, 0.15), m('#efe9de', 0.5), (u, -0.006, z), rot=(0, math.radians((k - 1) * 4), 0), bevel=0.01)
        G.box(F, 'plate_band', (0.3, 0.012, 0.025), m(c, 0.6), (u, -0.006, z + 0.06), rot=(0, math.radians((k - 1) * 4), 0))
        G.text(F, txt, 0.055, m(c, 0.6), (u - 0.11, -0.013, z - 0.035), extrude=0.0)
    r.clock('back', -0.95, 2.2, r=0.14, rim='#2b2522', hour=5, minute=35)
    r.outlet('back', 1.0, 1.0)
    # ceiling: opener rail + motor, door tracks with the rolled-up sections, overhead storage rack with totes
    rail = MT.metal('#8a8f96', 0.4)
    G.box(None, 'opener_rail', (2.5, 0.05, 0.04), rail, (1.0, 0.0, r.H - 0.18))
    G.box(None, 'opener', (0.45, 0.32, 0.2), m('#e8e4da', 0.5), (-0.35, 0.0, r.H - 0.25), bevel=0.02)
    G.box(None, 'opener_light', (0.2, 0.22, 0.012), MT.emission('#fff1d6', 2.0), (-0.35, 0.0, r.H - 0.355))
    G.rod(None, (-0.35, 0.0, r.H - 0.15), (-0.35, 0.0, r.H), 0.01, rail, 'opener_hanger', seg=6)
    nrolled = 0 if night else 2
    for s in (-1, 1):
        G.box(None, 'door_track', (2.6, 0.04, 0.06), rail, (2.3 - 1.3, s * 1.28, 2.3))
    for k in range(nrolled):
        G.box(None, 'rolled_section', (0.54, 2.48, 0.04), MT.matte('#efe6d2', 0.6, 0.02), (2.3 - 0.35 - k * 0.56, 0.0, 2.27), bevel=0.006)
    G.box(None, 'rack_deck', (1.4, 1.1, 0.03), MT.metal('#6f757a', 0.45), (-1.55, 0.25, 2.2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.rod(None, (-1.55 + sx * 0.68, 0.25 + sy * 0.53, 2.2), (-1.55 + sx * 0.68, 0.25 + sy * 0.53, r.H), 0.012, MT.metal('#6f757a', 0.45), 'rack_hanger', seg=6)
    for k, c in enumerate(('#2f6b9a', '#c4322a', '#3f7a46')):
        G.box(None, 'tote', (0.42, 0.6, 0.28), m(c, 0.55), (-2.0 + k * 0.45, 0.25, 2.37), bevel=0.02)
        G.box(None, 'tote_lid', (0.44, 0.62, 0.04), m(TX._darker(c, 0.8), 0.55), (-2.0 + k * 0.45, 0.25, 2.53), bevel=0.01)
    # right side, by the door: kid bike + helmet, recycling bins, ball
    bk = P.bike('bike', (0, 0, 0), 0, None, paint='#2f9a8a'); bk.location = (1.55, -0.6, 0); bk.rotation_euler = (math.radians(7), 0, math.radians(115)); bk.scale = (0.8, 0.8, 0.8)
    G.ball(None, 'helmet', 0.13, m('#e9573f', 0.5), (1.55, 1.3, 1.44), scale=(1.1, 1.25, 0.8), seg=16, rings=10)
    for k, c in enumerate(('#2f6b9a', '#3f7a46')):
        bx, by = -2.0 + k * 0.6, -0.4
        G.box(None, 'bin', (0.52, 0.6, 0.95), m(c, 0.6), (bx, by, 0.475), bevel=0.03)
        G.box(None, 'bin_lid', (0.56, 0.66, 0.06), m(TX._darker(c, 0.8), 0.6), (bx, by - 0.02, 0.98), bevel=0.02)
    G.ball(None, 'soccer', 0.11, MT.stripes('#fbf8f1', '#2b2522', freq=8.0), (0.75, -0.95, 0.11), seg=14, rings=8)
    ld = MT.metal('#b9bcc0', 0.4)
    for s in (-1, 1):
        G.rod(None, tuple(r.world('back', -1.15 + s * 0.2, 0.06, 1.9)), tuple(r.world('back', -1.15 + s * 0.24, 0.55, 0.0)), 0.018, ld, 'ladder_rail', seg=6)
    for k in range(4):
        t = 0.2 + k * 0.2
        G.box(None, 'ladder_step', (0.44, 0.08, 0.025), ld, tuple(r.world('back', -1.15, 0.55 - t * 0.49 / 1.0, 1.9 * t)), bevel=0.004)
    sk = G.root('skateboard', (-0.25, -1.25, 0), 28)
    G.box(sk, 'deck', (0.78, 0.21, 0.018), MT.stripes('#2f6b9a', '#e9c46a', freq=6.0, axis='X', name='deck_stripes'), (0, 0, 0.075), bevel=0.04, seg=3)
    for sx in (-0.25, 0.25):
        G.box(sk, 'truck', (0.04, 0.16, 0.025), MT.metal('#b9bcc0', 0.4), (sx, 0, 0.055))
        for sy in (-0.08, 0.08):
            G.cyl(sk, 'wheel', 0.028, 0.03, m('#f2b6c4', 0.5), (sx, sy, 0.028), rot=(math.radians(90), 0, 0), seg=12)
    if night:
        G.area_light(None, 'tube_glow', (0.2, 1.0, r.H - 0.15), 35, 1.2, (0.92, 0.96, 1.0), sy=0.2)
    cam = ((-0.95, -2.75, 1.45), (0.75, 1.0, 1.0), 20)
    for o in [o for o in bpy.data.objects if o.name.startswith(('outside', 'door_view'))]:
        rk.no_shadow(o)
    L = _L(r, cam[0], key=(lamp_at, tuple(r.world('back', 0.1, 0.45, 0.9))), key_w=45)
    L['window'] = None if night else (tuple(r.world('right', 0.0, -0.3, 0.7)), (-1, 0, 0))
    L['door_sun'] = not night; L['sun_k'] = 7.0
    return dict(L=L, cam=cam, focus=(0.3, 0.9, 1.0), fstop=5.0, preset='night_lamp' if night else 'garage')


# ============================================================ 23. empty bedroom after moving out
def build_empty_bedroom(variant='day'):
    """the same kind of kid room, emptied: bare warm walls with lighter rectangles + nails where frames hung, taped
    boxes, mattress leaning on the wall, empty bookshelf, rolled rug, curtain rod with no curtains, sun on the floor."""
    golden = variant == 'golden'
    r = rk.Room('empty', W=3.6, D=4.0, H=2.6, WY=1.4, wall=TX.plaster('#c99a6a', amount=0.09),
                floor=rk.floor_wood('#b07a46', '#7c4f2c', board=0.12))
    r.window('left', 0.1, 1.5, w=1.0, h=1.2, view='golden' if golden else 'garden', panes=(2, 2), seed=30)
    r.build()
    r.baseboard(); r.crown()
    G.rod(r.F['left'], (-0.55, -0.12, 2.22), (0.75, -0.12, 2.22), 0.012, MT.metal('#b08a4a'), 'bare_rod', seg=8)
    ghost = m('#ddb688', 0.9)
    for (w_, u, z, gw, gh) in (('back', -0.9, 1.6, 0.42, 0.52), ('back', 0.3, 1.75, 0.5, 0.38), ('back', 0.85, 1.45, 0.3, 0.4), ('right', 0.2, 1.6, 0.4, 0.55)):
        G.box(r.F[w_], 'ghost_frame', (gw, 0.002, gh), ghost, (u, -0.001, z))
        G.cyl(r.F[w_], 'nail', 0.004, 0.012, m('#6a6460'), (u, -0.006, z + gh / 2 - 0.04), rot=(math.radians(90), 0, 0), seg=6)
    for (u, z) in ((-0.2, 1.45), (-0.05, 1.38)):
        G.box(r.F['back'], 'tape_bit', (0.04, 0.002, 0.015), m('#efe3b8'), (u, -0.002, z), rot=(0, 0.3, 0))
    P2.height_marks2(r.F['right'], 1.25, 0.0, marks=((0.85, 'Ava 4'), (0.98, 'Ava 6'), (1.12, 'Ava 8'), (1.3, 'Ava 11')))
    rnd = random.Random(7)
    for i, (x, y, z, lab) in enumerate(((0.9, 0.9, 0, 'BOOKS'), (0.9, 0.9, 0.4, 'AVA'), (0.35, 1.0, 0, 'CLOTHES'), (1.1, 0.35, 0, 'FRAGILE'))):
        rk.cardboard_box('box%d' % i, (x, y, z), rnd.uniform(-10, 10), size=(0.5, 0.4, 0.38), label=lab)
    rk.cardboard_box('open_box', (-0.35, -0.3, 0), 20, size=(0.45, 0.35, 0.32), open_=True)
    rk.standing_frame('last_photo', (-0.35, -0.3, 0.32), 20, picture='family', seed=121)
    G.box(None, 'mattress', (0.95, 0.2, 1.85), m('#efe9de', 0.8), tuple(r.world('back', -0.9, 0.18, 0.93)), rot=(math.radians(-6), 0, 0), bevel=0.04, seg=2)
    bc = rk.bookcase('empty_shelf', w=0.7, h=1.5, shelves=4, seed=30, wood_='#efe4cc', extras=False); r.place('right', bc, -0.6, 0.17)
    for o in [o for o in bpy.data.objects if o.name.startswith(('book', 'band')) and o.parent and o.parent.name.startswith('empty_shelf')]:
        bpy.data.objects.remove(o)
    G.rod(None, (-0.8, -0.9, 0.12), (0.4, -1.05, 0.12), 0.12, MT.weave('#7a3a2a', 120.0), 'rolled_rug', seg=14)
    G.box(None, 'tape_roll', (0.1, 0.1, 0.05), m('#d9b07a', 0.5), (0.25, -0.55, 0.025), bevel=0.03)
    r.switch('right', 1.0, 1.15); r.outlet('back', 0.6, 0.28)
    cam = ((0.5, -2.45, 1.4), (-0.15, 0.6, 1.05), 24)
    return dict(L=_L(r, cam[0], sun_el=22 if not golden else 9, sun_k=4.0), cam=cam, focus=(0.0, 0.3, 0.8), fstop=5.0)
