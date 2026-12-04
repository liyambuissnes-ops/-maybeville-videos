"""STYLE TEST (Dec 4 reel study): night kitchen table under one warm pendant, tight camera, real textures, clutter.
blender -b --factory-startup -P checks/style_test.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P, tex2 as TX
from palette import CLOTH, HAIR, SKIN
RU.setup(samples=int(os.environ.get('SAMPLES', '64')), w=540, h=1170)
RU.world('#0d0806', 0.08)
R = G.root('kitchen_night'); WY = 1.1
G.box(R, 'wall_back', (6, 0.1, 3.0), TX.plaster('#a86a3e', amount=0.16), (0, WY + 0.05, 1.5))
G.box(R, 'wall_left', (0.1, 5, 3.0), TX.plaster('#9a5e36', amount=0.16), (-1.6, -1.0, 1.5))
G.box(R, 'floor', (8, 7, 0.02), TX.floor_boards('#9a6236', '#6a3e1e'), (0, 0, -0.01))
G.box(R, 'ceiling', (8, 7, 0.05), MT.matte('#5a4030', 0.9), (0, 0, 2.6))
# back: fridge with drawings + counter with kettle, green tile splash
P2.fridge2('fridge', (-1.05, WY - 0.36, 0), 0, None, colour='#ece6d8', magnets=False)
for i, (x, z, sd) in enumerate(((-1.18, 1.25, 1), (-0.95, 1.05, 2), (-1.12, 0.85, 3))):
    img = TX.kid_drawing(sd)
    G.plane(R, 'fridge_drawing', 0.16, 0.21, MT.image_mat('fd%d' % i, img, img.shape[1], img.shape[0], 0.9, alpha=False), (x, WY - 0.712, z), rot=(math.radians(90), 0, math.radians(3 - 4 * i)))
    G.cyl(R, 'magnet', 0.012, 0.008, MT.matte(('#e8475f', '#5fb0e8', '#f2c94c')[i], 0.5), (x, WY - 0.716, z + 0.1), rot=(math.radians(90), 0, 0), seg=10)
P2.counter2('counter', (0.35, WY - 0.31, 0), 0, None, w=1.4, colour='#6a4a32', top='#d9cdb4')
G.box(R, 'splash', (1.4, 0.012, 0.5), TX.tiles_square('#3f7a52'), (0.35, WY - 0.006, 1.17))
P2.kettle2('kettle', (0.0, WY - 0.3, 0.94), 0, None, colour='#c4322a')
P2.wall_shelf2('shelf', (0.55, WY, 1.65), 0, None, w=0.6, books=4, seed=5)
# the table: pine with strong grain, clutter of a mom making name labels late at night
T = G.root('table', (0.1, -0.35, 0))
top = TX.pine()
G.box(T, 'top', (1.3, 0.85, 0.045), top, (0, 0, 0.7375), bevel=0.006, seg=2)
G.box(T, 'apron', (1.18, 0.73, 0.09), TX.pine(seed=4), (0, 0, 0.67), bevel=0.003)
for sx in (-1, 1):
    for sy in (-1, 1):
        G.box(T, 'leg', (0.06, 0.06, 0.715), TX.pine(seed=6), (sx * 0.58, sy * 0.36, 0.3575), bevel=0.004)
z = 0.76; tx, ty = 0.1, -0.35
P2.crayon_box2(R, tx + 0.18, ty + 0.12, z, rot=0.2)
P2.marker2(R, tx + 0.42, ty + 0.05, z, rot=0.4, col='#7a3b52'); P2.marker2(R, tx + 0.45, ty + 0.0, z, rot=0.5, col='#e8f4f8')
P2.scissors2(R, tx - 0.3, ty - 0.25, z, rot=1.2)
P2.paper2(R, tx - 0.45, ty - 0.2, z, rot=0.15, col='#f2d36a')
P2.paper2(R, tx + 0.03, ty + 0.22, z, w=0.12, h=0.06, rot=-0.1)
P2.folder2(R, tx + 0.35, ty - 0.22, z, rot=-0.25, label='MIA')
P2.phone2(R, tx + 0.15, ty - 0.3, z + 0.009, rot=-0.3, on=True)
G.box(R, 'tape', (0.1, 0.025, 0.012), MT.matte('#c4322a', 0.5), (tx - 0.38, ty + 0.15, z + 0.006), rot=(0, 0, 0.3), bevel=0.006)
P2.chair2('chair', (0.1, 0.25, 0), 0, None, wood='#6a4024')
# warm pendant low over the table = the only real light
P2.pendant2('pendant', (0.1, -0.35, 2.6), 0, None, shade='#3a3330', drop=0.85, power=110, on=True)
mom = PP.build_person('mom', 'woman', 'bob', 'sweater', skin=SKIN['tan'], colors=dict(top='#d9476a', print='none', bottom=CLOTH['denim'], shoes='slippers'), hair_col=HAIR['dark_brown'], expr='soft', loc=(0.1, 0.25, 0))
PO.relax(mom); MO.sit_chair(mom, 1, (0.1, 0.12, 0.47), yaw=0, dur=1)
bpy.context.scene.frame_set(2)
for s, dx in (('l', 0.16), ('r', -0.1)):
    PO.hand_to(mom, s, (tx + dx, ty + 0.3, z + 0.035), frame=2)
    PO.curl(mom, s, 0.45, frame=2)
MO.look_at(mom, 2, (tx + 0.03, ty + 0.2, z), dur=1)
bpy.context.scene.frame_set(4)
RU.area('bounce', (0.8, -2.0, 1.4), (0.1, -0.3, 0.8), 6, 2.0, (1.0, 0.75, 0.5))
RU.camera((-0.45, -1.45, 1.05), (0.12, 0.0, 0.9), lens=34, fstop=2.8, focus=(0.1, 0.0, 0.95))
RU.render(os.path.join(LIB, 'out', 'style_test.png'))
print('DONE %.1fs' % (time.time() - T0))
