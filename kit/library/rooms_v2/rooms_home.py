"""HOME, CORE rooms (1-8). Each build_<key>(variant) builds the room + two kit characters and returns
spec = dict(L=light-context, cam=(loc, aim, lens), focus=pt, fstop=f)."""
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



def _floor_spot(p, spot, yaw=0, style='legs'):
    rk.ANCH_LOG.append(dict(kind='floor', p=tuple(spot), yaw=float(yaw)))
    if p is None:
        return
    import motions as MO
    MO.sit_floor(p, 1, spot, yaw=yaw, dur=1, style=style)


# ============================================================ 1. living room — OUR design (corner view, reading nook)
def build_living(variant='day'):
    """back wall: big 3-pane window over a radiator, built-in bookcases both sides; right wall: rust sofa under a
    gallery; mustard armchair front-left; dad reads in the armchair, kid on the sofa. Style/light only from the reels."""
    night = variant == 'night'
    r = rk.Room('living', W=4.2, D=4.4, H=2.7, WY=1.4, wall=TX.plaster('#c98a62', amount=0.12),
                floor=rk.floor_wood('#a8703e', '#7a4a28', board=0.12))
    r.window('back', -0.15, 1.5, w=1.4, h=1.3, view='golden' if variant == 'golden' else 'garden', night=night,
             panes=(3, 2), curtain='#7a2e2a', curtain_kind='solid', seed=2)
    r.door('left', -1.3, w=0.86, h=2.05, open_deg=70, colour='#efe4cc', night=night, beyond_col='#d9b880')
    r.build()
    r.wainscot('#2f4f55', h=0.85, kind='panel')
    r.baseboard(); r.crown()
    # back wall: built-in bookcases either side of the window, radiator + window seat cushion
    for i, u in enumerate((-1.55, 1.25)):
        bc = rk.bookcase('bookcase', w=0.8, h=2.1, seed=7 + i, wood_='#6a4024'); r.place('back', bc, u, 0.17)
    rad = rk.radiator('radiator', w=1.0); r.place('back', rad, -0.15, 0.12)
    rk.plant('plant_sill', (-0.62, r.WY - 0.08, 0.82), size=0.5, pot='#c4532f', seed=4)
    rk.standing_frame('sill_frame', (0.25, r.WY - 0.06, 0.835), picture='family', seed=3)
    rk.candle('sill_candle', (0.42, r.WY - 0.06, 0.835), lit=night)
    # right wall: rust sofa, gallery above, switch + outlet
    sofa = P2.couch2('sofa', (0, 0, 0), 0, None, colour='#9a4a2c', width=2.0, seats=2, pillows=('#e9c46a', '#2f4f55'))
    r.place('right', sofa, -0.35, 0.5)
    r.gallery('right', -0.35, 1.65, seed=1, n=4, pictures=('landscape', 'drawing', 'family', 'sunset'))
    r.switch('right', 1.3, 1.15); r.outlet('right', 0.75, 0.28)
    rk.throw_blanket('throw', (r.x1 - 0.42, 0.75, 0.75), rot=90, col='#e9c46a')
    # left wall: clock + sconce + small frame by the door
    r.clock('left', 0.35, 1.85, r=0.15, hour=3, minute=40)
    r.sconce('left', 0.35, 1.45, on=night, power=10)
    r.frame('left', -0.4, 1.55, w=0.28, h=0.36, picture='flowers', seed=9, moulding='#2b2522')
    # front: mustard armchair angled to the sofa, coffee table with a mug + book + bowl, floor lamp, rug
    ac = P2.armchair2('armchair', (-0.42, -0.75, 0), 60, None, colour='#c9952e')
    ct = rk.coffee_table('coffee', (0.55, -0.1, 0), 90, w=1.0, d=0.55)
    rk.mug('mug', (0.45, 0.1, 0.42), col='#2f4f55')
    import props3 as P3_
    P3_.book('book_open', (0.62, -0.3, 0.425), 20, None, col='#7a2e2a', open_=True)
    P3_.bowl('fruit', (0.58, 0.2, 0.42), 0, None, col='#e9c46a', food='cereal')
    P2.floor_lamp2('floor_lamp', (-1.75, 0.35, 0), 0, None, on=night or variant == 'golden', power=40)
    rk.rug('rug', (0.15, -0.2, 0), rot=90, w=2.2, d=1.6, kind='diamond', cols=('#8a5a3e', '#d9bf8f', '#3f5f62', '#5a3a2a'))
    rk.basket('toy_basket', (1.55, -1.35, 0), fill=('#c4322a', '#2f6b9a', '#e8b23a'))
    # cast: dad reading in the armchair (faces the sofa), kid on the sofa looking at him
    dad = rk.person('dad', (-0.29, -0.83, 0), yaw=60, expr='smile')
    kid = rk.person('girl', (r.x1 - 0.82, 0.05, 0), yaw=-90, expr='grin')
    rk.sit(dad, (-0.29, -0.83, 0.43), yaw=60)
    rk.sit(kid, (r.x1 - 0.82, 0.05, 0.43), yaw=-90)
    rk.look(kid, (-0.3, -0.8, 1.1)); rk.look(dad, (r.x1 - 0.8, 0.05, 0.95))
    cam = ((0.35, -3.0, 1.15), (0.4, 0.1, 0.92), 24)
    L = _L(r, cam[0], sun_el=26 if variant == 'day' else 9)
    return dict(L=L, cam=cam, focus=(0.0, -0.3, 0.9), fstop=4.0)


# ============================================================ 2. den with TV + game console
def build_living_tv(variant='day'):
    """our den: olive striped wallpaper over walnut panelling, TV cabinet on the back wall, plaid loveseat + beanbag,
    corner lamp, game boxes, posters. Camera from the front-right corner."""
    night = variant == 'night'
    r = rk.Room('den', W=3.8, D=4.2, H=2.6, WY=1.5, wall=MT.wallpaper('#7a7a44', '#6e6e3c', 'stripes', freq=9.0, name='den_wp'),
                floor=MT.weave('#8a6a4a', 160.0, bump=0.2))
    r.window('left', 0.2, 1.45, w=1.0, h=1.1, view='garden', night=night, blinds=True, seed=4)
    r.build()
    r.wainscot('#4a2e1e', h=1.0, kind='bead')
    r.baseboard(colour='#3a2418'); r.crown(colour='#e9dcc0')
    tv = rk.tv_set('tv', on=True, night=night); r.place('back', tv, -0.3, 0.25)
    r.shelf('back', -0.3, 1.95, w=1.1, books=9, seed=11)
    r.poster('back', 1.15, 1.6, w=0.42, h=0.58, kind='planet', seed=1)
    r.poster('right', 0.0, 1.65, w=0.4, h=0.55, kind='band', seed=2)
    r.switch('back', 0.75, 1.15); r.outlet('back', 0.65, 0.3)
    r.clock('left', -0.9, 1.9, r=0.13, rim='#2b2522', hour=8, minute=20)
    ls = P2.couch2('loveseat', (0, 0, 0), 0, None, colour='#7a3a2a', width=1.6, seats=2, pillows=('#e9c46a',), ribs=False)
    r.place('right', ls, -0.6, 0.48)
    rk.throw_blanket('throw', (r.x1 - 0.45, 0.6, 0.78), rot=90, col='#3f6b45')
    rk.pouf('pouf', (0.35, -0.35, 0), col='#2f6b9a'); rk.floor_cushion('fc1', (-0.3, -0.55, 0), 15, col='#c4532f'); rk.floor_cushion('fc2', (-0.05, -0.95, 0), -20, col='#e9c46a', s=0.45)
    import props as P_
    for k, (x, y) in enumerate(((0.05, -0.85), (0.45, -0.95))):
        P_.controller('pad%d' % k, (x, y, 0.012), 30 * k, None, col='#e8e4dc', cable_to=(-0.3, 1.2, 0.0))
    rk.rug('rug', (0.0, -0.4, 0), w=2.0, d=1.4, kind='stripes', cols=('#d9c49a', '#7a3a2a', '#e9c46a', '#3f5f62'))
    st = P2.side_table2('side', (0, 0, 0), 0, None, wood='#4a2e1e'); r.place('right', st, -1.65, 0.3)
    rk.table_lamp('lamp', (r.x1 - 0.3, 1.65 - 1.65 + 0.15 - 0.0 + 0.0, 0.55), body='#e9c46a', on=True, power=16 if night else 6, lamps=r.lamps)
    rk.glass_milk('soda', (r.x1 - 0.22, 0.05, 0.55))
    rk.plant('plant', (-1.6, r.WY - 0.3, 0), size=1.3, pot='#2f4f55', seed=3)
    rk.stack_books('comics', (-0.6, -0.9, 0), n=3, seed=6)
    cam = ((1.2, -2.55, 1.35), (-0.45, 0.8, 1.12), 24)
    return dict(L=_L(r, cam[0], sun_el=30), cam=cam, focus=(-0.2, 0.6, 0.9), fstop=5.0)


# ============================================================ 3. kitchen at night
def build_kitchen_night(variant='night'):
    """teal shaker cabinets on the back wall, mustard tile backsplash, sink under a night window, rust pendant over a
    small round table front-left, fridge with drawings on the right wall, dotted cream wallpaper."""
    night = variant == 'night'
    r = rk.Room('kitchen_n', W=4.0, D=4.2, H=2.65, WY=1.5, wall=TX.wallpaper_motif('#e6cf9a', '#c98a52', '#7a4a2a', size=0.35, kind='dot'),
                floor=rk.checker('#7a3a2a', '#e6d6b4', 0.3))
    r.window('back', 0.55, 1.6, w=0.95, h=0.85, view='dawn' if variant == 'dawn' else 'garden', night=night, curtain='#c4532f', panes=(2, 2), seed=5)
    r.build()
    G.box(r.F['back'], 'backsplash', (3.2, 0.012, 0.62), TX.tiles_square('#d9a03a', '#efe2c4', tile=0.1, size=0.6), (0.1, -0.006, 1.24))
    r.baseboard(colour='#e9dcc0'); r.crown(colour='#e9dcc0')
    for u, w_, sink in ((-0.95, 1.2, False), (0.55, 1.4, True)):
        c = P2.counter2('counter', (0, 0, 0), 0, None, w=w_, colour='#2f5f5a', top='#e6dcc8', sink=sink); r.place('back', c, u, 0.31)
    st = P2.stove2('stove', (0, 0, 0), 0, None, colour='#e6dcc8', on=False); r.place('back', st, -1.8 + 0.25, 0.33)
    up = P2.upper_cab2('upper', (0, 0, 0), 0, None, w=1.3, colour='#2f5f5a'); r.place('back', up, -0.95, 0.0, z=1.55)
    G.box(r.F['back'], 'under_cab_light', (1.2, 0.04, 0.015), MT.emission('#ffd79a', 6 if night else 0.5), (-0.95, -0.17, 1.54))
    if night:
        G.area_light(r.F['back'], 'under_cab', (-0.95, -0.2, 1.52), 25, 1.1, (1.0, 0.75, 0.48), rot=(0, 0, 0), sy=0.1)
    r.shelf('back', 1.45, 1.95, w=0.5, books=0, seed=1)
    for k, (c, lid) in enumerate((('#e9c46a', '#c4532f'), ('#f2e8d2', '#2f5f5a'), ('#c4532f', '#e9c46a'))):
        rk.jar('jar%d' % k, (-1.35 + k * 0.14, r.WY - 0.15, 0.94), col=c, lid=lid, h=0.12 + 0.03 * k)
    rk.toaster('toaster', (-0.55, r.WY - 0.25, 0.94), col='#c4322a')
    P2.kettle2('kettle', (-1.75, r.WY - 0.45, 0.94), 0, None, colour='#2f5f5a')
    P2.fruit_bowl2('fruit', (1.05, r.WY - 0.3, 0.94), 0, None, bowl='#2f6b9a')
    rk.plant('herb', (0.25, r.WY - 0.06, 1.18), size=0.4, pot='#c4532f', seed=1)
    r.clock('back', -0.2, 2.15, r=0.13, rim='#c4532f', hour=9 if night else 6, minute=45)
    fr = P2.fridge2('fridge', (0, 0, 0), 0, None, colour='#e6dcc8', magnets=True); r.place('right', fr, 0.6, 0.38)
    r.calendar('right', -0.3, 1.5); r.switch('right', -0.75, 1.15)
    # dining corner: round table, two chairs, pendant on (main light)
    P2.pendant2('pendant', (-0.6, -0.55, r.H), 0, None, shade='#b8452e', drop=0.95, power=70 if night else 12, on=True)
    r.lamps.append(Vector((-0.6, -0.55, r.H - 1.0)))
    P2.dining_table2('table', (-0.6, -0.55, 0), 0, None, w=1.0, d=0.8, cloth='#e9c46a')
    P2.chair2('chair1', (-0.6, 0.05, 0), 180, None, cushion='#c4532f'); P2.chair2('chair2', (-1.3, -0.55, 0), -90, None, cushion='#c4532f')
    P.mug('mug', (-0.45, -0.45, 0.76), 0, None, col='#2f5f5a'); P3.bowl('bowl', (-0.75, -0.62, 0.76), 0, None, col='#f2e8d2', food='soup')
    rk.glass_milk('milk', (-0.42, -0.75, 0.76)); rk.candle('candle', (-0.6, -0.3, 0.76), lit=night)
    cam = ((0.75, -2.65, 1.35), (-0.3, 0.7, 0.95), 24)
    return dict(L=_L(r, cam[0]), cam=cam, focus=(-0.5, -0.4, 0.9), fstop=5.0)


# ============================================================ 4. kitchen by day (breakfast)
def build_kitchen_day(variant='day'):
    """farmhouse breakfast kitchen: butter walls, cream cabinets with butcher-block tops, open shelf with plates,
    big sunny side window, wooden table + bench with cereal, juice and toast."""
    r = rk.Room('kitchen_d', W=4.2, D=4.4, H=2.7, WY=1.4, wall=TX.plaster('#e8c578', amount=0.1),
                floor=rk.floor_wood('#c08a52', '#8a5a32', board=0.16))
    r.window('left', -0.35, 1.5, w=1.15, h=1.25, view='golden' if variant == 'golden' else 'garden', night=False, curtain='#3f7a46', panes=(2, 3), seed=6)
    r.build()
    G.box(r.F['back'], 'backsplash', (3.4, 0.012, 0.55), MT.tile_grout('#f2ead8', '#bfae92', 0.12), (0.2, -0.006, 1.2))
    r.baseboard(); r.crown()
    c = P2.counter2('counter', (0, 0, 0), 0, None, w=2.6, colour='#efe4cc', top='#b98552', sink=True); r.place('back', c, 0.4, 0.31)
    fr = P2.fridge2('fridge', (0, 0, 0), 0, None, colour='#7fb3a8', magnets=True); r.place('back', fr, -1.55, 0.38)
    sh = rk.G.root('plate_shelf'); r.place('back', sh, 0.4, 0.0, z=1.75)
    wm = wood('#8a5a32', 2)
    G.box(sh, 'board', (1.6, 0.22, 0.03), wm, (0, -0.11, 0)); G.box(sh, 'board2', (1.6, 0.22, 0.03), wm, (0, -0.11, 0.4))
    for k in range(7):
        G.cyl(sh, 'plate', 0.11, 0.012, m(['#f2ead8', '#2f6b9a', '#c4532f'][k % 3], 0.5), (-0.65 + k * 0.2, -0.08, 0.13), rot=(math.radians(75), 0, 0), seg=24)
    for k in range(5):
        G.cyl(sh, 'cup', 0.04, 0.09, m(['#c4532f', '#e9c46a', '#3f7a46'][k % 3], 0.5), (-0.6 + k * 0.3, -0.1, 0.415), seg=14)
    rk.toaster('toaster', (-0.3, r.WY - 0.25, 0.94), col='#2f6b9a')
    rk.cereal_box('cereal_c', (0.95, r.WY - 0.2, 0.94), col='#e9573f', band='#f6c453')
    rk.plant('herbs', (0.4, r.WY - 0.08, 1.48), size=0.35, pot='#c4532f', seed=2)
    P2.kettle2('kettle', (1.35, r.WY - 0.3, 0.94), 0, None, colour='#c4322a')
    r.clock('right', 0.9, 1.95, r=0.15, rim='#2f6b9a', hour=7, minute=30)
    r.drawing('right', 0.2, 1.55, seed=12, w=0.22, tilt=3); r.drawing('right', -0.25, 1.5, seed=13, w=0.2, tilt=-4)
    r.switch('right', 1.4, 1.15)
    # breakfast table + bench in the sun
    P2.dining_table2('table', (-0.55, -0.55, 0), 90, None, w=1.4, d=0.8)
    bn = rk.bench('bench', (-1.12, -0.55, 0), -90, w=1.3, cushion='#c4532f', cubbies=False)
    P2.chair2('chair', (0.05, -0.55, 0), -90, None, cushion='#3f7a46')   # faces the table (was backwards)
    P3.bowl('b1', (-0.75, -0.25, 0.76), 0, None, col='#f2e8d2', food='cereal'); P3.bowl('b2', (-0.75, -0.85, 0.76), 0, None, col='#2f6b9a', food='cereal')
    rk.cereal_box('cereal_t', (-0.45, -0.95, 0.76), 70, col='#f6c453', band='#2f6b9a')
    rk.glass_milk('juice', (-0.4, -0.3, 0.76)); P.plate_food('toast', (-0.5, -0.6, 0.76), 0, None, food='pancakes')
    P3.spoon('spoon', (-0.62, -0.15, 0.765), 80, None)
    rk.vase_flowers('flowers', (-0.25, -0.55, 0.76), vase='#efe4cc')
    cam = ((1.15, -2.75, 1.4), (-0.45, 0.6, 1.08), 24)
    return dict(L=_L(r, cam[0], sun_el=24 if variant == 'day' else 9, sun_k=3.6), cam=cam, focus=(-0.5, -0.5, 0.8), fstop=5.0)


# ============================================================ 5. dining room, birthday
def build_dining_birthday(variant='day'):
    """butter-yellow walls over white beadboard, gingham cloth, cake with candles, paper cups, party hats,
    bunting across the back wall, china hutch, framed landscape, window with sheer."""
    night = variant == 'night'
    r = rk.Room('dining', W=4.0, D=4.2, H=2.7, WY=1.5, wall=TX.plaster('#e7c25a', amount=0.1),
                floor=rk.floor_wood('#9a643a', '#6e4426', board=0.13))
    r.window('right', -0.2, 1.5, w=1.0, h=1.2, view='garden', night=night, curtain='#2f6b9a', curtain_kind='stripes', seed=8)
    r.door('left', 0.3, w=0.85, h=2.04, slab=False, night=night, beyond_col='#cfa76a')
    r.build()
    r.wainscot('#f2ead8', h=0.95, kind='bead')
    r.baseboard(); r.crown()
    hut = P2.china_hutch2('hutch', (0, 0, 0), 0, None, wood='#6a4024', w=1.1); r.place('back', hut, 1.1, 0.25)
    r.frame('back', -0.55, 1.7, w=0.7, h=0.48, picture='landscape', seed=21)
    r.sconce('back', -1.35, 1.55, on=night, power=12); r.sconce('back', 0.25, 1.55, on=night, power=12)
    rk.bunting(None, (r.x0 + 0.05, r.WY - 0.05, 2.25), (r.x1 - 0.05, r.WY - 0.05, 2.25), n=13, droop=0.18)
    r.switch('left', -0.35, 1.15); r.clock('left', 1.0, 1.95, r=0.13, hour=3, minute=0)
    r.outlet('back', -1.6, 0.28)
    # table with gingham, cake, plates, cups, hats
    P2.dining_table2('table', (-0.3, -0.2, 0), 0, None, w=1.5, d=0.9, cloth=None)
    G.box(None, 'tablecloth', (1.62, 1.02, 0.008), MT.gingham('#f4efe4', '#c4322a', freq=20.0, name='bday_ging'), (-0.3, -0.2, 0.756))
    for sx in (-1, 1):
        G.box(None, 'cloth_drop', (0.008, 1.02, 0.18), MT.gingham('#f4efe4', '#c4322a', freq=20.0, name='bday_ging'), (-0.3 + sx * 0.81, -0.2, 0.67))
    G.box(None, 'cloth_drop_f', (1.62, 0.008, 0.18), MT.gingham('#f4efe4', '#c4322a', freq=20.0, name='bday_ging'), (-0.3, -0.71, 0.67))
    P.cake('cake', (-0.3, -0.15, 0.76), 0, None, col='#f2b6c4', candles=7, lit=True, power=4 if not night else 7)
    for k, (x, y) in enumerate(((-0.85, -0.45), (0.25, -0.45), (-0.85, 0.12), (0.25, 0.12))):
        G.cyl(None, 'plate', 0.11, 0.012, m('#fbf8f1', 0.5), (x, y, 0.765), seg=28)
        G.cyl(None, 'cup', 0.035, 0.1, MT.stripes(['#2f6b9a', '#c4322a', '#3f7a46', '#e9c46a'][k], '#fbf8f1', freq=50.0, axis='Z'), (x + 0.15, y + 0.05, 0.765), r2=0.045, seg=14)
        rk.party_hat('hat%d' % k, (x - 0.05, y + 0.12, 0.765), col=['#2f6b9a', '#c4322a', '#3f7a46', '#e9c46a'][k])
    rk.gift = None
    P3.gift('gift1', (0.55, 0.3, 0.765), 0, None, col='#3f8fc8'); P3.gift('gift2', (0.35, 0.35, 0.765), 0, None, size=(0.14, 0.12, 0.1), col='#c4322a', ribbon='#f6e7c8')
    for k, (x, y, rot) in enumerate(((-0.3, 0.38, 180), (-1.2, -0.2, -90), (0.6, -0.2, 90))):
        P2.chair2('chair%d' % k, (x, y, 0), rot, None, cushion='#2f6b9a')
    import props3 as P3_
    P3_.balloon = None
    P2.balloon2('balloon1', (-1.5, 0.9, 0), 0, None, colour='#c4322a', h=1.7); P2.balloon2('balloon2', (-1.35, 1.05, 0), 0, None, colour='#2f6b9a', h=1.85)
    cam = ((0.55, -2.7, 1.4), (-0.35, 0.6, 0.95), 24)
    L = _L(r, cam[0], sun_el=30)
    return dict(L=L, cam=cam, focus=(-0.3, -0.15, 0.85), fstop=5.0)


# ============================================================ 6. hallway + front door
def build_hallway(variant='day'):
    """long hall looking to a teal front door: terracotta sprig wallpaper over cream wainscot, patterned runner,
    a side bedroom doorframe in front with pencil height marks, sconces, drawings, coat hook, night light."""
    night = variant == 'night'
    r = rk.Room('hall', W=1.7, D=5.2, H=2.6, WY=2.6, wall=TX.wallpaper_motif('#c9825e', '#f2dcc0', '#6a3a22', size=0.38, kind='sprig'),
                floor=rk.floor_wood('#a06a3c', '#74482a', board=0.12))
    r.door('back', 0.0, w=0.95, h=2.1, colour='#2f6b6b', glass=True, beyond='outside', night=night, open_deg=0, panels=4, knob='#c9a45a')
    r.door('left', 1.1, w=0.82, h=2.04, open_deg=80, colour='#efe4cc', night=night, beyond_col='#d9c49a')
    r.door('right', -0.2, w=0.82, h=2.04, open_deg=0, colour='#efe4cc', night=night, beyond=None)
    r.door('right', 1.9, w=0.82, h=2.04, slab=False, night=night, beyond_col='#e6c48e')
    r.build()
    r.wainscot('#efe4cc', h=0.95, kind='panel')
    r.baseboard(); r.crown()
    P2.height_marks2(r.F['left'], 1.1 + 0.41 + 0.09, -0.04, marks=((0.78, 'Noa 3'), (0.9, 'Noa 4'), (1.0, 'Eli 5'), (1.08, 'Noa 5'), (1.17, 'Eli 6'), (1.24, 'Noa 6')))
    r.sconce('left', -0.4, 1.75, on=night, power=10); r.sconce('right', 0.85, 1.75, on=night, power=10)
    r.drawing('left', 0.1, 1.45, seed=21, w=0.22, tilt=-2); r.frame('left', -1.3, 1.6, w=0.36, h=0.46, picture='family', seed=31)
    r.frame('right', -1.25, 1.65, w=0.42, h=0.32, picture='landscape', seed=32, moulding='#2b2522')
    r.switch('left', 1.1 - 0.55, 1.15); r.switch('back', 0.65, 1.15)
    P2.night_light2(r.F['right'], 0.3, 0.32, 0.0, on=night)
    r.hooks('back', -0.6, 1.62, n=2, coats=('#c4532f', '#e9c46a'))
    P2.runner2('runner', (0, 0.0, 0), 0, None, w=0.75, L=4.2, colour='#7a2e2a', stripe='#e9c46a')
    rk.shoes_pair('shoes1', (0.55, r.WY - 0.35, 0), 10, col='#c4532f', size=0.8); rk.shoes_pair('shoes2', (0.35, r.WY - 0.45, 0), -15, col='#2f4f6f')
    rk.umbrella_stand('umbrellas', (0.62, r.WY - 0.7, 0))
    if night:
        P2.pendant2('hall_pendant', (0, 0.6, r.H), 0, None, shade='#c9a45a', drop=0.35, power=25, on=True)
    cam = ((0.15, -2.45, 1.35), (0.0, 2.0, 1.05), 24)
    L = _L(r, cam[0], key=((0.0, r.WY + 0.6, 2.0), (0.0, 0.0, 0.5)), key_w=180)
    return dict(L=L, cam=cam, focus=(0.0, 1.0, 1.0), fstop=5.0)


# ============================================================ 7. stairs + upstairs landing
def build_stairs(variant='day', win_x=-0.75):
    """stair along the left wall rising to a landing with a railing; a window + frame at the top, wainscot,
    runner on the treads, a basket of laundry on the bottom step, console table + mirror at the foot."""
    night = variant == 'night'
    r = rk.Room('stairs', W=3.2, D=4.6, H=5.2, WY=1.8, wall=TX.plaster('#cf9566', amount=0.1),
                floor=rk.floor_wood('#9a643a', '#6e4426', board=0.13), ceiling_on=False)
    r.window('back', win_x, 3.85, w=0.8, h=1.0, view='garden', night=night, curtain=None, seed=9)   # win_x=0.85 (video 009): window over the landing, not at the stair top
    r.door('back', 0.75, w=0.75, h=1.95, colour='#efe4cc', beyond=None, panels=1)
    r.build()
    G.box(r.R, 'ceiling_up', (4, 6, 0.06), m('#e9dcc2', 0.95), (0, 0, r.H + 0.03))
    r.wainscot('#efe4cc', h=0.9, kind='bead', walls=('right',))
    r.baseboard(walls=('right', 'back'))
    # stair: 13 steps from y=-1.6 up to the landing at z=2.6
    n, rise, run = 13, 0.2, 0.25
    st = P2.stairs2('stair', (-0.9, -1.75, 0), 0, None, w=1.0, n=n, rise=rise, run=run, wood='#8a5530', riser='#efe4cc', stringer='#efe4cc')
    G.box(None, 'stair_runner', (0.6, n * run * 1.25, 0.006), MT.weave('#2f4f55', 140.0, bump=0.2),
          (-0.9, -1.75 + n * run / 2, n * rise / 2 + 0.03), rot=(math.atan2(n * rise, n * run), 0, 0))
    ly = -1.75 + n * run                                         # landing front edge
    G.box(None, 'landing', (r.W, r.WY - ly + 0.2, 0.22), rk.floor_wood('#9a643a', '#6e4426'), (0, (r.WY + ly) / 2 + 0.05, n * rise - 0.11))
    G.box(None, 'landing_fascia', (r.W - 1.0, 0.03, 0.3), m('#efe4cc', 0.6), (0.5, ly - 0.0, n * rise - 0.15))
    # landing railing
    hm = wood('#6a4024', 3)
    G.box(None, 'rail', (r.W - 1.4, 0.07, 0.06), hm, (0.55, ly + 0.05, n * rise + 0.92), bevel=0.01)
    for k in range(int((r.W - 1.4) / 0.13)):
        G.rod(None, (-0.15 + k * 0.13, ly + 0.05, n * rise), (-0.15 + k * 0.13, ly + 0.05, n * rise + 0.9), 0.014, m('#efe4cc', 0.6), 'baluster', seg=8)
    G.box(None, 'newel_top', (0.1, 0.1, 1.05), hm, (-0.2, ly + 0.05, n * rise + 0.52), bevel=0.008)
    # upstairs: door, frame, sconce on the back wall
    side = win_x > 0
    r.frame('back', -0.75 if side else 0.55, 3.75, w=0.42, h=0.5, picture='family', seed=41)
    r.sconce('back', 0.0 if side else 1.15, 3.85, on=night, power=14)
    rk.plant('landing_plant', (1.2, r.WY - 0.3, n * rise), size=1.2, pot='#2f4f55', seed=5)
    # downstairs: console + mirror on the right wall, gallery climbing the left wall
    con = P2.side_table2('console', (0, 0, 0), 0, None, wood='#6a4024', h=0.8, w=0.4); r.place('right', con, 0.3, 0.25)
    r.mirror('right', 0.3, 1.45, w=0.5, h=0.7, frame='#b08a4a', oval=True)
    rk.vase_flowers('console_flowers', r.world('right', 0.2, 0.25, 0.8) - Vector((0, 0, 0)), vase='#c4532f')
    rk.basket('laundry', (-0.9, -1.75 + run * 1.5, rise * 2), col='#b98a4a', fill=('#f2ead8', '#2f6b9a', '#c4532f'))
    # under the stair (Dec 9): little cupboard door, a picture, shoes + a basket of balls on the floor
    xs = -0.34                                                    # open side face of the stair (stringer outer face)
    G.box(None, 'cupboard_trim', (0.03, 0.74, 1.42), m('#efe4cc', 0.6), (xs + 0.01, 0.55, 0.71), bevel=0.006)
    G.box(None, 'cupboard_door', (0.03, 0.62, 1.3), m('#2f4f55', 0.6), (xs + 0.025, 0.55, 0.66), bevel=0.006)
    for z0 in (0.38, 0.95):
        G.box(None, 'cupboard_panel', (0.012, 0.46, 0.42), m('#27434a', 0.6), (xs + 0.045, 0.55, z0), bevel=0.004)
    G.ball(None, 'cupboard_knob', 0.022, MT.metal('#c9a45a', 0.3), (xs + 0.06, 0.32, 0.7), seg=10, rings=6)
    G.box(None, 'under_frame', (0.025, 0.26, 0.3), m('#6a4024', 0.6), (xs + 0.015, -0.55, 0.6), bevel=0.004)
    G.box(None, 'under_pic', (0.01, 0.2, 0.24), MT.stripes('#f29a76', '#e9c46a', freq=14.0, axis='Z', name='pic_sunset'), (xs + 0.03, -0.55, 0.6))
    G.box(None, 'hook_rail', (0.03, 0.5, 0.05), wood('#6a4024', 2), (xs + 0.02, -0.1, 0.92), bevel=0.004)
    for k, c in enumerate(('#c4532f', '#2f6b9a')):
        G.rod(None, (xs + 0.03, -0.25 + k * 0.3, 0.92), (xs + 0.09, -0.25 + k * 0.3, 0.95), 0.008, MT.metal('#c9a45a', 0.3), 'hook', seg=6)
        G.box(None, 'hung_scarf', (0.03, 0.1, 0.4), MT.knit(c), (xs + 0.07, -0.25 + k * 0.3, 0.72), bevel=0.01)
    rk.shoes_pair('under_shoes', (-0.15, -0.75, 0), 90, col='#2b2522')
    rk.shoes_pair('under_shoes_kid', (-0.18, -0.4, 0), 80, col='#e9573f', size=0.7)
    rk.basket('ball_basket', (-0.2, 0.05, 0), col='#b98a4a', w=0.34, d=0.28, h=0.22)
    for k, c in enumerate(('#e9573f', '#2f6b9a', '#e9c46a')):
        G.ball(None, 'basket_ball', 0.07, m(c, 0.6), (-0.28 + k * 0.08, 0.05 + (k % 2) * 0.05, 0.25), seg=12, rings=8)
    for k in range(4):
        r.frame('left', -1.2 + k * 0.6, 1.5 + k * 0.5, w=0.3, h=0.38 if k % 2 else 0.3, picture=('family', 'landscape', 'flowers', 'sunset')[k], seed=50 + k,
                moulding='#2b2522' if k % 2 else '#6a4024')
    r.frame('back', -0.05, 1.45, w=0.3, h=0.4, picture='sunset', seed=60)
    r.switch('right', 1.1, 1.15)
    rk.rug('hall_rug', (0.65, -1.2, 0), w=1.0, d=1.6, kind='stripes', cols=('#c4532f', '#efe6d2', '#2f4f55', '#e9c46a'))
    cam = ((0.85, -3.1, 1.25), (-0.15, 0.6, 1.9), 22)
    L = _L(r, cam[0], key=((win_x, r.WY + 1.0, 4.2), (0.0, -1.0, 1.0)), key_w=260)
    L['c'] = (0, 0, 2.0)
    return dict(L=L, cam=cam, focus=(-0.4, 0.0, 1.5), fstop=6.0)


# ============================================================ 8. entry with coat hooks, shoes, backpacks
def build_entry(variant='day'):
    """mudroom entry: front door with side light, coat hooks over a cubby bench (shoes), backpacks, key bowl on a
    shelf, mirror, umbrellas, boot tray, coir mat. Morning light through the side light."""
    r = rk.Room('entry', W=3.2, D=3.8, H=2.6, WY=1.3, wall=TX.plaster('#d6a86c', amount=0.1),
                floor=MT.tile_grout('#b8643e', '#e6d6b4', 0.15))
    r.door('left', 0.35, w=0.95, h=2.1, colour='#7a2e2a', glass=True, beyond='outside', open_deg=0, panels=4)
    r.window('left', -0.4, 1.3, w=0.32, h=1.5, view='street', night=False, panes=(1, 4), seed=12)
    r.build()
    r.wainscot('#3f5f55', h=1.0, kind='bead', walls=('back', 'right'))
    r.baseboard(colour='#2a3f3a'); r.crown()
    b = rk.bench('bench', w=1.3, cushion='#c4532f'); r.place('back', b, 0.2, 0.22)
    cr = rk.coat_rack('coats', w=1.3); r.place('back', cr, 0.2, 0.0, z=1.68)
    sh = rk.G.root('top_shelf'); r.place('back', sh, 0.2, 0.0, z=1.9)
    G.box(sh, 'board', (1.4, 0.28, 0.03), wood('#6a4024', 4), (0, -0.14, 0))
    for k, c in enumerate(('#c4532f', '#2f4f55', '#b98a4a')):
        rk.basket('bin%d' % k, (0, 0, 0), col=c, w=0.36, d=0.24, h=0.2).parent = sh
        bpy.data.objects[[o.name for o in bpy.data.objects if o.name.startswith('bin%d' % k)][0]].location = (-0.45 + k * 0.45, -0.14, 0.015)
    import props3 as P3_
    bp1 = P3_.backpack('bp1', (0, 0, 0), 0, None, col='#2f6b9a'); r.place('back', bp1, -0.3, 0.32, z=0.0)
    bp2 = P3_.backpack('bp2', (0, 0, 0), 20, None, col='#e9573f'); r.place('back', bp2, 0.95, 0.55, rot=-15, z=0.0)
    r.mirror('right', 0.3, 1.5, w=0.55, h=0.8, frame='#2b2522')
    con = rk.G.root('key_shelf'); r.place('right', con, 0.3, 0.0, z=1.0)
    G.box(con, 'board', (0.6, 0.18, 0.03), wood('#6a4024', 6), (0, -0.09, 0))
    P3.bowl('key_bowl', (0, 0, 0), 0, None, col='#c4532f', food='none').parent = con
    bpy.data.objects[[o.name for o in bpy.data.objects if o.name.startswith('key_bowl')][0]].location = (0.12, -0.09, 0.015)
    rk.umbrella_stand('umbrellas', r.world('right', 1.0, 0.2, 0))
    rk.shoes_pair('s1', (0.55, 0.3, 0), 25, col='#2b2522'); rk.shoes_pair('s2', (0.85, 0.45, 0), -10, col='#f2b6c4', size=0.75)
    G.box(None, 'boot_tray', (0.7, 0.4, 0.03), m('#2b2522', 0.8), (-0.95, -0.9, 0.015))
    rk.shoes_pair('boots', (-0.95, -0.9, 0.03), 0, col='#e9c46a', size=0.9)
    G.box(None, 'mat', (0.8, 0.55, 0.015), MT.weave('#b98a4a', 90.0, bump=0.4), (r.x0 + 0.45, 0.35, 0.008))
    # break up the tile (Dec 9): dark tile border inset from the walls + a long runner from the door to the bench
    bd = m('#6a3424', 0.8)
    for (sx, sy, cx, cy) in ((2.7, 0.12, 0.0, 1.0), (2.7, 0.12, 0.0, -2.25), (0.12, 3.37, -1.29, -0.625), (0.12, 3.37, 1.29, -0.625)):
        G.box(None, 'tile_border', (sx, sy, 0.004), bd, (cx, cy, 0.002))
    for (sx, sy, cx, cy) in ((2.42, 0.05, 0.0, 0.87), (2.42, 0.05, 0.0, -2.12), (0.05, 3.0, -1.16, -0.625), (0.05, 3.0, 1.16, -0.625)):
        G.box(None, 'tile_border_in', (sx, sy, 0.004), m('#e6d6b4', 0.8), (cx, cy, 0.002))
    rk.rug('runner', (0.15, -0.7, 0), w=0.9, d=1.9, kind='diamond', cols=('#2f4f55', '#e9c46a', '#c4532f', '#efe4cc'))
    r.switch('back', -0.9, 1.15); r.drawing('right', -0.45, 1.55, seed=33, w=0.2)
    r.clock('back', 1.25, 2.2, r=0.11, hour=7, minute=50)
    cam = ((0.85, -2.6, 1.4), (-0.15, 0.8, 1.15), 24)
    L = _L(r, cam[0], sun_el=22 if variant == 'day' else 8)
    return dict(L=L, cam=cam, focus=(0.0, 0.6, 0.9), fstop=5.0)
