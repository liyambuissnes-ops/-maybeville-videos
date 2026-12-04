"""Kitchen + dining v2 (no clay), day / night. blender -b --factory-startup -P checks/match_kitchen.py [-- night]"""
import sys, os, math, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
T0 = time.time()
night = '--' in sys.argv and 'night' in sys.argv[sys.argv.index('--'):]
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
import tex2 as TX
from palette import CLOTH, HAIR, SKIN

RU.setup(samples=int(os.environ.get('SAMPLES', '48')), w=540, h=1170)
RU.world('#2a1a10' if not night else '#0c1222', 0.15)
R = G.root('kitchen')
WY = 1.6                                                   # back wall face
wall = TX.plaster('#d29a4a', amount=0.12)             # warm mustard plaster
G.box(R, 'wall_back', (6, 0.1, 2.9), wall, (0, WY + 0.05, 1.45))
G.box(R, 'ceiling', (8, 7, 0.05), MT.matte('#efe6d2', 0.9), (0, 0, 2.7))
G.box(R, 'wall_left', (0.1, 5, 2.7), wall, (-2.2, -0.9, 1.35))
G.box(R, 'backsplash', (3.0, 0.012, 0.55), MT.tile_grout('#efe6d4', '#b9a98f', 0.1), (0.2, WY - 0.006, 1.215))
G.box(R, 'floor', (8, 7, 0.02), TX.floor_boards('#8a5a34', '#a8723f'), (0, 0, -0.01))
P2.baseboard2(R, -3, 3, WY)
# counter run along the back wall: counter | stove | counter+sink, uppers, fridge on the left
P2.fridge2('fridge', (-1.65, WY - 0.36, 0), 0, None)
P2.counter2('counter_l', (-0.75, WY - 0.31, 0), 0, None, w=1.1)
P2.stove2('stove', (0.03, WY - 0.33, 0), 0, None, on=True)
P2.counter2('counter_r', (1.01, WY - 0.31, 0), 0, None, w=1.2, sink=True)
P2.upper_cab2('upper_l', (-0.75, WY, 1.5), 0, None, w=1.1)
P2.window2(R, 1.01, 1.62, WY, w=0.95, h=0.8, night=night, curtain='#c4532f')
P2.switch2(R, -1.15, 1.2, WY - 0.012); P2.outlet2(R, -0.45, 1.08, WY - 0.012)
P2.pot2('pot', (-0.15, WY - 0.47, 0.937), 0, None); P2.kettle2('kettle', (0.2, WY - 0.2, 0.937), 0, None)
P2.fruit_bowl2('fruit', (-0.6, WY - 0.3, 0.94), 0, None)
# dining in front
P2.pendant2('pendant', (0.1, 0.1, 2.7), 0, None, drop=0.55, power=60 if night else 25)
P2.dining_table2('table', (0.1, 0.1, 0), 0, None, w=1.3, d=0.8, cloth='#c4532f')
P2.chair2('chair_b', (0.1, 0.62, 0), 180, None, cushion='#3f6b4e')
P2.chair2('chair_l', (-0.72, 0.1, 0), -90, None, cushion='#3f6b4e')
P.plate_food('plate', (0.1, 0.32, 0.752), 0, None, food='pancakes'); P.mug('mug', (0.38, 0.28, 0.752), 0, None)
# mom at the stove (back to camera, turning), kid at the table
mom = PP.build_person('mom', 'woman', 'bun', 'sweater', skin=SKIN['tan'], colors=dict(top=CLOTH['mustard'] if False else '#3f6b9a', print='none', bottom=CLOTH['denim'], shoes='slippers'),
                      hair_col=HAIR['dark_brown'], expr='smile', loc=(0.85, 0.75, 0))
mom.arm.rotation_euler.z = math.radians(35)
kid = PP.build_person('kid', 'kid', 'short', 'tshirt', skin=SKIN['tan'], colors=dict(top='#c4532f', print='none', bottom=CLOTH['navy'], shoes='socks', sock='#e9e2d2'),
                      hair_col=HAIR['brown'], expr='grin', loc=(0.1, 0.62, 0))
PO.relax(mom); PO.relax(kid)
MO.sit_chair(kid, 1, (0.1, 0.62, 0.47), yaw=180, dur=1)
MO.look_at(mom, 1, (0.1, 0.62, 0.95), dur=1)
bpy.context.scene.frame_set(3)
if night:
    RU.area('fill', (1.5, -2.5, 1.6), (0, 0.5, 0.8), 25, 3.0, (1.0, 0.75, 0.5))
    RU.area('moon', (1.0, WY + 1.0, 1.8), (1.0, WY, 1.6), 60, 1.0, (0.55, 0.65, 1.0))
else:
    RU.area('fill', (1.5, -2.6, 1.6), (0, 0.5, 0.8), 110, 3.0, (1.0, 0.86, 0.7))
RU.camera((-0.55, -2.4, 1.45), (0.15, 0.6, 0.95), lens=26, fstop=5.6, focus=(0.1, 0.4, 0.9))
RU.render(os.path.join(LIB, 'out', 'kitchen_%s.png' % ('night' if night else 'day')))
print('DONE %.1fs' % (time.time() - T0))
