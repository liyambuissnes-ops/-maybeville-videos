"""County fair v2 (no clay), day (golden afternoon) / night (lights on): stall alley, ferris wheel, string lights.
Dad + kid walk hand in hand towards camera, kid holds a balloon.
blender -b --factory-startup -P checks/match_fair.py [-- night]"""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
from palette import CLOTH, HAIR, SKIN
start('fair'); R = G.root('fair')
RU.world('#a9c8e0' if not night else '#141a33', 1.0 if not night else 0.35)
G.box(R, 'ground', (40, 40, 0.02), MT.noisy('#c9a27a', '#d8b68e', 2.0, 0.95, 'dirt'), (0, 6, -0.01))
G.box(R, 'path', (2.4, 30, 0.01), MT.noisy('#b8916a', '#c9a27a', 3.0, 0.95, 'path'), (0, 6, 0.0))
G.box(R, 'grass_l', (12, 30, 0.02), P2.grass(), (-8.4, 6, -0.005))
G.box(R, 'grass_r', (12, 30, 0.02), P2.grass(), (8.4, 6, -0.005))
stalls = [(-2.1, 1.6, 90, '#c4322a', 'POPCORN'), (-2.1, 4.0, 90, '#3f6b9a', 'GAMES'), (-2.1, 6.4, 90, '#5c8f55', 'PRIZES'),
          (2.1, 2.4, -90, '#f2c94c', 'LEMONADE'), (2.1, 4.8, -90, '#8a4fb0', 'CANDY'), (2.1, 7.2, -90, '#e8762f', 'CORN DOGS')]
for i, (x, y, r, c, s) in enumerate(stalls):
    P2.fair_stall2('stall%d' % i, (x, y, 0), r, None, colour=c, sign=s, lit=night)
P2.ferris2('ferris', (1.5, 14.0, 0), 0, None, r=4.2, lit=night)
for k in range(5):                                   # zig-zag string lights over the alley
    y0, y1 = 0.8 + k * 1.6, 1.6 + k * 1.6
    P2.string_lights2(R, (-1.6, y0, 2.9), (1.6, y1, 2.9), n=12, droop=0.3, on=night)
for (x, y) in ((-3.6, 9.5), (3.8, 10.5), (-4.5, 3.0)):
    P2.tree2('tree', (x, y, 0), 0, None, h=3.6)
for (x, y) in ((-1.5, 0.4), (1.55, 0.9)):
    G.box(R, 'hay', (0.9, 0.55, 0.45), MT.noisy('#d9b65a', '#e8c873', 18, 0.95, 'hay'), (x, y, 0.225), rot=(0, 0, 0.3), bevel=0.04)
dad = PP.build_person('dad', 'man', 'short', 'jacket', skin=SKIN['tan'], colors=dict(top=CLOTH['navy'], bottom=CLOTH['denim'], shoes='dark'),
                      hair_col=HAIR['black'], expr='smile', loc=(-0.3, 3.0, 0))
kid = PP.build_person('kid', 'kid', 'pigtails', 'sweater', skin=SKIN['tan'], colors=dict(top=CLOTH['warm_red'], print='star', print_col='#f4efe6',
                      bottom=CLOTH['gray'], shoes='kid', shoe=CLOTH['mustard'], tie='#e8b23a'), hair_col=HAIR['brown'], expr='grin', loc=(0.2, 3.0, 0))
MO.walk_hand_in_hand(dad, kid, 1, 40, [(-0.1, 3.2), (-0.1, 1.2)], side='r')
MO.look_at(kid, 1, (-0.5, 1.0, 1.6), dur=4)
F = 30
bpy.context.scene.frame_set(F)
hw = kid.arm.matrix_world @ PO.pb(kid, 'hand_r').head
bl = P2.balloon2('balloon', tuple(hw), 0, None, colour='#c4322a', h=0.85)
MO._hold(bl, kid, 'hand_r', F)
bpy.context.scene.frame_set(F)
if night:
    RU.area('fill', (2.0, -4.0, 3.0), (0, 3.0, 1.0), 50, 4.0, (1.0, 0.75, 0.5))
    RU.area('moon', (-6.0, 10.0, 8.0), (0, 3.0, 0.0), 300, 4.0, (0.5, 0.6, 1.0))
else:
    RU.area('sun', (-6.0, 12.0, 6.0), (0, 3.0, 0.5), 2600, 4.0, (1.0, 0.8, 0.55))
    RU.area('fill', (2.0, -4.0, 3.0), (0, 3.0, 1.0), 220, 4.0, (1.0, 0.88, 0.75))
shoot('fair', (0.35, -1.6, 1.3), (0.0, 4.0, 1.7), lens=24, focus=(0.0, 1.9, 1.0))
