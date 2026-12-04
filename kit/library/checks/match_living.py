"""Living room v2 (no clay) staged like the tinyplanetlab controller reel, rendered for a side-by-side.
blender -b --factory-startup -P checks/match_living.py [-- night]"""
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
R = G.root('living_room')
WALL_Y = 1.05
wall = TX.plaster('#a85c3a', amount=0.14)
# back wall with a door opening at x=-0.1 (w 0.9, h 2.05)
dx, dw, dh = -0.15, 0.9, 2.05
G.box(R, 'wall_l', (2.5, 0.1, 3.4), wall, (dx - dw / 2 - 1.25, WALL_Y + 0.05, 1.7))
G.box(R, 'wall_r', (2.5, 0.1, 3.4), wall, (dx + dw / 2 + 1.25, WALL_Y + 0.05, 1.7))
G.box(R, 'wall_top', (dw, 0.1, 3.4 - dh), wall, (dx, WALL_Y + 0.05, dh + (3.4 - dh) / 2))
P2.door_opening2(R, dx, WALL_Y + 0.05, dw, dh, light=not night)
P2.frame2('hall_frame', (dx + 0.15, WALL_Y + 1.42, 1.45), 0, None, w_=0.3, h_=0.38, picture='flowers', seed=5)
G.box(R, 'hall_rail', (0.05, 1.3, 0.05), MT.wood('#7a4a2a', '#9a6438', 7), (dx - 0.62, WALL_Y + 0.75, 0.95), bevel=0.006)
for i in range(5): G.rod(R, (dx - 0.62, WALL_Y + 0.25 + i * 0.25, 0), (dx - 0.62, WALL_Y + 0.25 + i * 0.25, 0.93), 0.012, MT.matte('#f2ead8', 0.6), 'baluster', seg=8)
G.box(R, 'floor', (8, 6, 0.02), MT.weave('#c9ad86', 140.0, bump=0.15), (0, 0, -0.01))
P2.baseboard2(R, -3, dx - dw / 2 - 0.08, WALL_Y); P2.baseboard2(R, dx + dw / 2 + 0.08, 3, WALL_Y)
P2.switch2(R, dx + dw / 2 + 0.2, 1.15, WALL_Y); P2.outlet2(R, 1.1, 0.3, WALL_Y)
P2.frame2('frame_l', (-1.25, WALL_Y, 1.55), 0, None, w_=0.4, h_=0.5, picture='family', seed=1)
P2.frame2('frame_r', (1.05, WALL_Y, 1.65), 0, None, w_=0.5, h_=0.38, picture='landscape', seed=2)
P2.wall_shelf2('shelf', (1.15, WALL_Y, 1.1), 0, None, w=0.7)
P2.couch2('couch', (0.05, 0.55, 0), 0, None, colour='#1f4a30', width=2.1, seats=2)
P2.side_table2('side', (-1.35, 0.65, 0), 0, None)
P2.floor_lamp2('lamp', (1.4, 0.7, 0), 0, None, on=True, power=55 if night else 25)
P.mug('bowl', (-1.35, 0.65, 0.55), 0, None, col='#d9c9a8')
# brother + sister on the couch, holding controllers
bro = PP.build_person('brother', 'kid', 'short', 'tshirt', skin=SKIN['tan'], colors=dict(top='#3f7fc8', print='none', bottom=CLOTH['navy'], shoes='socks', sock='#8a8f96'),
                      hair_col=HAIR['black'], expr='soft', loc=(-0.45, 0.12, 0))
sis = PP.build_person('sister', 'kid', 'pigtails', 'sweater', skin=SKIN['tan'], colors=dict(top=CLOTH['warm_red'], print='star', print_col='#f4efe6', bottom='#b8c0cc', shoes='kid', shoe=CLOTH['mustard'], tie='#e8b23a'),
                      hair_col=HAIR['brown'], expr='grin', loc=(0.5, 0.12, 0))
for p, x in ((bro, -0.45), (sis, 0.5)):
    PO.relax(p); MO.sit_chair(p, 1, (x, 0.24, 0.43), yaw=0, dur=1)
c1 = P.controller('ct1', (0, 0, 0), 0, None, col='#b9b2a4', cable_to=(-0.3, -0.6, 0.0)); c2 = P.controller('ct2', (0, 0, 0), 0, None, col='#b9b2a4', cable_to=(0.6, -0.6, 0.0))
MO.hold_controller(bro, 2, 3, c1); MO.hold_controller(sis, 2, 3, c2)
bpy.context.scene.frame_set(3)
# cables: from each held controller down to the floor and off towards the console (front-left, off screen)
for c, end in ((c1, (-0.9, -1.6, 0.0)), (c2, (0.2, -1.7, 0.0))):
    ob = bpy.data.objects.get(c.name + '_cable')
    if ob: bpy.data.objects.remove(ob)
    PO.upd(); s0 = c.matrix_world.translation.copy()
    e = Vector(end)
    pts = [s0 + Vector((0, -0.03, -0.01)), s0 + Vector((0, -0.08, -0.15)), Vector((s0.x, s0.y - 0.25, 0.012)),
           Vector((s0.x * 0.6 + e.x * 0.4 + 0.15, s0.y * 0.5 + e.y * 0.5, 0.012)), Vector((e.x, e.y, 0.012))]
    G.tube(None, [tuple(p) for p in pts], 0.0045, MT.matte('#3a3f46' if c is c1 else '#2f9aa0', 0.6), c.name + '_cable2')
if night:
    RU.area('moon', (2.5, -1.0, 2.0), (0, 0.5, 0.8), 120, 1.5, (0.55, 0.65, 1.0))
    RU.area('fill', (-1.0, -2.5, 1.6), (0, 0.5, 0.8), 8, 3.0, (1.0, 0.72, 0.48))
else:
    RU.area('window_key', (-2.4, -1.0, 2.3), (0, 0.6, 0.7), 260, 1.2, (1.0, 0.8, 0.58))
    RU.area('fill', (1.4, -2.6, 1.4), (0, 0.5, 0.8), 45, 3.0, (1.0, 0.86, 0.7))
RU.camera((-0.55, -2.15, 1.0), (0.12, 0.45, 0.85), lens=30, fstop=5.6, focus=(0.0, 0.25, 0.8))
RU.render(os.path.join(LIB, 'out', 'living_%s.png' % ('night' if night else 'day')))
print('DONE %.1fs' % (time.time() - T0))
