"""Nursery v2 (no clay), day / night: crib + baby, rocking chair, dresser, mobile, night light.
night: dad leans over the crib.  day: mom rocks the baby by the window.
blender -b --factory-startup -P checks/match_nursery.py [-- night]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('nursery'); R = G.root('nursery')
WY = 1.4
wp = MT.wallpaper('#dcebf2', '#c9dde8', kind='stripes', freq=11.0, name='nursery_wallpaper')
G.box(R, 'wall_back', (6, 0.1, 3.0), wp, (0, WY + 0.05, 1.5))
G.box(R, 'wall_left', (0.1, 5, 3.0), wp, (-1.9, -1.0, 1.5))
G.box(R, 'wainscot', (6, 0.02, 0.85), MT.matte('#f2ead8', 0.7), (0, WY - 0.01, 0.425))
G.box(R, 'wainscot_l', (0.02, 5, 0.85), MT.matte('#f2ead8', 0.7), (-1.84, -1.0, 0.425))
G.box(R, 'chair_rail', (6, 0.035, 0.04), MT.matte('#e4d8c0', 0.6), (0, WY - 0.02, 0.86), bevel=0.004)
G.box(R, 'ceiling', (8, 7, 0.05), MT.matte('#f2ead8', 0.9), (0, 0, 2.85))
G.box(R, 'floor', (8, 7, 0.02), TX.floor_boards('#b07a48', '#c48d58'), (0, 0, -0.01))
P2.baseboard2(R, -3, 3, WY - 0.02)
P2.window2(R, 0.75, 1.5, WY, w=0.9, h=1.0, night=night, curtain='#e9b0a6')
P2.frame2('frame_a', (-1.25, WY, 1.75), 0, None, w_=0.3, h_=0.24, picture='landscape', seed=11)
P2.frame2('frame_b', (-0.75, WY, 1.85), 0, None, w_=0.24, h_=0.3, picture='flowers', seed=12)
P2.wall_clock2(R, 1.55, 2.05, WY - 0.02, r=0.12, rim='#8fb3d9', hour=3.0, minute=20.0)
P2.night_light2(R, 1.6, 0.3, WY - 0.02, on=night)
P2.string_lights2(R, (-1.85, WY - 0.06, 2.3), (-0.15, WY - 0.06, 2.35), n=12, droop=0.2, on=night)
P.crib('crib', (-1.0, 1.0, 0), 0, None, blanket='#f2b8b0')
P.rocking_chair('rocker', (1.15, 0.75, 0), -25, None, cushion='#e9b0a6')
P2.dresser2('dresser', (-1.55, -0.55, 0), 90, None)
P.toys('toys', (0.35, -0.35, 0), -20, None, which=('bear', 'blocks', 'duck'))
P2.rug2('rug', (0.1, -0.1, 0), 0, None, w=1.5, d=1.0, colour='#e9b0a6', border='#f6efe2', round_=True)
baby = PP.build_person('baby', 'baby', 'baby', 'onesie', skin=SKIN['tan'], colors=dict(pj1='#f6efe2', pj2='#9cc3e0'), hair_col=HAIR['brown'],
                       expr='asleep' if night else 'soft', loc=(-1.0, 1.0, 0.5))
PO.relax(baby)
if night:
    MO.lie_asleep(baby, 1, 10, (-1.0, 1.0, 0.52), yaw=0)
    dad = PP.build_person('dad', 'man', 'short', 'pajamas', skin=SKIN['tan'], colors=dict(pj1='#3f5f8a', pj2='#2f4a6e', shoes='socks', sock='#e9e2d2'),
                          hair_col=HAIR['brown'], expr='soft', loc=(-1.0, 0.45, 0), yaw_deg=180)
    PO.relax(dad); MO.lean_over(dad, 1, amount=1.1, dur=6, hold=10)
else:
    mom = PP.build_person('mom', 'woman', 'bob', 'sweater', skin=SKIN['tan'], colors=dict(top='#e9d8b8', bottom=CLOTH['gray'], shoes='socks', sock='#f4efe6'),
                          hair_col=HAIR['brown'], expr='smile', loc=(0.4, 0.3, 0), yaw_deg=-20)
    PO.relax(mom); MO.rock_baby(mom, baby, 1, 12)
bpy.context.scene.frame_set(9)
if night:
    RU.area('fill', (1.5, -2.6, 1.6), (0, 0.5, 0.8), 10, 3.0, (1.0, 0.72, 0.48))
    RU.area('moon', (0.75, WY + 1.2, 2.0), (-0.5, 0.5, 0.6), 70, 1.0, (0.5, 0.62, 1.0))
    G.point_light(R, 'nl_glow', (1.6, WY - 0.1, 0.32), 8, (1.0, 0.65, 0.35), 0.03)
else:
    RU.area('sun', (0.75, WY + 1.5, 2.2), (0.0, 0.0, 0.6), 260, 1.0, (1.0, 0.86, 0.66))
    RU.area('fill', (1.5, -2.6, 1.6), (0, 0.5, 0.8), 45, 3.0, (1.0, 0.86, 0.7))
if night:
    shoot('nursery', (0.6, -1.6, 1.55), (-0.85, 0.9, 0.85), lens=26, focus=(-0.95, 0.8, 0.9))
else:
    shoot('nursery', (0.2, -2.6, 1.35), (0.1, 0.6, 0.95), lens=26, focus=(0.4, 0.3, 1.1))
