"""Garage: sectional door, workbench + pegboard, metal shelves, bike; dad kneels by the bike with the kid. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('garage'); R = G.root('garage'); WY = 1.6
wall = TX.plaster('#d8cdb6', amount=0.1)
P2.room_shell2(R, wall, P2.concrete(), WY, left_x=-2.0, height=2.7, base=False, left=False)
for (y0, y1, z0, z1) in ((-4.5, -1.95, 0, 3.0), (0.75, WY, 0, 3.0), (-1.95, 0.75, 2.2, 3.0)):
    G.box(R, 'wall_left', (0.1, y1 - y0, z1 - z0), wall, (-2.05, (y0 + y1) / 2, (z0 + z1) / 2))
# door on the left wall: rebuild that wall as a frame around the opening
D = G.root('door_side', (-2.0, -0.6, 0), 90)
P2.garage_door2(D, 0, 0.0, open_frac=0.0 if night else 0.35, outside='night' if night else 'day')
P2.workbench2('bench', (0.3, WY - 0.65, 0), 0, None)
P2.pegboard2(R, 0.3, 1.55, WY)
P2.metal_shelf2('shelf', (1.55, WY - 0.25, 0), 0, None)
P.bike('bike', (-0.4, -0.3, 0), 0, None, paint='#c4532f', R_=0.25)
G.box(R, 'oil_stain', (0.6, 0.4, 0.002), MT.matte('#8e877c', 0.9), (-0.9, 0.3, 0.001))
P2.pendant2('bulb', (0.0, 0.0, 2.7), 0, None, shade='#3a3330', drop=0.3, power=50 if night else 15)
dad = PP.build_person('dad', 'man', 'short', 'tartan_shirt', skin=SKIN['tan'], colors=dict(bottom=CLOTH['denim'], shoes='dark'), hair_col=HAIR['black'], expr='smile', loc=(-0.25, -0.75, 0))
dad.arm.rotation_euler.z = math.radians(20); PO.relax(dad); MO.kneel(dad, 1, 1, down=True)
kid = PP.build_person('kid', 'kid', 'bowl', 'tshirt_shorts', skin=SKIN['tan'], colors=dict(top='#f2c94c', print='none', bottom=CLOTH['navy'], shoes='kid', shoe='#3f6b9a'), hair_col=HAIR['black'], expr='grin', loc=(0.55, -0.6, 0))
kid.arm.rotation_euler.z = math.radians(50); PO.relax(kid); MO.look_at(kid, 1, (-0.2, -0.3, 0.4), dur=1)
bpy.context.scene.frame_set(4)
lights(day_fill=55, night_fill=8)
shoot('garage', (1.3, -3.2, 1.5), (-0.3, 0.2, 0.75))
