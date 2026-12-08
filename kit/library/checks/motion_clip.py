"""Render one motion test clip into a shared batch folder.
blender -b --factory-startup -P checks/motion_clip.py -- CLIP OFFSET [STEP]
Frames land in out/motions/f_{OFFSET+i}.png (so all clips of a batch make one MP4 with tools/make_preview.py).
CLIP: idle, look_turn, walk, hand_in_hand, talk  (batch A) | reach, sit, lean, carry, hug, asleep (B) |
      kneel, wave, point, jump, turn, cry, laugh (C)"""
import sys, os, math, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:]
CLIP, OFF = a[0], int(a[1]); STEP = int(a[2]) if len(a) > 2 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, sets as ST, people as PP, pose as PO, motions as MO, faces as F, props as PR

RU.setup(samples=int(os.environ.get('SAMPLES', '12')), w=540, h=960)
bpy.context.scene.render.resolution_percentage = int(os.environ.get('MRES', '50'))
sc = bpy.context.scene
NF = 60


def dad(loc=(0, 0, 0), yaw=0, name='dad'):
    p = PP.build_person(name, 'man', 'short', 'tartan_shirt', colors=dict(bottom='#3d5578'), beard='hair', loc=loc, yaw_deg=yaw)
    PO.relax(p); return p


def mom(loc=(0, 0, 0), yaw=0):
    p = PP.build_person('mom', 'woman', 'bob', 'turtleneck', colors=dict(top='#e3c16f', bottom='#4d5d73'), hair_col='#6b3f26', loc=loc, yaw_deg=yaw)
    PO.relax(p); return p


def kid(loc=(0, 0, 0), yaw=0):
    p = PP.build_person('sister', 'kid', 'pigtails', 'tshirt', colors=dict(top='#d9453a', print='star', print_col='#fbf6ea', bottom='#4d6fa8'),
                        hair_col='#5a3220', freckles=True, loc=loc, yaw_deg=yaw)
    PO.relax(p); return p


def baby(loc=(0, 0, 0)):
    p = PP.build_person('baby', 'baby', 'baby', 'swaddle', colors=dict(pj1='#fbf3e6', pj2='#f2b8b0'), hair_col='#b07a4a', loc=loc, expr='asleep')
    return p


cam = None
if CLIP == 'carry':
    st = ST.build('hallway', 'night')
elif CLIP in ('stir', 'laptop'):
    st = ST.build('kitchen', 'golden_hour')
elif CLIP in ('tuck', 'kiss', 'asleep'):
    st = ST.build('kid_bedroom', 'night')
elif CLIP in ('idle', 'look_turn', 'talk', 'walk', 'walkside', 'walkfront', 'hand_in_hand', 'wave', 'point', 'jump', 'turn', 'cry', 'laugh', 'kneel', 'hug', 'reach',
              'pat', 'photo', 'pickup', 'controller', 'drink', 'crouch', 'crawl', 'run', 'crossleg', 'rock', 'give', 'highfive', 'shrug', 'clap', 'stretch', 'peek', 'cart', 'door', 'climb', 'liefloor', 'toss', 'piggy', 'swing',
              'phone', 'eat', 'read', 'brush', 'boxcarry', 'catch', 'dance', 'cheer', 'facepalm', 'think', 'sneak', 'slip'):
    st = ST.build('living_room', 'golden_hour')
else:
    st = ST.build('nursery', 'night')
CAM = st['cam']

if CLIP == 'idle':
    m = mom((0, 0.3, 0)); MO.idle(m, 1, NF); MO.expr(m, 1, 'soft')
    cam = ((0.25, -1.6, 1.2), (0, 0.3, 1.0), 35)
elif CLIP == 'look_turn':
    d = dad((0, 0.3, 0)); MO.idle(d, 1, NF, head=False)
    MO.look_at(d, 4, (-2.0, 0.6, 1.2), dur=10, hold=10)
    MO.look_at(d, 26, (2.0, 0.0, 1.4), dur=10)
    MO.expr(d, 26, 'surprised'); MO.expr(d, 34, 'smile')
    MO.turn_to(d, 40, 40, dur=16)
    cam = ((0.25, -1.9, 1.25), (0, 0.3, 1.05), 35)
elif CLIP == 'walk':
    NF = 72
    d = dad((-1.6, 0.2, 0), yaw=-90); MO.walk(d, 1, NF - 8, [(-1.6, 0.2), (1.4, 0.2)]); MO.expr(d, 1, 'soft')
    MO.install_face_handler()
    cam = ((0.0, -2.7, 0.95), (0, 0.3, 0.9), 30)
elif CLIP == 'walkside':      # close side check of the gait
    NF = 72
    d = dad((-1.3, 0.2, 0), yaw=-90); MO.walk(d, 1, NF - 4, [(-1.3, 0.2), (1.5, 0.2)]); MO.expr(d, 1, 'soft')
    cam = ((0.1, -3.4, 0.95), (0.1, 0.2, 0.85), 32)
elif CLIP == 'walkfront':
    NF = 72
    d = dad((0.0, 0.9, 0), yaw=0); MO.walk(d, 1, NF - 4, [(0.0, 0.9), (0.0, -0.7)]); MO.expr(d, 1, 'soft')
    cam = ((0.25, -3.2, 1.2), (0.0, 0.0, 0.95), 32)
elif CLIP == 'hand_in_hand':
    NF = 72
    d = dad((-0.5, 1.2, 0)); k = kid((0.0, 1.2, 0))
    MO.walk_hand_in_hand(d, k, 1, NF - 8, [(-0.25, 1.3), (-0.25, -0.6)], side='r')
    MO.expr(d, 1, 'soft'); MO.expr(k, 1, 'smile'); MO.look_at(k, 30, (-0.7, 0, 1.5), dur=10)
    cam = ((0.6, -2.9, 1.0), (-0.1, 0.3, 0.75), 32)
elif CLIP == 'talk':
    m = mom((0, 0.3, 0)); MO.idle(m, 1, NF, head=False); MO.talk(m, 4, NF - 8, seed=2, end='smile', hands=True)
    cam = ((0.15, -1.3, 1.3), (0, 0.3, 1.2), 40)
elif CLIP == 'reach':
    d = dad((0.1, 0.2, 0)); MO.idle(d, 1, NF, head=False)
    import geo as _G, mats as _M; _G.box(_G.root('stand'), 'side_table', (0.34, 0.34, 0.72), _M.wood('#8a5a34', '#a8743f'), (0.42, -0.1, 0.36), bevel=0.01)
    mg = PR.mug('mug_t', (0.31, -0.1, 0.72), 0)
    MO.pick_up(d, 'l', mg, 12, (0.2, -0.08, 1.05), dur=16, carry=16, release=False)
    cam = ((-0.5, -2.0, 1.25), (0.15, 0.0, 0.95), 35)
elif CLIP == 'kneel':
    d = dad((0, 0.2, 0)); MO.kneel(d, 6, 18, down=True); MO.kneel(d, 40, 16, down=False); MO.expr(d, 1, 'soft')
    cam = ((1.9, -1.5, 1.0), (0, 0.2, 0.7), 32)
elif CLIP == 'wave':
    k = kid((0, 0.3, 0)); MO.idle(k, 1, NF, head=False); MO.wave(k, 6, 46, side='r')
    cam = ((0.2, -1.8, 0.9), (0, 0.3, 0.7), 35)
elif CLIP == 'point':
    k = kid((0, 0.3, 0)); MO.idle(k, 1, NF, head=False); MO.point(k, 8, (-1.6, -0.9, 1.9)); MO.expr(k, 8, 'surprised')
    cam = ((0.2, -1.8, 0.9), (0, 0.3, 0.7), 35)
elif CLIP == 'jump':
    k = kid((0, 0.3, 0)); MO.jump(k, 10)
    cam = ((0.2, -2.0, 0.9), (0, 0.3, 0.75), 35)
elif CLIP == 'turn':
    d = dad((0, 0.3, 0)); MO.idle(d, 1, NF, head=False); MO.turn_around(d, 10, 20); MO.turn_around(d, 38, 18)
    cam = ((0.25, -2.2, 1.2), (0, 0.3, 1.0), 33)
elif CLIP == 'cry':
    k = kid((0, 0.3, 0)); MO.cry_shake(k, 4, NF)
    cam = ((0.15, -1.3, 0.95), (0, 0.3, 0.85), 40)
elif CLIP == 'laugh':
    m = mom((0, 0.3, 0)); MO.idle(m, 1, NF, head=False); MO.laugh_bounce(m, 6, NF - 6)
    cam = ((0.15, -1.4, 1.3), (0, 0.3, 1.2), 40)
elif CLIP == 'sit':
    fw_ = MO._fwd(-25); d = dad((1.35 + fw_.x * 0.5, 0.9 + fw_.y * 0.5, 0), yaw=-25)   # rocker faces yaw -25: stand in front, back to the seat
    MO.sit_chair(d, 6, (1.35 + fw_.x * 0.03, 0.9 + fw_.y * 0.03, 0.53), yaw=-25, dur=20); MO.expr(d, 1, 'soft')
    cam = ((0.4, -2.0, 1.1), (0.9, 0.7, 0.8), 32)
elif CLIP == 'lean':
    d = dad((-1.0, 0.62, 0), yaw=180); MO.lean_over(d, 6, amount=1.2, dur=16, hold=26); MO.expr(d, 12, 'soft')
    cam = ((0.5, -1.6, 1.4), (-0.9, 0.9, 0.9), 30)
elif CLIP == 'carry':   # matches tinyplanetlab 'The last time your dad carried you' (hallway, night, walking to camera)
    d = dad((0.0, 2.3, 0), yaw=0); k = kid((0.0, 1.8, 0))
    MO.walk(d, 1, NF, [(0.0, 2.3), (0.0, 0.2)], arms=0.0)
    MO.carry(d, k, 1, NF)
    MO.blinks(d, 1, NF, 4, every=(40, 70))
    cam = ((0.12, -1.6, 1.3), (0.0, 1.0, 1.15), 32)
elif CLIP == 'hug':
    m = mom((-0.36, 0.3, 0), yaw=90); k = kid((0.24, 0.3, 0), yaw=-90)   # room for the kneeling knee
    MO.kneel(m, 1, 12); MO.hug(m, k, 16, dur=14, hold=26)
    cam = ((1.3, -1.6, 1.05), (-0.05, 0.3, 0.75), 35)   # over the kid's shoulder onto mom's face
elif CLIP == 'asleep':
    k = kid((-1.1, 0.75, 0)); MO.lie_asleep(k, 1, NF, (-1.1, 0.55, 0.47), yaw=0)   # kid bed, not the baby crib
    cam = ((-0.15, -0.95, 1.45), (-1.1, 0.6, 0.55), 32)

elif CLIP == 'tuck':
    k = kid((-1.1, 0.75, 0)); MO.lie_asleep(k, 1, NF, (-1.1, 0.55, 0.47), yaw=0)
    m = mom((-0.32, 0.25, 0), yaw=-90); MO.tuck_blanket(m, 6, None, (-0.78, 0.15, 0.52), dur=44)
    cam = ((0.6, -1.6, 1.5), (-0.8, 0.6, 0.6), 30)
elif CLIP == 'kiss':
    k = kid((-0.9, 0.3, 0), yaw=90); m = mom((-0.52, 0.3, 0), yaw=-90); MO.idle(k, 1, NF, head=False); MO.kiss_forehead(m, k, 8)
    cam = ((-0.3, -1.6, 1.2), (-0.72, 0.3, 1.0), 35)
elif CLIP == 'pat':
    d = dad((-0.1, 0.3, 0), yaw=20); k = kid((0.2, 0.08, 0), yaw=-20); MO.idle(k, 1, NF, head=False); MO.pat_head(d, k, 8)
    cam = ((0.2, -2.0, 1.2), (0.0, 0.2, 1.0), 35)
elif CLIP == 'photo':
    m = mom((0, 0.3, 0)); ph = PR.phone('ph', (0.2, 0.0, 1.0), 0); MO.idle(m, 1, NF, head=False); MO.take_photo(m, 6, ph)
    cam = ((0.6, -1.8, 1.3), (0, 0.3, 1.15), 35)
elif CLIP == 'pickup':
    k = kid((0, 0.3, 0)); toy = PR.toys('toy', (0.12, 0.05, 0), 0, which=('bear',)); MO.crouch(k, 4, dur=10, hold=14, up=True)
    MO.pick_up(k, 'r', toy, 14, (0.05, 0.08, 0.6), dur=10, carry=22, release=False)
    cam = ((0.5, -1.8, 0.8), (0, 0.2, 0.55), 35)
elif CLIP == 'controller':
    k = kid((0, 0.95, 0), yaw=0); ct = PR.controller('ct', (0, 0.8, 0.6), 0, col='#ececec'); MO.sit_chair(k, -3, (0, 1.12, 0.45), yaw=0, dur=2)
    MO.hold_controller(k, 4, NF, ct)
    cam = ((0.4, -0.6, 1.0), (0, 1.3, 0.75), 35)
elif CLIP == 'drink':
    import geo as _G, mats as _M; _G.box(_G.root('stand'), 'side_table', (0.4, 0.4, 0.72), _M.wood('#8a5a34', '#a8743f'), (-0.24, -0.06, 0.36), bevel=0.01)
    d = dad((0, 0.3, 0)); cup = PR.mug('cup', (-0.2, -0.04, 0.72), 0); MO.idle(d, 1, NF, head=False); MO.eat_drink(d, 'r', cup, 4)
    cam = ((0.5, -1.7, 1.45), (0.05, 0.3, 1.3), 35)
elif CLIP == 'crouch':
    k = kid((0, 0.3, 0)); MO.crouch(k, 6, dur=14, hold=20)
    cam = ((0.4, -2.0, 0.8), (0, 0.3, 0.55), 35)
elif CLIP == 'crawl':
    NF = 72; t = PP.build_person('tod', 'toddler', 'bowl', 'overalls', colors=dict(top='#f2d16b', bottom='#6d8fc4'), loc=(-0.8, 0.0, 0)); PO.relax(t)
    MO.crawl(t, 1, NF, [(-0.8, 0.0), (0.8, 0.0)], speed=0.3); MO.expr(t, 1, 'smile')
    cam = ((0.0, -2.2, 0.7), (0, 0.0, 0.3), 35)
elif CLIP == 'run':
    NF = 60; k = kid((-1.6, 0.2, 0), yaw=-90); MO.run(k, 1, NF - 6, [(-1.6, 0.2), (1.6, 0.2)]); MO.expr(k, 1, 'grin')
    cam = ((0.0, -3.0, 0.9), (0, 0.3, 0.7), 30)
elif CLIP == 'crossleg':
    k = kid((0, 0.5, 0)); MO.sit_cross_legged(k, 4, (0, 0.3, 0))
    cam = ((0.3, -1.8, 0.8), (0, 0.3, 0.45), 35)
elif CLIP == 'rock':
    m = mom((0, 0.3, 0)); b = baby((0, 0.0, 0.5)); MO.rock_baby(m, b, 1, NF)
    cam = ((0.35, -1.6, 1.3), (0, 0.3, 1.15), 35)
elif CLIP == 'give':
    b_ = PP.build_person('brother', 'kid', 'short', 'tshirt', colors=dict(top='#3f7fc8', print='none', bottom='#2a3550'), hair_col='#1c1410', loc=(-0.2, 0.3, 0), yaw_deg=75); PO.relax(b_)
    s_ = kid((0.2, 0.3, 0), yaw=-75); ct = PR.controller('ct', (0, 0, 0.7), 0); MO.give_object(b_, s_, ct, 6)
    cam = ((0.0, -1.9, 1.0), (0, 0.3, 0.85), 35)
elif CLIP == 'highfive':
    d = dad((-0.35, 0.3, 0), yaw=75); k = kid((0.3, 0.3, 0), yaw=-75); MO.high_five(d, k, 10)
    cam = ((0.0, -2.2, 1.1), (0, 0.3, 1.0), 35)
elif CLIP == 'shrug':
    NF = 100; d = dad((0, 0.3, 0)); MO.idle(d, 1, NF, head=False); MO.shrug(d, 6); MO.nod(d, 44); MO.shake_head(d, 68)   # one move at a time
    cam = ((0.3, -1.7, 1.35), (0, 0.3, 1.25), 35)
elif CLIP == 'clap':
    k = kid((0, 0.3, 0)); MO.clap(k, 6, claps=5)
    cam = ((0.3, -1.6, 0.9), (0, 0.3, 0.75), 35)
elif CLIP == 'stretch':
    d = dad((0, 0.3, 0)); MO.stretch_yawn(d, 6)
    cam = ((0.3, -2.2, 1.2), (0, 0.3, 1.05), 32)
elif CLIP == 'peek':
    k = kid((0, 0.3, 0)); MO.idle(k, 1, NF, head=False); MO.peek(k, 8)
    cam = ((0.3, -1.8, 0.9), (0, 0.3, 0.75), 35)

elif CLIP == 'cart':
    m = mom((-1.3, -0.3, 0), yaw=-90); ct = PR.shopping_cart('cart', (0, 0, 0), 0)
    MO.push_cart(m, 1, NF - 6, [(-1.3, -0.3), (0.7, -0.3)], ct)
    cam = ((0.2, -3.0, 1.35), (-0.1, -0.3, 0.8), 30)
elif CLIP == 'door':
    dr = PR.door('door', (0.3, 0.2, 0), 0); hg = bpy.data.objects['door_hinge']   # he comes THROUGH the door towards camera
    d = dad((0.38, 0.72, 0), yaw=0); MO.idle(d, 1, NF, head=False)
    MO.open_door(d, 4, hg, knob_local=(0.8, 0.06, 1.0), side='l', swing=-70, dur=24, through=0.35)
    cam = ((1.1, -2.3, 1.35), (0.3, 0.25, 1.05), 30)
elif CLIP == 'climb':
    k = kid((0.3, 0.84, 0), yaw=180); MO.climb_couch(k, 4, (0.3, 1.0, 0), yaw_couch=0)
    cam = ((1.1, -1.0, 1.0), (0.3, 1.0, 0.55), 32)
elif CLIP == 'liefloor':
    k = kid((0, 0.1, 0), yaw=90); MO.lie_floor(k, 4, (0, 0.1, 0), yaw=90, arms='out')
    cam = ((0.1, -1.7, 1.25), (0, 0.15, 0.2), 32)
elif CLIP == 'toss':
    k = kid((0, 0.1, 0), yaw=90); MO.sleep_toss(k, 1, NF, (0, 0.1, 0), yaw=90)
    cam = ((-0.45, -1.7, 1.25), (-0.5, 0.1, 0.2), 32)
elif CLIP == 'piggy':
    d = dad((0, 0.3, 0)); k = kid((0, 0.8, 0)); MO.idle(d, 1, NF, head=False); MO.piggyback(d, k, 1, NF)
    cam = ((1.5, -1.2, 1.35), (0, 0.4, 1.1), 32)
elif CLIP == 'swing':
    NF = 84; d = dad((0, 0.3, 0)); k = kid((0, 0.0, 0), yaw=180); MO.swing_round(d, k, 1, turns=1.25, spin=44)   # slower spin: feet don't whip; room for the set-down
    cam = ((0.2, -2.6, 1.3), (0, 0.2, 1.0), 30)

# ---- Dec 8 batch H: everyday moves with items
elif CLIP == 'phone':
    NF = 100; m = mom((0, 0.3, 0)); ph = PR.phone('ph', (0, 0, 0), 0); MO.idle(m, 1, NF, head=False); MO.phone_call(m, 6, ph)
    cam = ((0.55, -1.5, 1.45), (0, 0.3, 1.3), 35)
elif CLIP == 'eat':
    import props3 as P3
    NF = 108; d = dad((0, 0.3, 0)); bw = P3.bowl('bowl'); sp = P3.spoon('spoon'); MO.idle(d, 1, NF, head=False); MO.eat_spoon(d, 4, bw, sp, scoops=3)
    cam = ((0.55, -1.45, 1.45), (0, 0.3, 1.25), 35)
elif CLIP == 'read':
    import props3 as P3
    NF = 110; m = mom((0, 0.3, 0)); bk = P3.book('book', col='#5c8f55'); MO.idle(m, 1, NF, head=False); MO.read_book(m, 4, NF - 4, bk)
    cam = ((0.6, -1.5, 1.4), (0, 0.3, 1.2), 35)
elif CLIP == 'laptop':
    import props3 as P3
    NF = 100; m = mom((0.2, -1.15, 0), yaw=180); lt = P3.laptop('laptop', (0.2, -0.47, 0.76), 0)
    MO.sit_chair(m, -3, (0.2, -0.85, 0.45), yaw=180, dur=2); MO.type_laptop(m, 4, NF - 2, lt)
    cam = ((1.45, -1.25, 1.35), (0.2, -0.62, 0.95), 32)   # side-front: hands on the keys, no chair in the way
elif CLIP == 'brush':
    import props3 as P3
    NF = 84; k = kid((0, 0.3, 0)); tb = P3.toothbrush('brush'); MO.idle(k, 1, NF, head=False); MO.brush_teeth(k, 4, tb)
    cam = ((0.45, -1.35, 1.05), (0, 0.3, 0.92), 35)
elif CLIP == 'stir':
    import props3 as P3, props2 as P2
    NF = 96; d = dad((0.4, 1.18, 0), yaw=180); pt = P2.pot2('pot', (0.4, 1.55, 0.92), 0)
    for o in [o for o in pt.children if 'lid' in o.name or 'knob' in o.name]:
        o.hide_render = True
    sp = P3.wooden_spoon('wspoon'); MO.idle(d, 1, NF, head=False); MO.stir_pot(d, 4, NF - 2, pt, sp)
    cam = ((1.45, 0.45, 1.65), (0.35, 1.4, 1.0), 32)
elif CLIP == 'boxcarry':
    import props3 as P3
    NF = 84; d = dad((-1.4, 0.2, 0), yaw=-90); bx = P3.box('box'); MO.carry_box(d, 1, NF - 8, [(-1.4, 0.2), (1.3, 0.2)], bx)
    cam = ((0.0, -2.8, 1.0), (0, 0.3, 0.9), 30)
elif CLIP == 'catch':
    import props3 as P3
    NF = 100; k = kid((0, 0.3, 0)); bl = P3.ball('ball', r=0.08); MO.idle(k, 1, NF, head=False); MO.throw_catch(k, 4, bl, tosses=2, r=0.08)
    cam = ((0.3, -2.3, 1.2), (0, 0.3, 1.05), 32)
elif CLIP == 'dance':
    NF = 96; k = kid((0, 0.3, 0)); MO.dance(k, 4, NF - 4)
    cam = ((0.2, -2.0, 0.9), (0, 0.3, 0.7), 35)
elif CLIP == 'cheer':
    NF = 78; d = dad((0, 0.3, 0)); MO.idle(d, 1, NF, head=False); MO.cheer(d, 6)
    cam = ((0.3, -2.3, 1.3), (0, 0.3, 1.15), 32)
elif CLIP == 'facepalm':
    NF = 70; d = dad((0, 0.3, 0)); MO.idle(d, 1, NF, head=False); MO.facepalm(d, 6)
    cam = ((0.35, -1.5, 1.55), (0, 0.3, 1.4), 35)
elif CLIP == 'think':
    NF = 86; m = mom((0, 0.3, 0)); MO.idle(m, 1, NF, head=False); MO.think_scratch(m, 6)
    cam = ((0.35, -1.5, 1.45), (0, 0.3, 1.3), 35)
elif CLIP == 'sneak':
    NF = 96; k = kid((-1.2, 0.3, 0), yaw=-90); MO.sneak(k, 1, NF - 8, [(-1.2, 0.3), (1.0, 0.3)])
    cam = ((0.0, -2.6, 0.9), (0, 0.3, 0.7), 30)
elif CLIP == 'slip':
    NF = 76; k = kid((0.2, 0.3, 0), yaw=90); MO.idle(k, 1, 8, head=False); MO.slip_fall(k, 8)
    cam = ((0.5, -2.0, 0.85), (0.1, 0.3, 0.45), 35)

if not os.environ.get('NOFEET'):
    MO.feet_on_floor(1, NF)

MO.install_face_handler()
if os.environ.get('MCHECK'):
    # code check (no render): ankle height vs rest (sink < 0 / float > 0) and planted-foot slide, per person
    rep, prev = {}, {}
    for i in range(1, NF + 1):
        sc.frame_set(i); bpy.context.view_layer.update()
        for a_ in [o for o in sc.objects if o.type == 'ARMATURE']:
            r = rep.setdefault(a_.name, dict(sink=0.0, low=9.0, slide=0.0, air=0))
            low = 9.0
            for s in ('l', 'r'):
                b = a_.pose.bones.get('foot_' + s)
                if not b:
                    continue
                w = a_.matrix_world @ b.head
                rz = a_.data.bones['foot_' + s].head_local.z * a_.matrix_world.to_scale().z
                dz = w.z - rz; low = min(low, dz); k = (a_.name, s)
                if k in prev and abs(dz) < 0.015 and abs(prev[k][1]) < 0.015:
                    r['slide'] = max(r['slide'], (w.xy - prev[k][0].xy).length)
                prev[k] = (w.copy(), dz)
            r['sink'] = min(r['sink'], low); r['low'] = min(r['low'], low); r['air'] += low > 0.03
            if os.environ.get('MCHECKV'): print('F', i, a_.name, round(low, 3))
    for n, r in rep.items():
        print('CHECK %s %s sink=%.3f lowest_ankle=%.3f air_frames=%d plant_slide=%.3f' % (CLIP, n, r['sink'], r['low'], r['air'], r['slide']))
    raise SystemExit
if not os.environ.get('NOSEC'):
    MO.secondary(1, NF)
    if os.environ.get('SECDBG'):
        import sys as _s; print('SECOK'); raise SystemExit

if os.environ.get('JCHECK'):
    # pop finder: jerk (2nd difference) of key joints per frame; anything big is a visible glitch
    J = ('hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r', 'foot_l', 'foot_r', 'Head', 'pelvis')
    arms_ = [o for o in sc.objects if o.type == 'ARMATURE']; P = {}
    for i in range(1, NF + 1):
        sc.frame_set(i); bpy.context.view_layer.update()
        for a_ in arms_:
            for j in J:
                b = a_.pose.bones.get(j)
                if b: P.setdefault((a_.name, j), []).append((a_.matrix_world @ b.tail).copy())
    out = []
    for k, ps in P.items():
        for i in range(1, len(ps) - 1):
            jerk = (ps[i + 1] - 2 * ps[i] + ps[i - 1]).length
            if jerk > float(os.environ.get('JT', '0.025')): out.append((jerk, i + 1, k))
    if os.environ.get('JDUMP'):
        nm, jb = os.environ['JDUMP'].split(':')
        a_ = sc.objects[nm]
        for i in range(1, min(NF, 16) + 1):
            sc.frame_set(i); bpy.context.view_layer.update()
            row = []
            for b in ('upperarm_', 'lowerarm_', 'hand_'):
                pbn = a_.pose.bones[b + jb]
                row.append(b[0] + str(tuple(round(math.degrees(v)) for v in pbn.rotation_euler)))
            print('DUMP', i, ' '.join(row), tuple(round(v, 2) for v in (a_.matrix_world @ a_.pose.bones['hand_' + jb].tail)))
    # Dec 6: twist bones (driven by the hand / limb twist) must not snap - angular jerk of their roll, degrees
    TW = {}
    for i in range(1, NF + 1):
        sc.frame_set(i); bpy.context.view_layer.update()
        for a_ in arms_:
            for b in a_.pose.bones:
                if '_twist_' in b.name:
                    TW.setdefault((a_.name, b.name), []).append(math.degrees(b.rotation_euler.y))
    ntw = 0
    for k, vs in TW.items():
        for i in range(1, len(vs) - 1):
            jk = abs(vs[i + 1] - 2 * vs[i] + vs[i - 1])
            if jk > float(os.environ.get('TWT', '20')):
                ntw += 1; print('TWPOP %s %s frame %d jerk %.0f deg (%.0f -> %.0f -> %.0f)' % (k[0], k[1], i + 1, jk, vs[i - 1], vs[i], vs[i + 1]))
    print('TWPOPS %s %d' % (CLIP, ntw))
    out.sort(reverse=True)
    for jerk, f, k in out[:15]: print('POP %s %s frame %d jerk %.3f' % (k[0], k[1], f, jerk))
    print('POPS %s %d' % (CLIP, len(out)))
    raise SystemExit
loc, look, lens = cam or CAM
RU.camera(loc, look, lens=lens, fstop=4.0, focus=look)
if os.environ.get('CAMFOLLOW'):   # close inspection camera that slides along with the named person (x and y)
    _c = sc.camera; _t = sc.objects[os.environ['CAMFOLLOW']]
    _k = _c.constraints.new('COPY_LOCATION'); _k.target = _t; _k.use_z = False; _k.use_offset = True
    _d = float(os.environ.get('CAMDIST', '1.0'))
    _c.location.x = (loc[0] - look[0]) * _d; _c.location.y = (loc[1] - look[1]) * _d   # constant offset from the person
    _c.data.dof.use_dof = False
if os.environ.get('SAVEBLEND'):   # kit file: save this clip as a scene instead of rendering
    sc.frame_start, sc.frame_end = 1, NF; sc.name = CLIP; MO.bake_faces_for_save()
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'], copy=True, compress=True); print('SAVED_BLEND', CLIP); raise SystemExit
OUT = os.environ.get('MOUT') or os.path.join(LIB, 'out', 'motions'); os.makedirs(OUT, exist_ok=True)
t1 = time.time()
for i in range(1, NF + 1, STEP):
    sc.frame_set(i)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % (OFF + i))
    bpy.ops.render.render(write_still=True)
print('CLIP %s frames %d BUILD %.1fs RENDER %.1fs (%.2f s/frame)' % (CLIP, NF, t1 - T0, time.time() - t1, (time.time() - t1) / max(1, NF // STEP)))
