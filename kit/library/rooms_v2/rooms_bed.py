"""HOME, BEDROOMS (9-16). build_<key>(variant) -> spec (rooms only; our own layouts, reel style + light)."""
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


def _nightstand(r, wall, u, off=0.22, lamp_on=False, power=14, wood_='#8a5530', shade_col=None):
    ns = P2.nightstand2('nightstand', (0, 0, 0), 0, None, wood=wood_, lamp=True, on=lamp_on, power=power)
    r.place(wall, ns, u, off)
    if lamp_on:
        r.lamps.append(r.world(wall, u, off, 0.85))
    return ns


# ============================================================ 9. nursery
def build_nursery(variant='night'):
    """sage walls with a printed border, crib in the left corner under a mobile, rocker by the window, painted dresser
    used as a changing table with a lamp, plush shelf, wooden name letters, braided rug, gingham curtains."""
    night = variant == 'night'
    r = rk.Room('nursery', W=3.8, D=4.0, H=2.6, WY=1.4, wall=TX.plaster('#8e9a68', amount=0.1),
                floor=rk.floor_wood('#b07a46', '#7c4f2c', board=0.12))
    r.window('back', 0.55, 1.5, w=0.95, h=1.1, view='dawn' if variant == 'dawn' else 'garden', night=night,
             curtain='#c4532f', curtain_kind='gingham', seed=14)
    r.build()
    r.border(TX.wallpaper_motif('#efe2c4', '#c4532f', '#3f7a46', size=0.18, kind='sprig', name='nursery_border'), 1.18, h=0.14)
    r.baseboard(); r.crown()
    cr = rk.crib2('crib', blanket='#e9c46a'); r.place('left', cr, 0.35, 0.4)
    r.clock('left', 0.35, 2.05, r=0.13, rim='#efe4cc', hour=2, minute=10)
    rk.letters(r.F['left'], 'MIA', 0.35, 1.6, size=0.17)
    rock = rk.rocker2('rocker', wood_='#7a4a2a', cushion='#e9c46a'); r.place('back', rock, -0.55, 0.65, rot=20)
    rk.throw_blanket('rocker_throw', r.world('back', -0.55, 0.62, 0.6), rot=20, col='#f2b6c4', w=0.4, d=0.4)
    r.sconce('back', -0.55, 1.75, on=night or variant == 'dawn', power=14, shade='#f6d9a8')
    dr = P2.dresser2('dresser', (0, 0, 0), 0, None, colour='#efe4cc', w=1.0); r.place('right', dr, 0.6, 0.27)
    G.box(r.F['right'], 'changing_pad', (0.7, 0.45, 0.07), m('#9fc4a8', 0.8), (0.6, -0.3, 0.86), bevel=0.03, seg=2)
    lp = rk.table_lamp('dresser_lamp', r.world('right', 0.12, 0.25, 0.82), body='#e9c46a', shade='#f3e6c9', on=night or variant == 'dawn', power=10, lamps=r.lamps)
    rk.basket('diapers', r.world('right', 1.0, 0.25, 0.82), col='#b98a4a', w=0.25, d=0.2, h=0.12, fill=('#fbf8f1', '#fbf8f1'))
    r.shelf('right', 0.6, 1.65, w=0.9, books=4, seed=21)
    for k, c in enumerate(('#b98a5a', '#f2b6c4', '#9fc4e0')):
        G.ball(r.F['right'], 'plush', 0.06, m(c, 0.9), (0.85 + k * 0.1 - 0.2, -0.1, 1.71), seg=10, rings=8)
    r.frame('right', -0.45, 1.6, w=0.3, h=0.36, picture='flowers', seed=71)
    P2.night_light2(r.F['right'], -0.8, 0.32, 0.0, on=night)
    r.switch('right', -1.2, 1.15)
    rk.rug('rug', (0.0, -0.35, 0), w=1.6, d=1.2, kind='braided', cols=('#9fb08a', '#efe2c4', '#c98a5a', '#e9c46a', '#7a8a5a'))
    rk.toys('toys', (0.45, -0.6, 0), 0, which=('bear', 'blocks', 'duck'))
    rk.basket('toy_basket', (1.2, -1.1, 0), col='#b98a4a', fill=('#c4322a', '#e9c46a'))
    cam = ((0.75, -2.55, 1.4), (-0.55, 0.6, 1.0), 24)
    return dict(L=_L(r, cam[0], sun_el=20), cam=cam, focus=(-0.4, 0.4, 0.9), fstop=5.0)


# ============================================================ 10. boy's bedroom
def build_boy_bedroom(variant='day'):
    """mustard upper walls over teal wainscot, single bed with plaid quilt on the left wall, desk under the window,
    rocket + map posters, pennant, trophy shelf, toy chest, model plane hanging, striped rug."""
    night = variant == 'night'
    r = rk.Room('boyroom', W=3.6, D=4.0, H=2.6, WY=1.4, wall=TX.plaster('#d9a548', amount=0.1),
                floor=rk.floor_wood('#a8703e', '#74482a', board=0.13))
    r.window('back', 0.5, 1.55, w=1.0, h=1.05, view='garden', night=night, blinds=False, curtain='#2f4f6f', curtain_kind='stripes', seed=15)
    r.build()
    r.wainscot('#2f5f62', h=0.9, kind='bead')
    r.baseboard(); r.crown()
    bed = P2.bed2('bed', (0, 0, 0), 0, None, w=1.0, L=2.0, wood='#7a4a2a', quilt='#2f4f6f', quilt2='#c4532f', pattern='plaid'); r.place('back', bed, -1.27, 2.02)   # Dec 9: along the left wall, out of the foreground
    desk = P2.desk2('desk', (0, 0, 0), 0, None, w=1.1, wood='#8a5530', colour='#efe4cc', lamp=True, on=night); r.place('back', desk, 0.5, 0.33)
    P2.chair2('desk_chair', r.world('back', 0.5, 0.85, 0), 180, None, cushion='#c4532f')
    r.poster('back', -0.65, 1.6, w=0.4, h=0.56, kind='planet', seed=3)
    r.poster('right', 0.4, 1.6, w=0.48, h=0.36, kind='map', seed=4)
    rk.pennant(r.F['right'], -0.5, 1.95, 'GO!', '#c4322a')
    r.shelf('right', -0.5, 1.55, w=0.8, books=5, seed=31)
    for k, c in enumerate(('#e9c46a', '#c9a45a')):
        G.cyl(r.F['right'], 'trophy', 0.03, 0.12, MT.metal(c, 0.4), (-0.15 + k * 0.1, -0.1, 1.55), r2=0.05, seg=12)
    r.switch('right', 1.2, 1.15); r.outlet('back', -1.2, 0.28)
    r.clock('left', -1.4, 2.0, r=0.12, rim='#2f4f6f', hour=4, minute=0)
    tb = P2.toy_box2('toy_box', (0, 0, 0), 0, None, colour='#c4322a'); r.place('right', tb, 0.9, 0.3)
    rk.toys('toys', (0.65, -0.55, 0), 30, which=('truck', 'ball', 'blocks'))
    rk.rug('rug', (0.2, -0.35, 0), w=1.4, d=1.0, kind='stripes', cols=('#efe4cc', '#2f4f6f', '#c4532f', '#e9c46a'))
    pl = G.root('model_plane', (0.3, -0.3, 2.1))
    G.rod(None, (0.3, -0.3, 2.6), (0.3, -0.3, 2.15), 0.002, m('#efe6d2'), 'string', seg=4)
    G.box(pl, 'fuselage', (0.05, 0.36, 0.05), m('#c4322a', 0.7), (0, 0, 0), bevel=0.02)
    G.box(pl, 'wing', (0.42, 0.08, 0.012), m('#efe4cc', 0.7), (0, 0.03, 0)); G.box(pl, 'tail', (0.14, 0.05, 0.01), m('#efe4cc', 0.7), (0, -0.16, 0.0))
    rk.shoes_pair('sneakers', (-0.45, -0.95, 0), 20, col='#2f6b9a', size=0.75)
    if night:
        P2.night_light2(r.F['left'], -1.3, 0.32, 0.0, on=True)
    cam = ((0.8, -3.1, 1.45), (-0.3, 0.6, 1.0), 22)
    return dict(L=_L(r, cam[0], sun_el=28), cam=cam, focus=(-0.2, 0.3, 0.9), fstop=5.0)


# ============================================================ 11. girl's bedroom
def build_girl_bedroom(variant='day'):
    """peach floral wallpaper, white bed with a pink gingham quilt + string lights above, vanity dresser with an oval
    mirror, dollhouse, bookcase, heart + rainbow posters, round rug, window seat."""
    night = variant == 'night'
    r = rk.Room('girlroom', W=3.6, D=4.0, H=2.6, WY=1.4, wall=TX.wallpaper_motif('#e6a888', '#f6e0c8', '#b8452e', size=0.32, kind='sprig'),
                floor=rk.floor_wood('#b07a46', '#7c4f2c', board=0.12))
    r.window('right', 0.2, 1.5, w=0.95, h=1.1, view='garden', night=night, curtain='#f2b6c4', curtain_kind='solid', seed=16)
    r.build()
    r.wainscot('#efe4cc', h=0.8, kind='panel')
    r.baseboard(); r.crown()
    bed = P2.bed2('bed', (0, 0, 0), 0, None, w=1.0, L=1.95, wood='#efe4cc', quilt='#e07a8a', quilt2='#fbf8f1', pattern='gingham'); r.place('back', bed, -0.85, 1.97)
    P2.string_lights2(r.F['back'], (-1.6, -0.03, 1.85), (-0.1, -0.03, 1.85), n=12, droop=0.1, on=True)
    _nightstand(r, 'back', 0.05, lamp_on=night, power=12, wood_='#efe4cc')
    r.poster('back', 0.75, 1.6, w=0.38, h=0.5, kind='rainbow', seed=5)
    r.poster('left', 0.5, 1.6, w=0.36, h=0.48, kind='heart', seed=6)
    dr = P2.dresser2('vanity', (0, 0, 0), 0, None, colour='#f2ead8', w=0.9); r.place('left', dr, -0.6, 0.27)
    r.mirror('left', -0.6, 1.4, w=0.45, h=0.6, frame='#e9c46a', oval=True)
    rk.vase_flowers('vanity_flowers', r.world('left', -0.85, 0.25, 0.82), vase='#f2b6c4', flowers=('#f6c453', '#e9573f', '#fbf8f1'))
    rk.jar('jewel_box', r.world('left', -0.4, 0.25, 0.82), col='#7a3b52', lid='#e9c46a', h=0.08, r=0.06)
    bc = rk.bookcase('bookcase', w=0.6, h=1.2, shelves=3, seed=12, wood_='#efe4cc'); r.place('right', bc, 1.15, 0.17)
    rk.dollhouse('dollhouse', (1.25, -0.9, 0), -60)
    rk.rug('rug', (0.15, -0.4, 0), w=1.4, d=1.4, kind='braided', cols=('#e8a8a0', '#f6e0c8', '#c4606a', '#e9c46a', '#fbf8f1'))
    rk.floor_cushion('cushion', (0.45, -0.2, 0), 10, col='#e9c46a', s=0.42)
    r.switch('left', 0.95, 1.15); r.outlet('right', -1.2, 0.28)
    r.clock('right', -0.8, 1.95, r=0.12, rim='#e07a8a', hour=10, minute=10)
    cam = ((0.55, -2.5, 1.4), (-0.35, 0.6, 1.05), 24)
    return dict(L=_L(r, cam[0], sun_el=25), cam=cam, focus=(-0.4, 0.3, 0.9), fstop=5.0)


# ============================================================ 12. sibling bunk room
def build_bunk_room(variant='night'):
    """deep blue star wallpaper over cream bead wainscot, bunk bed on the back wall with two quilts, ladder, reading
    lamp clipped on, nightstand, shared dresser with two name pennants, toy shelf, glow stars on the ceiling."""
    night = variant == 'night'
    r = rk.Room('bunk', W=3.6, D=4.0, H=2.7, WY=1.4, wall=TX.wallpaper_motif('#2f4a6e', '#e9c46a', '#e9c46a', size=0.3, kind='star'),
                floor=rk.floor_wood('#a8703e', '#74482a', board=0.13))
    r.window('right', 0.3, 1.5, w=0.9, h=1.1, view='garden', night=night, curtain='#e9c46a', curtain_kind='gingham', seed=17)
    r.build()
    r.wainscot('#efe4cc', h=0.9, kind='bead')
    r.baseboard(); r.crown()
    bb = P2.bunk_bed2('bunk', (0, 0, 0), 0, None, w=0.95, L=2.0, wood='#8a5530', quilts=('#c4532f', '#3f7a46')); r.place('back', bb, -0.55, 2.02)
    _nightstand(r, 'back', 0.75, lamp_on=night, power=12)
    rk.stack_books('ns_books', r.world('back', 0.65, 0.18, 0.565), n=2, seed=8)
    dr = P2.dresser2('dresser', (0, 0, 0), 0, None, colour='#c4532f', w=1.0); r.place('left', dr, -0.3, 0.27)
    rk.pennant(r.F['left'], -0.55, 1.7, 'SAM', '#e9c46a'); rk.pennant(r.F['left'], -0.0, 1.85, 'JO', '#3f7a46')
    rk.standing_frame('dr_frame', r.world('left', -0.6, 0.2, 0.82), rot=90, picture='family', seed=7)
    rk.toys('dr_toys', r.world('left', 0.0, 0.25, 0.82), 90, which=('duck', 'ball'))
    r.shelf('right', -0.85, 1.7, w=0.7, books=6, seed=41)
    r.drawing('right', 1.05, 1.0, seed=44, w=0.2); r.switch('right', -1.3, 1.15)
    rk.stars_ceiling(r.R, -1.6, 1.6, -1.5, 1.2, r.H, n=36, glow=night)
    rk.rug('rug', (0.2, -0.45, 0), w=1.5, d=1.0, kind='stripes', cols=('#e9c46a', '#2f4a6e', '#c4532f', '#efe4cc'))
    rk.toys('floor_toys', (0.45, -0.7, 0), 15, which=('truck', 'blocks'))
    rk.shoes_pair('slippers', (-0.2, -0.3, 0), 10, col='#f2b6c4', size=0.7)
    if night:
        P2.night_light2(r.F['left'], 0.9, 0.32, 0.0, on=True)
    cam = ((0.8, -3.35, 1.45), (-0.3, 0.6, 1.15), 22)   # Dec 9: pulled back so the bunk stops filling the frame
    return dict(L=_L(r, cam[0], sun_el=25), cam=cam, focus=(-0.4, 0.4, 1.0), fstop=5.0)


# ============================================================ 13. teen bedroom
def build_teen_bedroom(variant='night'):
    """deep forest-green walls, desk with laptop + lamp along the right wall, cork board, posters, string lights, bed
    with a dark quilt and hoodie, guitar, plants on a wall shelf, laundry on the chair."""
    night = variant == 'night'
    r = rk.Room('teen', W=3.6, D=4.0, H=2.6, WY=1.4, wall=TX.plaster('#3f5a46', amount=0.12),
                floor=rk.floor_wood('#9a643a', '#6e4426', board=0.13))
    r.window('back', 0.6, 1.55, w=0.9, h=1.0, view='garden', night=night, blinds=True, seed=18)
    r.build()
    r.baseboard(colour='#e9dcc0'); r.crown(colour='#e9dcc0')
    bed = P2.bed2('bed', (0, 0, 0), 0, None, w=1.1, L=2.0, wood='#3a2418', quilt='#2a3550', quilt2='#c9a45a', pattern='plain'); r.place('left', bed, -0.5, 2.02)
    G.box(None, 'hoodie', (0.4, 0.3, 0.06), MT.weave('#c4532f', 160.0), r.world('left', -0.2, 1.3, 0.62), rot=(0, 0, 0.4), bevel=0.03)
    P2.string_lights2(r.F['back'], (-1.6, -0.03, 2.25), (1.6, -0.03, 2.25), n=18, droop=0.12, on=True)
    r.poster('back', -0.55, 1.6, w=0.42, h=0.58, kind='band', seed=8); r.poster('back', -1.15, 1.7, w=0.32, h=0.44, kind='sport', seed=9)
    desk = P2.desk2('desk', (0, 0, 0), 0, None, w=1.2, wood='#3a2418', colour='#2b2522', lamp=True, on=night); r.place('right', desk, 0.1, 0.33)
    P3.laptop('laptop', r.world('right', -0.05, 0.35, 0.745), 90 + 180 - 180 - 90, None, screen='#9cc7e6' if not night else '#cfe4f6')
    lap = [o for o in bpy.data.objects if o.name.startswith('laptop')][0]; lap.rotation_euler.z = math.radians(-90)
    P.mug('desk_mug', r.world('right', 0.35, 0.25, 0.745), 0, None, col='#e9c46a')
    r.board('right', 0.1, 1.55, w=0.9, h=0.55, kind='cork', notes=10, seed=3)
    P2.chair2('desk_chair', r.world('right', 0.05, 0.85, 0), -90, None, cushion='#2a3550')
    G.box(None, 'jeans', (0.22, 0.35, 0.05), MT.denim('#3f5a86'), r.world('right', 0.05, 0.85, 0.5) + Vector((0, 0, 0.02)), bevel=0.02)
    r.shelf('right', 1.2, 1.75, w=0.6, books=3, seed=51)
    rk.plant('shelf_plant', r.world('right', 1.35, 0.1, 1.75), size=0.45, pot='#c4532f', seed=9)
    rk.guitar('guitar', r.world('back', 1.35, 0.18, 0.0), rot=-15, col='#b8452e')
    rk.rug('rug', (0.15, -0.5, 0), w=1.4, d=1.0, kind='diamond', cols=('#2a3550', '#c9a45a', '#7a3a2a', '#1f2a3a'))
    rk.shoes_pair('kicks', (-0.3, -0.9, 0), 30, col='#f2efe8', size=0.9)
    if night:
        G.point_light(None, 'desk_glow', tuple(r.world('right', 0.45, 0.35, 1.15)), 28, (1.0, 0.7, 0.42), 0.06)
        G.area_light(None, 'laptop_glow', tuple(r.world('right', -0.05, 0.6, 0.95)), 6, 0.3, (0.7, 0.8, 1.0), rot=(math.radians(90), 0, math.radians(90)))
        G.point_light(None, 'string_glow', (0, r.WY - 0.3, 2.1), 14, (1.0, 0.72, 0.5), 0.5)
    r.switch('right', -1.3, 1.15); r.outlet('back', -1.3, 0.28)
    cam = ((-0.85, -2.35, 1.45), (0.75, 0.35, 1.0), 24)
    return dict(L=_L(r, cam[0], sun_el=24), cam=cam, focus=(0.2, 0.3, 0.9), fstop=5.0)


# ============================================================ 14. parents' bedroom
def build_parents_bedroom(variant='night'):
    """warm rose-terracotta wallpaper, double bed centred on the back wall under a framed print, two nightstands with
    lamps, blind window on the left, wardrobe, armchair with a folded blanket, wedding photo, mirror."""
    night = variant == 'night'
    r = rk.Room('parents', W=4.2, D=4.2, H=2.7, WY=1.4, wall=TX.wallpaper_motif('#b8664e', '#e9c09a', '#7a3a2a', size=0.4, kind='dot'),
                floor=rk.floor_wood('#9a643a', '#6e4426', board=0.13))
    r.window('left', -0.2, 1.5, w=1.0, h=1.15, view='dawn' if variant == 'dawn' else 'garden', night=night, blinds=True, curtain='#efe4cc', curtain_kind='solid', seed=19)
    r.build()
    r.wainscot('#efe4cc', h=0.85, kind='panel', walls=('back',))
    r.baseboard(); r.crown()
    bed = P2.bed2('bed', (0, 0, 0), 0, None, w=1.6, L=2.05, wood='#5a361e', quilt='#2f5f62', quilt2='#e9c46a', pattern='plaid', kid=False); r.place('back', bed, 0.0, 2.07)
    r.frame('back', 0.0, 1.85, w=0.8, h=0.5, picture='landscape', seed=81)
    for u in (-1.12, 1.12):
        _nightstand(r, 'back', u, lamp_on=night or variant == 'dawn', power=14, wood_='#5a361e')
    rk.stack_books('ns_books', r.world('back', 1.2, 0.18, 0.565), n=3, seed=4)
    P.mug('ns_mug', r.world('back', -1.2, 0.15, 0.565), 0, None, col='#2f5f62')
    wd = P2.wardrobe2('wardrobe', (0, 0, 0), 0, None, w=1.0, colour='#e9dcc0'); r.place('right', wd, 0.9, 0.31)
    r.mirror('right', -0.35, 1.45, w=0.5, h=0.9, frame='#b08a4a')
    ac = P2.armchair2('armchair', (0, 0, 0), 0, None, colour='#c9952e'); r.place('right', ac, -1.25, 0.6, rot=25)
    rk.throw_blanket('ac_throw', r.world('right', -1.25, 0.55, 0.6), rot=-65, col='#efe4cc', w=0.45, d=0.5)
    rk.standing_frame('wedding', r.world('back', -1.05, 0.2, 0.565), picture='family', seed=88)
    r.frame('left', 0.9, 1.6, w=0.34, h=0.44, picture='family', seed=82, moulding='#2b2522')
    r.switch('left', 1.2, 1.15); r.outlet('back', 0.75, 0.28)
    rk.rug('rug', (0.0, -0.95, 0), w=2.0, d=1.2, kind='diamond', cols=('#7a3a2a', '#e9c09a', '#2f5f62', '#4a2a22'))
    rk.shoes_pair('slippers', (0.65, -0.75, 0), -20, col='#7a3b52', size=0.85)
    cam = ((0.45, -2.75, 1.4), (-0.05, 0.6, 1.0), 24)
    return dict(L=_L(r, cam[0], sun_el=14), cam=cam, focus=(0.0, 0.0, 0.8), fstop=5.0)


# ============================================================ 15. grandma's bedroom
def build_grandma_bedroom(variant='day'):
    """rose sprig wallpaper over mint wainscot, high wooden bed with a patchwork quilt and lace pillows, doily on the
    nightstand with a radio and photo, vanity with an oval mirror, rocking chair with knitting, lace curtains."""
    night = variant == 'night'
    r = rk.Room('gma_bed', W=3.8, D=4.0, H=2.7, WY=1.4, wall=TX.wallpaper_motif('#e8c9a8', '#c4606a', '#5f7a4a', size=0.3, kind='sprig'),
                floor=rk.floor_wood('#8a5a34', '#5e3a20', board=0.11))
    r.window('back', 0.85, 1.5, w=0.9, h=1.15, view='garden', night=night, curtain='#f6f0e4', curtain_kind='solid', seed=20)
    r.build()
    r.wainscot('#9fc0a8', h=0.85, kind='panel')
    r.baseboard(colour='#efe4cc'); r.crown()
    bed = P2.bed2('bed', (0, 0, 0), 0, None, w=1.35, L=2.0, wood='#6a3c20', quilt='#c4606a', quilt2='#e9c46a', pattern='gingham', kid=False); r.place('back', bed, -0.6, 2.02)
    r.frame('back', -0.6, 1.75, w=0.5, h=0.36, picture='flowers', seed=91, moulding='#b08a4a')
    ns = _nightstand(r, 'back', 0.35, lamp_on=night, power=12, wood_='#6a3c20')
    G.cyl(None, 'doily', 0.19, 0.003, m('#fbf8f1', 0.9), r.world('back', 0.35, 0.22, 0.566), seg=24)
    rk.radio('radio', r.world('back', 0.28, 0.2, 0.57), col='#7a3a2a')
    rk.standing_frame('photo', r.world('back', 0.5, 0.15, 0.57), picture='family', seed=92)
    dr = P2.dresser2('vanity', (0, 0, 0), 0, None, colour='#6a3c20', w=1.0); r.place('right', dr, 0.4, 0.27)
    r.mirror('right', 0.4, 1.45, w=0.5, h=0.65, frame='#b08a4a', oval=True)
    rk.vase_flowers('vanity_flowers', r.world('right', 0.1, 0.2, 0.82), vase='#9fc0a8')
    rk.jar('powder', r.world('right', 0.7, 0.22, 0.82), col='#f2b6c4', lid='#b08a4a', h=0.07, r=0.05)
    rk.candle('vanity_candle', r.world('right', 0.8, 0.12, 0.82), lit=night)
    rock = rk.rocker2('rocker', wood_='#6a3c20', cushion='#9fc0a8'); r.place('right', rock, -0.9, 0.55, rot=-20)
    rk.basket('knitting', r.world('right', -0.45, 0.4, 0), col='#b98a4a', w=0.3, d=0.22, h=0.16, fill=('#c4606a', '#e9c46a', '#3f6b9a'))
    r.gallery('left', 0.3, 1.6, seed=3, n=3, pictures=('family', 'family', 'landscape'), moulding='#b08a4a')
    r.clock('left', -0.9, 1.95, r=0.13, rim='#b08a4a', hour=11, minute=0)
    r.switch('left', 1.2, 1.15)
    rk.rug('rug', (0.0, -0.55, 0), w=1.6, d=1.1, kind='braided', cols=('#9fc0a8', '#e8c9a8', '#c4606a', '#b98a5a', '#efe4cc'))
    rk.shoes_pair('slippers', (0.2, -0.5, 0), 5, col='#c4606a', size=0.8)
    cam = ((0.45, -2.6, 1.4), (-0.2, 0.6, 1.0), 24)
    return dict(L=_L(r, cam[0], sun_el=22), cam=cam, focus=(-0.2, 0.2, 0.9), fstop=5.0)


# ============================================================ 16. kid's bedroom at night (night light)
def build_kid_night(variant='night'):
    """small room lit by a moon night light and the hall light through the door left ajar: navy walls with a cloud
    border, bed with a plush bear, moon window, books on the floor, glow stars."""
    night = variant == 'night'
    r = rk.Room('kidnight', W=3.4, D=3.8, H=2.5, WY=1.3, wall=TX.plaster('#3a4e72', amount=0.1),
                floor=rk.floor_wood('#9a643a', '#6e4426', board=0.13))
    r.window('back', -0.6, 1.5, w=0.85, h=1.0, view='dawn' if variant == 'dawn' else 'garden', night=night, curtain='#e9c46a', curtain_kind='solid', seed=22)
    r.door('right', -0.3, w=0.82, h=2.0, open_deg=35, colour='#efe4cc', night=True, beyond_col='#e9c88e')
    r.build()
    r.border(TX.wallpaper_motif('#efe4cc', '#9fb8d8', '#efe4cc', size=0.2, kind='dot', name='cloud_border'), 1.95, h=0.14)
    r.baseboard(colour='#efe4cc'); r.crown(colour='#efe4cc')
    bed = P2.bed2('bed', (0, 0, 0), 0, None, w=0.95, L=1.9, wood='#efe4cc', quilt='#e9c46a', quilt2='#3a4e72', pattern='gingham'); r.place('left', bed, -0.1, 1.92)
    G.ball(None, 'bear_head', 0.08, m('#b98a5a', 0.9), r.world('left', 0.55, 0.55, 0.72), seg=12, rings=8)
    G.ball(None, 'bear_body', 0.1, m('#b98a5a', 0.9), r.world('left', 0.55, 0.55, 0.62), seg=12, rings=8)
    # moon night light on the back wall (the main light)
    nl = r.F['back']
    G.ball(nl, 'moon_lamp', 0.13, MT.emission('#ffe2a0', 5.0 if night else 0.6), (0.65, -0.12, 0.45), scale=(1, 0.5, 1), seg=20, rings=10)
    G.box(nl, 'moon_shelf', (0.4, 0.22, 0.03), wood('#8a5530'), (0.65, -0.11, 0.3), bevel=0.003)
    if night:
        G.point_light(nl, 'moon_lamp_light', (0.65, -0.3, 0.5), 18, (1.0, 0.75, 0.42), 0.08)
        r.lamps.append(r.world('back', 0.65, 0.3, 0.5))
    rk.stack_books('floor_books', (0.2, -0.45, 0), n=3, seed=5); rk.stack_books('floor_books2', (0.45, -0.2, 0), 40, n=2, seed=6)
    r.poster('back', 0.55, 1.5, w=0.36, h=0.48, kind='planet', seed=11)
    r.drawing('left', 0.9, 1.5, seed=61, w=0.2)
    r.shelf('back', -0.6, 2.15, w=0.7, books=5, seed=61)
    rk.stars_ceiling(r.R, -1.5, 1.5, -1.3, 1.1, r.H, n=30, seed=7, glow=night)
    rk.rug('rug', (0.2, -0.3, 0), w=1.2, d=0.9, kind='braided', cols=('#3a4e72', '#e9c46a', '#9fb8d8', '#efe4cc', '#5a6e92'))
    rk.toys('toys', (0.6, -0.7, 0), -20, which=('bear', 'blocks'))
    r.switch('right', 0.4, 1.1)
    cam = ((0.2, -2.35, 1.3), (-0.2, 0.6, 1.0), 24)
    return dict(L=_L(r, cam[0], sun_el=10, fill_k=0.6), cam=cam, focus=(0.0, 0.3, 0.8), fstop=5.0)
