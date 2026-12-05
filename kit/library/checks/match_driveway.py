"""Driveway + sidewalk: house front with garage door, concrete drive, parked car, sidewalk + curb, trees, fence,
mailbox, streetlight. Dad loads the kid's backpack, kid waves. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
RU.setup(samples=int(os.environ.get('SAMPLES', '48')), w=540, h=1170)
RU.world('#9cc3e0' if not night else '#1a2850', 0.6 if not night else 0.6)
R = G.root('driveway'); HY = 6.0                                 # house front face y
sd = P2.siding('#e9dcc0')
for (x0, x1, z0, z1) in ((-6, -1.35, 0, 3.4), (1.35, 6, 0, 3.4), (-1.35, 1.35, 2.2, 3.4)):
    G.box(R, 'house', (x1 - x0, 0.1, z1 - z0), sd, ((x0 + x1) / 2, HY + 0.05, (z0 + z1) / 2))
G.box(R, 'roof', (12.5, 2.2, 0.15), MT.matte('#7a3b2e', 0.85, 0.06), (0, HY + 0.6, 3.75), rot=(math.radians(-28), 0, 0), bevel=0.02)
P2.garage_door2(R, 0, HY, w=2.6, h=2.2, open_frac=0.0, outside='night' if night else 'day')
P2.window2(R, 3.0, 1.5, HY, w=1.0, h=1.0, night=night, curtain='#c4532f')
P2.porch_light2(R, -1.7, 2.0, HY, on=night, power=40)
G.box(R, 'lawn', (14, 9, 0.02), P2.grass(), (0, 2.5, -0.012))
G.box(R, 'drive', (3.0, 6.0, 0.03), P2.concrete('#c2bbae'), (0, HY - 3.0, 0.0))
for i in range(1, 4):
    G.box(R, 'drive_joint', (3.0, 0.015, 0.002), MT.matte('#8e877c', 0.9), (0, HY - 1.5 * i, 0.016))
P2.curb_sidewalk2(R, -7, 7, -1.6)
P2.car2('car', (0.1, 2.9, 0), -90, None, colour='#3f6b9a')
P2.tree2('tree_l', (-3.6, 1.6, 0), 0, None, h=3.6)
P2.tree2('tree_r', (4.2, -0.4, 0), 0, None, h=3.0)
P2.fence2('fence', (-6.5, 0.9, 0), 0, None, L=4.6)
P2.mailbox2('mail', (3.0, -0.9, 0), 0, None)
P2.streetlight2('lamp', (-2.6, -1.25, 0), 0, None, on=night)
dad = PP.build_person('dad', 'man', 'short', 'tartan_shirt', skin=SKIN['tan'], colors=dict(bottom=CLOTH['denim'], shoes='dark'), hair_col=HAIR['black'], expr='smile', loc=(1.4, 1.3, 0))
dad.arm.rotation_euler.z = math.radians(-30); PO.relax(dad)
kid = PP.build_person('kid', 'kid', 'short', 'hoodie', skin=SKIN['tan'], colors=dict(top='#c4532f', bottom=CLOTH['navy'], shoes='kid', shoe=CLOTH['mustard'], backpack=True), hair_col=HAIR['dark_brown'], expr='grin', loc=(0.6, 0.2, 0))
kid.arm.rotation_euler.z = math.radians(-20); PO.relax(kid); MO.wave(kid, 1, 30, side='l')
MO.look_at(dad, 1, (0.6, 0.2, 1.0), dur=1)
bpy.context.scene.frame_set(10)
if night:
    RU.area('fill', (2.0, -6.0, 3.0), (0, 2.0, 1.0), 120, 4.0, (0.55, 0.65, 1.0))
else:
    RU.area('sun', (-5.0, -6.0, 7.0), (0, 2.0, 0.5), 1500, 4.0, (1.0, 0.9, 0.72))
shoot('driveway', (3.0, -4.2, 1.45), (0.2, 1.8, 1.05), lens=24, focus=(0.6, 0.2, 1.0))
