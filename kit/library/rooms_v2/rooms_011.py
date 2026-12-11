"""Video 011: one kid's bedroom at night that grows up with the child (own layout, Dec 11 2026).
build_grow_bedroom('age5' | 'age7' | 'age10' | 'age14' | 'age18'). Same walls, bed, window, closet and door every time;
toys, posters, books and the bed cover change. Back wall, left to right: bed under the window, curtains down to the floor
(room to stand beside the right one), door (swings into the room), closet (real doors that open) with a wall shelf above it.
spec['bed']: x, w, L, top (mattress z), foot_y, head_y, gap (clear height under the bed). The bed has NO cover while a child
sleeps in it (ages 5-14): drape one with bedtime.drape_blanket. Age 18 = bed made, shelves empty, one box.
Moving parts: object 'door_hinge' (rotation z), 'closet_hinge_l' / 'closet_hinge_r' (rotation z)."""
import math, random
import bpy
import rk
from rk import m, wood
import geo as G, mats as MT, tex2 as TX, props2 as P2
import bedtime as BT

W, D, H, WY = 3.6, 4.6, 2.55, 1.6
BED = dict(x=-1.3, w=0.9, L=1.8, lift=0.18, foot_y=-0.44)
BED.update(top=0.52 + BED['lift'], head_y=BED['foot_y'] + BED['L'], gap=0.16 + BED['lift'])
LAMP_W, MOON_W = 40.0, 9.0                                     # bedside lamp is the key light; the moon is a cool rim
QUILT = {5: ('#e9c46a', '#f4efe4'), 7: ('#e08a4a', '#f4efe4'), 10: ('#4f7fa8', '#e9dcc2'), 14: ('#5a5f6e', '#8a8f9a'),
         18: ('#8fa08a', '#efe6d2')}
CURTAIN = {5: '#d9a441', 7: '#d9a441', 10: '#c46a3a', 14: '#5a5f6e', 18: '#5a5f6e'}


def _closet(name, w=0.66, h=1.72, d=0.56, col='#efe6d2', clothes=True):
    """wardrobe2's look with real hinged doors and clothes on a rail inside"""
    R = G.root(name); body = MT.matte(col, 0.8); brass = MT.metal('#c9a45a', 0.35); dark = MT.matte('#8a7a62', 0.85)
    for sx in (-1, 1):
        G.box(R, 'closet_side', (0.025, d, h - 0.1), body, (sx * (w / 2 - 0.0125), 0, (h - 0.1) / 2 + 0.1), bevel=0.003)
    G.box(R, 'closet_back', (w - 0.05, 0.02, h - 0.1), dark, (0, d / 2 - 0.01, (h - 0.1) / 2 + 0.1))
    G.box(R, 'closet_floor', (w, d, 0.1), body, (0, 0.005, 0.05)); G.box(R, 'closet_top', (w, d, 0.03), body, (0, 0, h - 0.015))
    G.box(R, 'closet_crown', (w + 0.06, d + 0.06, 0.05), body, (0, -0.01, h + 0.025), bevel=0.008, seg=3)
    G.rod(R, (-w / 2 + 0.02, 0, h - 0.2), (w / 2 - 0.02, 0, h - 0.2), 0.011, brass, 'closet_rail')
    if clothes:
        rnd = random.Random(3)
        for k, c in enumerate(('#c4532f', '#e9c46a', '#3f6b9a', '#9fb08a', '#7a3b52', '#efe4cc')):
            G.box(R, 'closet_shirt', (0.05, 0.36, 0.5 + rnd.uniform(-0.06, 0.1)), m(c, 0.9),
                  (-w / 2 + 0.12 + k * (w - 0.24) / 5, 0.02, h - 0.52), bevel=0.018, seg=2)
    for s, sx in (('l', -1), ('r', 1)):
        hg = G.root('closet_hinge_' + s); rk.parent_to(hg, R, (sx * w / 2, -d / 2, 0), 0)
        P2._door_panel(hg, -sx * w / 4, 0.1 + (h - 0.1) / 2, w / 2, h - 0.12, 0.0, body, body)
        P2._handle(hg, -sx * (w / 2 - 0.045), -0.03, 1.05, brass, vertical=True, L=0.15)
    return R


def _shelf_things(F, u, z, w, age, top):
    """what stands on the closet top (top=True) and on the wall shelf above it: tells the age. 18 = nothing left"""
    if age == 18:
        return
    rnd = random.Random(40 + age + top)
    cols = {5: ('#c4322a', '#e9c46a', '#3f7a46', '#2f6b9a', '#f2b6c4'), 7: ('#c4322a', '#e9c46a', '#3f7a46', '#2f6b9a', '#e08a4a'),
            10: ('#2f6b9a', '#c4532f', '#3f7a46', '#e9c46a', '#2b3550'), 14: ('#2b2b30', '#5a5f6e', '#7a3b34', '#2f4f55', '#b9a27a')}[age]
    y = -0.3 if top else -0.12

    def books(x, x1):
        while x < x1 - 0.02:
            t = rnd.uniform(0.02, 0.036); hh = rnd.uniform(0.14, 0.19)
            G.box(F, 'shelf_book', (t - 0.002, 0.15, hh), m(rnd.choice(cols), 0.85), (u + x + t / 2, y, z + hh / 2), bevel=0.002)
            x += t
    h = w / 2
    if top:
        if age <= 7:
            bn = BT.bunny3('closet_bunny', s=0.95); rk.parent_to(bn, F, (u + 0.14, y - 0.06, z), 12)
            G.box(F, 'toy_bin', (0.26, 0.24, 0.16), m('#e9dcc2', 0.9), (u - 0.12, y, z + 0.08), bevel=0.012)
        elif age == 10:
            G.ball(F, 'globe', 0.085, m('#4f86b0', 0.7), (u + 0.15, y, z + 0.14), seg=20, rings=14)
            G.cyl(F, 'globe_foot', 0.05, 0.04, m('#6a4024'), (u + 0.15, y, z), seg=14); books(-h + 0.04, 0.0)
        else:
            G.box(F, 'speaker', (0.15, 0.15, 0.22), m('#2b2b30', 0.8), (u + 0.14, y, z + 0.11), bevel=0.01); books(-h + 0.04, 0.02)
        return
    if age <= 7:
        books(0.04, h - 0.04)
        for k, c in enumerate(('#c4322a', '#e9c46a', '#2f6b9a')):
            G.box(F, 'block', (0.07, 0.07, 0.07), m(c, 0.85), (u - 0.2 + 0.076 * (k % 2) + 0.038 * (k // 2), y, z + 0.035 + 0.071 * (k // 2)), bevel=0.006)
    elif age == 10:
        books(-h + 0.04, 0.06); G.ball(F, 'ball', 0.07, m('#e9e2d0', 0.8), (u + 0.17, y, z + 0.07), seg=18, rings=12)
    else:
        books(-h + 0.04, 0.02); G.cyl(F, 'trophy', 0.035, 0.12, m('#c9a45a', 0.6), (u + 0.13, y, z), r2=0.055, seg=16)


def _door_poster(x, z, kind, w, h, seed):
    """a poster on the door slab itself (it swings with the door)"""
    im = MT.image_mat('doorposter_%s_%d' % (kind, seed), rk.poster_image(kind, seed), 192, 264)
    G.plane(bpy.data.objects['door_hinge'], 'door_poster', w, h, im, (-x, -0.036, z))


def build_grow_bedroom(variant='age5'):
    age = int(variant.replace('age', ''))
    r = rk.Room('growroom', W=W, D=D, H=H, WY=WY, wall=TX.plaster('#4f7480', amount=0.08), floor=rk.floor_wood('#a8703f', '#74492a', board=0.12))
    r.window('back', -1.14, 1.62, w=0.72, h=1.0, view='garden', night=True, seed=33)
    r.door('back', -0.07, w=0.7, h=2.0, open_deg=14, hinge=1, colour='#efe4cc', night=True, beyond_col='#e9c88e')
    r.build()
    r.curtains('back', -1.12, 2.3, 1.24, 2.24, CURTAIN[age], 'solid')
    for o in list(r.F['back'].children):                           # no tiebacks: long straight panels she can move with a hand
        if o.name.startswith('tieback'):
            bpy.data.objects.remove(o, do_unlink=True)
    r.baseboard(colour='#efe4cc'); r.crown(colour='#efe4cc')
    # ---- bed, raised so the dark gap under it reads from the camera
    b = BED; q1, q2 = QUILT[age]
    bed = P2.bed2('bed', (b['x'], b['foot_y'], b['lift']), 0, None, w=b['w'], L=b['L'], wood='#8a5530', quilt=q1, quilt2=q2,
                  pattern='gingham' if age < 14 else 'weave')
    for sx in (-1, 1):
        for y in (0.0, b['L']):
            G.box(bed, 'bed_leg', (0.07, 0.07, b['lift']), wood('#8a5530'), (sx * (b['w'] / 2 + 0.035), y, -b['lift'] / 2), bevel=0.004)
    if age != 18:
        for o in list(bed.children):
            if o.name.startswith('quilt'):
                bpy.data.objects.remove(o, do_unlink=True)
    r.place('back', _closet('closet', clothes=age != 18), 0.76, 0.3)
    G.box(r.F['back'], 'wall_shelf', (0.66, 0.24, 0.025), wood('#8a5a34'), (0.76, -0.12, 2.06), bevel=0.003)
    for sx in (-1, 1):
        G.box(r.F['back'], 'shelf_bracket', (0.02, 0.18, 0.1), wood('#6e4426'), (0.76 + sx * 0.24, -0.1, 2.0), bevel=0.003)
    _shelf_things(r.F['back'], 0.76, 1.772, 0.66, age, True); _shelf_things(r.F['back'], 0.76, 2.073, 0.66, age, False)
    # ---- what changes with the years
    if age <= 7:
        r.border(TX.wallpaper_motif('#efe4cc', '#e9c46a', '#c46a3a', size=0.2, kind='dot', name='grow_border'), 2.3, h=0.13)
        rk.stars_ceiling(r.R, -1.6, 1.6, -1.3, 1.5, r.H, n=34, seed=7, glow=True)
    if age <= 10:
        rk.rug('rug', (0.35, -0.2, 0), w=1.5, d=1.1, kind='braided', cols=('#c46a3a', '#e9c46a', '#efe4cc', '#4f7480', '#e08a4a'))
    if age == 5:
        _door_poster(0.36, 1.3, 'heart', 0.2, 0.26, 3)
        BT.bunny3('floor_bunny', (0.55, 0.75, 0), -10); rk.toys('toys', (0.36, 0.62, 0), -15, which=('blocks', 'truck'))
    elif age == 7:
        _door_poster(0.36, 1.35, 'rainbow', 0.24, 0.32, 2)
        rk.toys('toys', (0.45, 0.3, 0), -15, which=('truck', 'ball')); rk.stack_books('floor_books', (0.6, 0.75, 0), n=3, seed=5)
    elif age == 10:
        _door_poster(0.36, 1.4, 'planet', 0.36, 0.48, 11)
        rk.stack_books('floor_books', (0.55, 0.6, 0), n=4, seed=5)
        G.ball(None, 'football', 0.1, m('#e9e2d0', 0.8), (0.7, 0.3, 0.1), seg=20, rings=14)
    elif age == 14:
        _door_poster(0.36, 1.4, 'band', 0.4, 0.54, 5)
        rk.rug('rug', (0.35, -0.2, 0), w=1.5, d=1.1, kind='braided', cols=('#3a4048', '#5a5f6e', '#8a8f9a', '#4f7480', '#2b2b30'))
        rk.shoes_pair('sneakers', (0.5, 0.4, 0), 25, col='#e9e2d0')
        G.box(None, 'backpack', (0.3, 0.18, 0.38), m('#7a3b34', 0.9), (0.8, 0.78, 0.19), rot=(math.radians(-8), 0, 0.2), bevel=0.05, seg=3)
    else:
        G.box(bpy.data.objects['door_hinge'], 'poster_ghost', (0.4, 0.002, 0.54), m('#f7efdc', 0.8), (-0.36, -0.036, 1.4))   # paler: a poster hung here
        rk.cardboard_box('moving_box', (0.6, 0.55, 0), 14, label='MY ROOM')
    # ---- light: moon from the window side, hall light through the door, a warm moon lamp on the closet
    # Liyams (Dec 11): the room dark, one warm bedside lamp is the light; the moon only rims it
    nl = r.F['back']
    if age != 18:
        G.ball(nl, 'moon_lamp', 0.085, MT.emission('#ffe2a0', 1.6), (0.55, -0.42, 1.86), seg=20, rings=12)
        G.point_light(nl, 'moon_lamp_light', (0.49, -0.72, 1.95), 1, (1.0, 0.75, 0.42), 0.08)
    P2.nightstand2('nightstand', (-0.58, 1.18, 0), 0, None, wood='#8a5530', lamp=True, on=age != 18, power=LAMP_W)
    r.lamps.append((-0.5, 1.23, 0.8))
    G.area_light(None, 'moon_key', (-0.5, -1.9, 2.1), MOON_W, 1.0, (0.55, 0.70, 1.0), rot=(math.radians(48), 0, math.radians(8)))
    cam = ((0.42, -1.85, 0.72), (-0.15, 0.6, 0.79), 25)
    return dict(L=dict(c=(0, WY - D / 2, 1.2), size=(W, D, H), cam=cam[0], window=r.window_info, lamps=r.lamps, fill_k=0.35, window_w=22,
                       fill_col=(0.62, 0.74, 1.0), exposure=-1.45), cam=cam, focus=(-0.4, 0.4, 0.8), fstop=8.0, bed=dict(BED))
