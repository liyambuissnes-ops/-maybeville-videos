"""Car back seat: kid in a booster seat + sibling, seen from between the front seats. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('carseat'); R = G.root('car_scene')
P2.car_interior2('car_in', (0, 0, 0), 0, None, night=night)
P2.car_seat2('booster', (0.35, 0.5, 0.46), 0, None)
k1 = PP.build_person('k1', 'kid', 'pigtails', 'sweater', skin=SKIN['tan'], colors=dict(top='#c4532f', print='star', print_col='#f4efe6', bottom='#b8c0cc', shoes='kid', shoe=CLOTH['mustard'], tie='#e8b23a'), hair_col=HAIR['brown'], expr='sleepy' if night else 'grin', loc=(0.35, 0.6, 0))
PO.relax(k1); MO.sit_chair(k1, 1, (0.35, 0.42, 0.6), yaw=0, dur=1)
k2 = PP.build_person('k2', 'kid', 'short', 'hoodie', skin=SKIN['tan'], colors=dict(top='#3f6b9a', bottom=CLOTH['navy'], shoes='kid', shoe='#e9e2d2'), hair_col=HAIR['black'], expr='asleep' if night else 'smile', loc=(-0.35, 0.6, 0))
PO.relax(k2); MO.sit_chair(k2, 1, (-0.35, 0.36, 0.46), yaw=0, dur=1)
if night:
    MO.lean_on_shoulder(k2, k1, 1, dur=1, hold=2) if hasattr(MO, 'lean_on_shoulder') else None
bpy.context.scene.frame_set(4)
if night:
    RU.area('dash_glow', (0, -0.9, 0.9), (0, 0.6, 0.8), 6, 0.4, (0.6, 0.75, 1.0))
    RU.area('street', (1.4, 0.4, 1.1), (0, 0.5, 0.8), 25, 0.5, (1.0, 0.72, 0.42))
else:
    RU.area('fill', (0, -1.2, 1.1), (0, 0.6, 0.8), 40, 1.0, (1.0, 0.88, 0.72))
for ob in [o for o in bpy.data.objects if o.name.startswith(('front_back', 'front_headrest', 'seat_pocket'))]:
    ob.hide_render = True
shoot('carseat', (0.0, -1.1, 1.02), (0.0, 0.5, 0.78), lens=24, focus=(0.0, 0.45, 0.8))
