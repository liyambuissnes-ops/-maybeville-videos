"""Front door + porch v2 (no clay), day / night. blender -b --factory-startup -P checks/match_porch.py [-- night]"""
import sys, os, math, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
T0 = time.time()
night = '--' in sys.argv and 'night' in sys.argv[sys.argv.index('--'):]
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
from palette import CLOTH, HAIR, SKIN

RU.setup(samples=int(os.environ.get('SAMPLES', '48')), w=540, h=1170)
RU.world('#9cc3e0' if not night else '#101a36', 1.0 if not night else 0.35)
R = G.root('porch_scene')
DH = 0.45; WY = 1.6                                         # deck height, house wall face (y)
sd = P2.siding('#e9dcc0')
dx, dw, dh = 0.0, 0.95, 2.1
for (x0, x1, z0, z1) in ((-3.5, dx - dw / 2, 0, 4), (dx + dw / 2, 3.5, 0, 4), (dx - dw / 2, dx + dw / 2, DH + dh, 4)):
    G.box(R, 'house', (x1 - x0, 0.1, z1 - z0), sd, ((x0 + x1) / 2, WY + 0.05, (z0 + z1) / 2))
G.box(R, 'entry_dark', (dw, 0.05, dh), MT.matte('#3a2a1c', 0.9), (dx, WY + 0.6, DH + dh / 2))
P2.porch2('porch', (0, WY - 1.6, 0), 0, None, w=3.4, d=1.6, deck_h=DH)
E = G.root('entry', (0, 0, DH))
P2.front_door2(E, dx, WY, colour='#2f5a3a', open_=0.0, inside_light=night)
P2.window2(E, 1.15, 1.25, WY, w=0.8, h=1.0, night=night, curtain='#c4532f')
P2.porch_light2(E, -0.75, 1.75, WY, on=night, power=40)
P2.door_mat2(E, 0, WY - 0.35, 0.0)
P2.planter2('pl_l', (-1.2, WY - 0.3, DH), 0, None, flower='#f2c94c')
P2.planter2('pl_r', (-0.55, WY - 1.2, DH), 0, None, pot='#3f6b9a', flower='#e8475f')
P2.mailbox2('mail', (1.9, -1.0, 0), 0, None)
G.box(R, 'lawn', (12, 10, 0.02), MT.weave('#6f9a4a', 60.0, bump=0.6), (0, -3.0, -0.01))
G.box(R, 'path', (1.1, 4.0, 0.03), MT.tile_grout('#cfc2a8', '#9c8f78', 0.4), (0, -2.0, 0.0))
for i, (x, y, s) in enumerate(((-2.4, 0.6, 1.0), (2.6, 0.4, 0.8), (-3.2, -2.5, 1.3))):
    G.ball(R, 'bush', 0.45 * s, MT.matte('#3f7a46', 0.85, 0.08), (x, y, 0.3 * s), scale=(1.2, 1, 0.8), seg=16, rings=10)
kid = PP.build_person('kid', 'kid', 'short', 'hoodie', skin=SKIN['tan'], colors=dict(top='#c4532f', bottom=CLOTH['navy'], shoes='kid', shoe=CLOTH['mustard'], backpack=True),
                      hair_col=HAIR['dark_brown'], expr='grin', loc=(0.15, -0.9, 0))
kid.arm.rotation_euler.z = math.radians(160)
PO.relax(kid); MO.wave(kid, 1, 30, side='r')
bpy.context.scene.frame_set(10)
if night:
    RU.area('fill', (1.5, -4.0, 2.0), (0, 1.0, 1.0), 15, 3.0, (0.55, 0.65, 1.0))
else:
    RU.area('sun', (-3.0, -4.0, 5.0), (0, 1.0, 0.5), 900, 3.0, (1.0, 0.9, 0.72))
RU.camera((-0.9, -4.6, 1.35), (0.1, 0.4, 1.4), lens=26, fstop=5.6, focus=(0.15, -0.9, 1.0))
RU.render(os.path.join(LIB, 'out', 'porch_%s.png' % ('night' if night else 'day')))
print('DONE %.1fs' % (time.time() - T0))
