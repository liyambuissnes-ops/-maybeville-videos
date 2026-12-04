"""Supermarket aisle + checkout: two shelf rows, cart with the kid riding, mom pushing, checkout lane at the end. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('supermarket'); R = G.root('supermarket')
G.box(R, 'floor', (14, 14, 0.02), P2._checker('#f1ece2', '#c9c2b4', 0.4), (0, 2, -0.01))
G.box(R, 'ceiling', (14, 14, 0.05), MT.matte('#efe6d2', 0.9), (0, 2, 3.4))
G.box(R, 'back_wall', (14, 0.1, 3.4), TX.plaster('#e9dcc0', amount=0.06), (0, 6.5, 1.7))
for x in (-1.3, 1.3):
    P2.aisle_shelf2('aisle_%d' % int(x * 10), (x, 1.8, 0), 90 if x < 0 else -90, None, L=4.5, seed=int(abs(x) * 10) + (1 if x < 0 else 5))
P2.checkout2('checkout', (0.4, 5.0, 0), 0, None)
for y in (0.0, 2.0, 4.0):
    G.box(R, 'tube_light', (0.18, 1.4, 0.05), MT.emission('#fff6e2', 3.0), (0, y, 3.37), bevel=0.01)
cart = P.shopping_cart('cart', (0.1, 0.6, 0), 0, None)
P.groceries('groc', (0.1, 0.6, 0.55), 0, None, n=6)
mom = PP.build_person('mom', 'woman', 'ponytail', 'jacket', skin=SKIN['olive'], colors=dict(top='#2f7a46', bottom=CLOTH['denim'], shoes='sneaker'), hair_col=HAIR['dark_brown'], expr='smile', loc=(0.1, 1.45, 0))
mom.arm.rotation_euler.z = math.radians(180); PO.relax(mom)
for s in ('l', 'r'):
    PO.hand_to(mom, s, (0.1 + (-0.2 if s == 'l' else 0.2), 1.05, 0.98), frame=1)
kid = PP.build_person('kid', 'kid', 'curly', 'tshirt', skin=SKIN['olive'], colors=dict(top='#f2c94c', print='none', bottom=CLOTH['navy'], shoes='kid', shoe='#c4322a'), hair_col=HAIR['black'], expr='laugh', loc=(0.6, 0.0, 0))
kid.arm.rotation_euler.z = math.radians(-30); PO.relax(kid); MO.point(kid, 1, (-1.0, 2.0, 1.4), dur=1, hold=2)
bpy.context.scene.frame_set(3)
RU.area('store_fill', (0, -1.0, 3.0), (0, 2.0, 0.5), 220 if not night else 160, 4.0, (1.0, 0.96, 0.88))
shoot('supermarket', (0.9, -2.2, 1.45), (0.0, 2.6, 1.0), lens=24, focus=(0.3, 0.3, 1.0))
