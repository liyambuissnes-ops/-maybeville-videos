"""GRANDPARENTS (24-26): grandma's kitchen, grandma's living room, grandpa's shed. Rooms only, own layouts."""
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


# ============================================================ 24. grandma's kitchen
def build_grandma_kitchen(variant='day'):
    """1960s kitchen: cherry-sprig wallpaper, mint metal cabinets with chrome pulls, cream enamel stove with a kettle,
    copper pots hanging on a rail, canister set, cookie jar on a round table with a doily, lace cafe curtain, radio."""
    night = variant == 'night'
    r = rk.Room('gma_kitchen', W=4.0, D=4.2, H=2.6, WY=1.4, wall=TX.wallpaper_motif('#f0dcb0', '#c4322a', '#3f7a46', size=0.3, kind='sprig'),
                floor=rk.checker('#2f6b5a', '#efe6d4', 0.25))
    r.window('back', 0.85, 1.6, w=0.9, h=0.85, view='garden', night=night, curtain='#f6f0e4', curtain_kind='solid', seed=31)
    r.build()
    G.box(r.F['back'], 'backsplash', (3.4, 0.012, 0.55), TX.tiles_square('#f2e8d2', '#c9b89a', tile=0.11, size=0.66), (0.0, -0.006, 1.2))
    r.baseboard(colour='#2f6b5a'); r.crown()
    for u, w_, sink in ((-1.2, 1.0, False), (0.85, 1.2, True)):
        c = P2.counter2('counter', (0, 0, 0), 0, None, w=w_, colour='#9fd0bc', top='#f2e8d2', sink=sink); r.place('back', c, u, 0.31)
    st = P2.stove2('stove', (0, 0, 0), 0, None, colour='#efe6d4', on=False); r.place('back', st, -0.33, 0.33)
    P2.kettle2('kettle', tuple(r.world('back', -0.45, 0.35, 0.94)), 0, None, colour='#c4322a')
    up = P2.upper_cab2('upper', (0, 0, 0), 0, None, w=1.2, colour='#9fd0bc'); r.place('back', up, -1.2, 0.0, z=1.55)
    G.rod(r.F['back'], (-0.75, -0.08, 1.85), (0.05, -0.08, 1.85), 0.01, MT.metal('#b9bcc0'), 'pot_rail', seg=8)
    for k, rr in enumerate((0.09, 0.11, 0.08)):
        G.cyl(r.F['back'], 'copper_pot', rr, 0.12, MT.metal('#c9824a', 0.45), (-0.6 + k * 0.25, -0.12, 1.62), seg=16)
        G.rod(r.F['back'], (-0.6 + k * 0.25, -0.1, 1.74), (-0.6 + k * 0.25, -0.08, 1.84), 0.006, MT.metal('#b9bcc0'), 'hook', seg=5)
    for k, (h_, lab) in enumerate(((0.22, 'FLOUR'), (0.18, 'SUGAR'), (0.15, 'TEA'))):
        rk.jar('canister%d' % k, tuple(r.world('back', -1.55 + k * 0.17, 0.2, 0.94)), col='#efe6d4', lid='#c4322a', h=h_, r=0.065)
    rk.radio('radio', tuple(r.world('back', -0.85, 0.22, 0.94)), col='#e9c46a')
    rk.plant('sill_violet', tuple(r.world('back', 0.65, 0.07, 1.17)), size=0.3, pot='#f2b6c4', seed=11)
    r.clock('back', 0.0, 2.15, r=0.14, rim='#c4322a', hour=3, minute=30)
    fr = P2.fridge2('fridge', (0, 0, 0), 0, None, colour='#f0e6d0', magnets=True); r.place('right', fr, 0.75, 0.38)
    r.calendar('right', -0.2, 1.55); r.frame('right', -0.9, 1.6, w=0.3, h=0.36, picture='flowers', seed=131)
    r.switch('right', 0.0, 1.15)
    G.box(None, 'table_top', (0.01, 0.01, 0.01), m('#000000'), (0, 0, -1))
    tb = G.root('round_table', (-0.45, -0.55, 0))
    G.cyl(tb, 'top', 0.55, 0.04, wood('#8a5530', 3), (0, 0, 0.74), seg=32)
    G.cyl(tb, 'pedestal', 0.07, 0.7, wood('#6a4024', 3), (0, 0, 0.04), seg=12); G.cyl(tb, 'foot', 0.28, 0.05, wood('#6a4024', 3), (0, 0, 0), r2=0.2, seg=16)
    G.cyl(tb, 'doily', 0.3, 0.004, m('#fbf8f1', 0.9), (0, 0, 0.78), seg=28)
    for k in range(12):
        a = k * math.pi / 6
        G.cyl(tb, 'doily_scallop', 0.05, 0.004, m('#fbf8f1', 0.9), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.78), seg=10)
    rk.jar('cookie_jar', (-0.45, -0.55, 0.785), col='#e9c46a', lid='#8a5530', h=0.2, r=0.09)
    P.plate_food('cookies', (-0.15, -0.7, 0.78), 0, None, food='pancakes'); P.mug('tea', (-0.72, -0.4, 0.78), 0, None, col='#f2b6c4')
    for k, (x, y, rot) in enumerate(((-0.45, 0.1, 180), (-1.1, -0.55, -90), (0.2, -0.55, 90))):
        P2.chair2('chair%d' % k, (x, y, 0), rot, None, wood='#6a4024', cushion='#c4322a')
    rk.rug('mat', (0.8, r.WY - 0.85, 0), w=0.9, d=0.55, kind='braided', cols=('#c4322a', '#efe6d4', '#2f6b5a', '#e9c46a', '#f2b6c4'))
    P2.pendant2('pendant', (-0.45, -0.55, r.H), 0, None, shade='#efe6d4', drop=0.85, power=55 if night else 10, on=True)
    cam = ((0.75, -2.6, 1.45), (-0.3, 0.6, 1.05), 24)
    return dict(L=_L(r, cam[0], sun_el=28), cam=cam, focus=(-0.4, -0.3, 0.9), fstop=5.0)


# ============================================================ 25. grandma's living room
def build_grandma_living(variant='day'):
    """doilies everywhere: wingback armchair with an afghan, wooden console TV, china hutch, fringed lamp, a wall of
    family photos, cuckoo-style clock, candy dish, plaid sofa, crochet pillows, lace curtains, patterned carpet."""
    night = variant == 'night'
    r = rk.Room('gma_living', W=4.4, D=4.4, H=2.6, WY=1.5, wall=TX.wallpaper_motif('#d9b48a', '#f2dcc0', '#8a4a3a', size=0.4, kind='stripe'),
                floor=MT.weave('#8a5a46', 160.0, bump=0.2))
    r.window('left', 0.2, 1.5, w=1.1, h=1.2, view='garden', night=night, curtain='#f6f0e4', curtain_kind='solid', seed=32)
    r.build()
    r.wainscot('#6a4024', h=0.85, kind='panel', walls=('back', 'right'))
    r.baseboard(colour='#4a2a18'); r.crown()
    tv = P2.crt_tv2('crt', (0, 0, 0), 0, None, screen='cartoon', on=True, wood='#6a4024'); r.place('back', tv, -0.85, 0.35)
    G.cyl(None, 'tv_doily', 0.18, 0.004, m('#fbf8f1', 0.9), tuple(r.world('back', -0.85, 0.3, 0.98)), seg=24)
    rk.vase_flowers('tv_flowers', tuple(r.world('back', -0.75, 0.3, 0.985)), vase='#2f6b9a', flowers=('#f2b6c4', '#fbf8f1', '#e9573f'))
    hut = P2.china_hutch2('hutch', (0, 0, 0), 0, None, wood='#5a361e', w=1.1); r.place('back', hut, 1.1, 0.25)
    r.gallery('back', -0.85, 1.85, seed=4, n=4, pictures=('family', 'family', 'landscape', 'family'), moulding='#b08a4a')
    r.clock('back', 0.2, 1.95, r=0.15, rim='#5a361e', hour=4, minute=45)
    ac = rk.wingback('wingback', (0, 0, 0), 0, None, colour='#7a3a4a', wood_='#5a361e', afghan=True, ottoman=True)
    r.place('right', ac, -0.22, 0.72, rot=42)
    lamp = rk.table_lamp('fringe_lamp', tuple(r.world('right', 0.85, 0.3, 0.55)), body='#e9c46a', shade='#f2dcc0', on=True, power=18 if night else 6, lamps=r.lamps)
    st = P2.side_table2('side', (0, 0, 0), 0, None, wood='#5a361e'); r.place('right', st, 0.85, 0.3)
    G.cyl(None, 'side_doily', 0.17, 0.004, m('#fbf8f1', 0.9), tuple(r.world('right', 0.85, 0.3, 0.553)), seg=24)
    for k in range(10):
        G.ball(None, 'fringe', 0.01, m('#c4532f'), tuple(r.world('right', 0.85, 0.3, 0.55) + Vector((math.cos(k * 0.63) * 0.2, math.sin(k * 0.63) * 0.2, 0.36))), seg=6, rings=4)
    sofa = P2.couch2('sofa', (0, 0, 0), 0, None, colour='#4a6a52', width=1.8, seats=2, pillows=('#f2b6c4', '#e9c46a'), ribs=False)
    r.place('left', sofa, -1.1, 0.5)
    ct = rk.coffee_table('coffee', (-0.5, -0.9, 0), 90, w=0.9, d=0.5, wood_='#5a361e')
    rk.rug('rug', (0.0, -0.6, 0), w=2.2, d=1.6, kind='braided', cols=('#7a3a3a', '#d9b27a', '#4a6a52', '#c4532f', '#efe4cc'))
    G.cyl(None, 'candy_dish', 0.09, 0.05, m('#c9824a', 0.4), (-0.5, -0.8, 0.42), r2=0.06, seg=18)
    for k in range(5):
        G.ball(None, 'candy', 0.018, m(('#c4322a', '#e9c46a', '#3f7a46')[k % 3]), (-0.5 + (k - 2) * 0.025, -0.8, 0.47), seg=6, rings=4)
    P3.book('magazine', (-0.4, -1.05, 0.42), 15, None, col='#2f6b9a', open_=False)
    rk.basket('yarn', tuple(r.world('right', -0.5, 0.4, 0)), col='#b98a4a', w=0.32, d=0.25, h=0.18, fill=('#c4322a', '#3f6b9a', '#e9c46a'))
    r.switch('right', 1.5, 1.15)
    cam = ((-0.55, -2.85, 1.45), (0.55, 0.55, 1.05), 24)
    return dict(L=_L(r, cam[0], sun_el=26), cam=cam, focus=(-0.4, 0.2, 0.9), fstop=5.0)


# ============================================================ 26. grandpa's shed / workshop
def build_grandpa_shed(variant='day'):
    """plank shed: tools on nails over a scarred bench, jars of screws on a shelf, coffee can of pencils, old radio,
    stool, flower pots + seed packets, push mower, wheelbarrow, cobwebbed window, bare bulb."""
    golden = variant == 'golden'
    planks = MT.stripes('#8a6a42', '#7a5a36', freq=1 / 0.17, axis='X', name='shed_planks')
    r = rk.Room('shed', W=3.6, D=3.8, H=2.4, WY=1.2, wall=planks, floor=rk.floor_wood('#7a5a36', '#5e4426', board=0.2), ceiling='#6a5030')
    r.window('back', 1.05, 1.55, w=0.7, h=0.6, view='golden' if golden else 'garden', panes=(2, 2), trim='#8a7a5a', seed=33)
    r.door('right', 0.4, w=0.85, h=1.95, colour='#4a6a52', beyond='outside', open_deg=70, panels=1)
    r.build()
    for k in range(-3, 4):
        G.box(None, 'rafter', (r.W, 0.08, 0.12), wood('#5e4426', abs(k)), (0, k * 0.55, r.H - 0.06))
    P2.cobweb2(r.F['back'], (1.45, -0.05, 1.85), 0.25)
    G.box(r.F['back'], 'bench_top', (2.0, 0.6, 0.07), wood('#9a7a4a', 7), (-0.5, -0.3, 0.88), bevel=0.006)
    for sx in (-1, 1):
        G.box(r.F['back'], 'bench_leg', (0.08, 0.5, 0.85), wood('#6a4a2a', 7), (-0.5 + sx * 0.92, -0.3, 0.425))
    G.box(r.F['back'], 'bench_shelf', (1.9, 0.5, 0.03), wood('#6a4a2a', 8), (-0.5, -0.3, 0.2))
    tools = (('#8a8f96', 0.35, 0.05), ('#c4322a', 0.25, 0.04), ('#5a361e', 0.5, 0.03), ('#2f6b9a', 0.3, 0.04), ('#8a8f96', 0.45, 0.06), ('#e9c46a', 0.22, 0.03))
    for k, (c, L, w_) in enumerate(tools):
        u = -1.35 + k * 0.32
        G.cyl(r.F['back'], 'nail', 0.006, 0.04, m('#6a6460'), (u, -0.02, 1.75), rot=(math.radians(90), 0, 0), seg=6)
        G.box(r.F['back'], 'tool_handle', (w_, 0.03, L), wood('#8a5530', k) if k % 2 else m(c, 0.6), (u, -0.03, 1.72 - L / 2), bevel=0.006)
        G.box(r.F['back'], 'tool_head', (w_ * 2.5, 0.035, 0.05), MT.metal('#8a8f96', 0.45) if k % 2 else m(c, 0.6), (u, -0.035, 1.72 - L - 0.02), bevel=0.006)
    G.box(r.F['back'], 'jar_shelf', (1.4, 0.18, 0.03), wood('#6a4a2a', 9), (-0.6, -0.09, 2.0))
    for k in range(7):
        G.cyl(r.F['back'], 'screw_jar', 0.045, 0.12, m('#d9d0b8', 0.35), (-1.2 + k * 0.2, -0.09, 2.015), seg=14)
        G.cyl(r.F['back'], 'screw_lid', 0.047, 0.02, m(('#c4322a', '#3f6b9a', '#e9c46a')[k % 3], 0.6), (-1.2 + k * 0.2, -0.09, 2.135), seg=14)
    rk.radio('shed_radio', tuple(r.world('back', -1.2, 0.3, 0.915)), col='#5a6a52')
    G.cyl(None, 'pencil_can', 0.05, 0.13, MT.metal('#c9824a', 0.5), tuple(r.world('back', -0.75, 0.25, 0.915)), seg=14)
    G.box(None, 'vise', (0.18, 0.12, 0.12), m('#2f5f62', 0.5), tuple(r.world('back', 0.3, 0.2, 0.915)), bevel=0.01)
    G.box(None, 'birdhouse', (0.2, 0.18, 0.22), wood('#b98552', 3), tuple(r.world('back', -0.35, 0.35, 0.915) + Vector((0, 0, 0.11))), bevel=0.004)
    for k in range(3):
        G.cyl(None, 'clay_pot', 0.08, 0.13, m('#b8643e', 0.85), tuple(r.world('back', 0.95, 0.35, 0.0) + Vector((k * 0.02, 0, k * 0.13))), r2=0.1, seg=14)
    for k, c in enumerate(('#e9573f', '#7aa64e', '#f6c453')):
        G.box(r.F['left'], 'seed_packet', (0.09, 0.004, 0.13), m(c, 0.7), (0.3 + k * 0.12, -0.004, 1.4))
    r.calendar('left', -0.4, 1.5)
    stl = G.root('stool', tuple(r.world('back', -0.6, 0.9, 0)))
    G.cyl(stl, 'stool_top', 0.17, 0.04, wood('#9a7a4a', 2), (0, 0, 0.62), seg=16)
    for k in range(3):
        a = k * 2.094
        G.rod(stl, (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.62), (math.cos(a) * 0.2, math.sin(a) * 0.2, 0), 0.018, wood('#6a4a2a'), 'stool_leg', seg=8)
    mw = G.root('mower', (0.9, -0.8, 0), -30)
    G.box(mw, 'deck', (0.5, 0.5, 0.15), m('#3f7a46', 0.6), (0, 0, 0.17), bevel=0.04)
    for sx in (-0.22, 0.22):
        for sy in (-0.22, 0.22):
            G.cyl(mw, 'wheel', 0.09, 0.05, m('#2b2522'), (sx * 1.15, sy, 0.09), rot=(0, math.radians(90), 0), seg=14)
    G.tube(mw, [(0, 0.2, 0.25), (0, 0.6, 0.7), (0, 0.75, 0.95)], 0.015, MT.metal('#9a9ea2'), 'mower_handle')
    # Dec 9 dressing: watering can, potting-soil sack, straw hat on a nail, saw, fishing rod + tackle box, gloves
    wc = G.root('watering_can', (0.5, 0.55, 0), 30)
    G.cyl(wc, 'wc_body', 0.13, 0.26, m('#3f7a8a', 0.55), (0, 0, 0), seg=16)
    G.rod(wc, (0.1, 0, 0.08), (0.32, 0, 0.32), 0.018, m('#3f7a8a', 0.55), 'wc_spout', seg=8)
    G.cyl(wc, 'wc_rose', 0.035, 0.03, m('#3f7a8a', 0.55), (0.33, 0, 0.33), rot=(0, math.radians(45), 0), seg=10)
    G.torus(wc, 'wc_handle', 0.1, 0.014, m('#3f7a8a', 0.55), (-0.04, 0, 0.27), rot=(math.radians(90), 0, 0), seg=16, rseg=4, arc=math.pi)
    G.box(None, 'soil_sack', (0.45, 0.2, 0.62), MT.weave('#b98a52', 70.0, bump=0.15), (-1.6, -0.05, 0.3), rot=(math.radians(-8), 0, math.radians(-80)), bevel=0.06, seg=3)
    G.box(None, 'soil_label', (0.3, 0.01, 0.2), m('#3f7a46', 0.7), (-1.495, -0.07, 0.36), rot=(math.radians(-8), 0, math.radians(-80)))
    G.text(None, 'SOIL', 0.07, m('#f6e7c8', 0.7), (-1.488, -0.07, 0.34), rot=(math.radians(90 - 8), 0, math.radians(-80)), extrude=0.0)
    Fb = r.F['back']
    G.cyl(Fb, 'hat_nail', 0.006, 0.05, m('#6a6460'), (0.55, -0.03, 1.78), rot=(math.radians(90), 0, 0), seg=6)
    G.cyl(Fb, 'hat_brim', 0.21, 0.02, MT.weave('#e2c27a', 60.0, bump=0.3), (0.55, -0.04, 1.6), rot=(math.radians(90), 0, 0), seg=24)
    G.ball(Fb, 'hat_crown', 0.11, MT.weave('#e2c27a', 60.0, bump=0.3), (0.55, -0.1, 1.63), scale=(1, 0.95, 0.8), seg=14, rings=8)
    G.box(Fb, 'hat_band', (0.22, 0.02, 0.035), m('#4a3a2a', 0.7), (0.55, -0.13, 1.6), bevel=0.008)
    Fl = r.F['left']
    G.box(Fl, 'saw_blade', (0.45, 0.004, 0.12), MT.metal('#9ea3a8', 0.4), (0.95, -0.02, 1.15), bevel=0.002)
    G.box(Fl, 'saw_handle', (0.12, 0.03, 0.13), wood('#8a5530', 4), (1.22, -0.03, 1.16), bevel=0.015)
    G.rod(None, (-1.72, 1.1, 0.0), (-1.55, 1.12, 2.15), 0.008, wood('#c9a06a', 3), 'fishing_rod', seg=6)
    G.cyl(None, 'rod_reel', 0.035, 0.03, MT.metal('#9ea3a8', 0.4), (-1.7, 1.08, 0.4), rot=(0, math.radians(90), 0), seg=12)
    G.box(None, 'tackle_box', (0.4, 0.22, 0.18), m('#3f7a46', 0.55), (-1.15, 0.85, 0.305), bevel=0.015)
    G.box(None, 'tackle_lid', (0.41, 0.23, 0.04), m('#336a3c', 0.55), (-1.15, 0.85, 0.41), bevel=0.01)
    for k in range(2):
        G.box(None, 'garden_glove', (0.09, 0.15, 0.025), m('#e9c46a', 0.8), tuple(r.world('back', 0.0 + k * 0.08, 0.42, 0.93)), rot=(0, 0, math.radians(20 + k * 25)), bevel=0.01)
    # cool daylight spilling in through the open door, against the warm bulb
    G.area_light(None, 'door_daylight', tuple(r.world('right', 0.4, -0.7, 1.1)), 90 if not golden else 40, 1.0,
                 (0.72, 0.82, 1.0) if not golden else (1.0, 0.7, 0.45), rot=(0, math.radians(90), 0))
    G.rod(None, (0, -0.2, 2.35), (0, -0.2, 1.9), 0.004, m('#1f1c1a'), 'cord', seg=6)
    G.ball(None, 'bulb', 0.04, MT.emission('#ffe2b0', 10.0), (0, -0.2, 1.86), seg=12, rings=8)
    G.point_light(None, 'bulb_light', (0, -0.2, 1.8), 50, (1.0, 0.72, 0.45), 0.05)
    cam = ((0.45, -1.95, 1.45), (-0.2, 0.6, 1.2), 24)
    return dict(L=_L(r, cam[0], sun_el=24 if not golden else 9, sun_k=3.6, fill_k=1.3, fill_col=(0.74, 0.84, 1.0)), cam=cam, focus=(-0.4, 0.4, 1.0), fstop=5.0)
