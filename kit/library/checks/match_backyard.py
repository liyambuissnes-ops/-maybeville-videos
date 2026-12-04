"""Backyard (+ snow version): fence, tree, swing set, back door + steps, toys. -- night | -- snow"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
snow = 'snow' in sys.argv
RU.setup(samples=int(os.environ.get('SAMPLES', '48')), w=540, h=1170)
RU.world(('#c9d6e2' if snow else '#9cc3e0') if not night else '#1a2850', 0.6)
R = G.root('backyard'); HY = 3.5
sd = P2.siding('#e9dcc0')
G.box(R, 'house', (12, 0.1, 3.4), sd, (0, HY + 0.05, 1.7))
E = G.root('back_entry', (0, 0, 0.45))
P2.front_door2(E, -1.2, HY, colour='#c4532f', inside_light=night)
P2.window2(E, 0.6, 1.1, HY, w=1.1, h=1.0, night=night, curtain='#3f6b9a')
P2.porch_light2(E, -1.95, 1.75, HY, on=night)
G.box(R, 'deck', (2.4, 1.2, 0.45), TX.floor_boards('#9a6a3e', '#b9844f', board=0.11), (-0.6, HY - 0.6, 0.225), bevel=0.004)
for i in range(2):
    G.box(R, 'step', (1.0, 0.3, 0.04), MT.wood('#9a6a3e', '#b9844f', 14), (-1.2, HY - 1.35 - i * 0.3, 0.3 - i * 0.15), bevel=0.005)
gm = P2.grass(snow)
G.box(R, 'lawn', (16, 14, 0.04), gm, (0, -3, -0.02))
P2.fence2('fence_l', (-5.0, -4.0, 0), 90, None, L=7.5, h=1.3, picket=False, colour='#b98c52')
P2.fence2('fence_r', (4.5, -4.0, 0), 90, None, L=7.5, h=1.3, picket=False, colour='#b98c52')
P2.tree2('tree', (-3.4, 1.0, 0), 0, None, h=4.0, snow=snow)
P2.tree2('tree2', (3.6, 2.2, 0), 0, None, h=3.2, snow=snow)
# swing set (A-frame, two swings)
met = MT.metal('#c4532f', 0.45)
for sx in (-1, 1):
    for sy in (-1, 1):
        G.rod(R, (2.0 + sx * 1.1, -0.4 + sy * 0.6, 0), (2.0 + sx * 1.1, -0.4, 2.1), 0.035, met, 'swing_leg', seg=10)
G.rod(R, (0.9, -0.4, 2.1), (3.1, -0.4, 2.1), 0.04, met, 'swing_bar', seg=10)
for x in (1.5, 2.5):
    for dx in (-0.18, 0.18):
        G.rod(R, (x + dx, -0.4, 2.08), (x + dx, -0.4, 0.5), 0.006, MT.metal('#9ea3a8', 0.4), 'chain', seg=6)
    G.box(R, 'swing_seat', (0.42, 0.16, 0.03), MT.matte('#f2c94c', 0.6), (x, -0.4, 0.49), bevel=0.01)
G.ball(R, 'ball', 0.11, MT.matte('#3f6b9a', 0.6), (0.4, -1.6, 0.11), seg=16, rings=10)
k1 = PP.build_person('k1', 'kid', 'pigtails', 'jacket' if snow else 'tshirt_shorts', skin=SKIN['tan'], colors=dict(top='#c4532f', print='none', bottom=CLOTH['navy'], shoes='kid', shoe=CLOTH['mustard'], tie='#e8b23a'), hair_col=HAIR['brown'], expr='laugh' if not night else 'smile', loc=(0.9, -1.4, 0))
k1.arm.rotation_euler.z = math.radians(-25); PO.relax(k1)
if snow:
    MO.wave(k1, 1, 30, side='r')
    G.ball(R, 'snow_b', 0.3, MT.matte('#f4f7f9', 0.8), (-0.6, -0.9, 0.27), seg=16, rings=10)
    G.ball(R, 'snow_m', 0.22, MT.matte('#f4f7f9', 0.8), (-0.6, -0.9, 0.68), seg=16, rings=10)
    G.ball(R, 'snow_h', 0.15, MT.matte('#f4f7f9', 0.8), (-0.6, -0.9, 0.98), seg=16, rings=10)
    G.cyl(R, 'snow_nose', 0.025, 0.12, MT.matte('#e8862f', 0.6), (-0.6, -1.02, 0.98), rot=(math.radians(90), 0, 0), r2=0.004, seg=8)
    for sx in (-1, 1):
        G.ball(R, 'snow_eye', 0.018, MT.matte('#1f1c1a', 0.6), (-0.6 + sx * 0.05, -1.03, 1.03), seg=8, rings=6)
    G.torus(R, 'snow_scarf', 0.15, 0.035, MT.knit('#c4322a', name='scarf_knit'), (-0.6, -0.9, 0.86), seg=20, rseg=6)
else:
    MO.jump(k1, 1); bpy.context.scene.frame_set(14)
bpy.context.scene.frame_set(14 if not snow else 10)
if night:
    RU.area('fill', (2.0, -6.0, 3.0), (0, 1.0, 1.0), 120, 4.0, (0.55, 0.65, 1.0))
else:
    RU.area('sun', (-5.0, -6.0, 7.0), (0, 1.0, 0.5), 1300 if not snow else 900, 4.0, (1.0, 0.9, 0.72) if not snow else (0.92, 0.95, 1.0))
shoot('backyard_snow' if snow else 'backyard', (1.6, -5.2, 1.5), (0.0, 0.6, 1.1), lens=24, focus=(0.9, -1.4, 0.9))
