"""Grandma's house: floral wallpaper, china hutch, old TV, armchair + doily table, wall clock. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('grandma'); R = G.root('grandma_house'); WY = 1.4
P2.room_shell2(R, MT.wallpaper('#e9d6b6', '#c97f6a', kind='dots', freq=14.0, name='grandma_wallpaper'), TX.floor_boards('#6a4024', '#7f4f2c'), WY, wainscot='#8a5530')
P2.window2(R, 0.2, 1.65, WY, w=0.9, h=1.0, night=night, curtain='#c97f6a')
P2.china_hutch2('hutch', (-1.2, WY - 0.26, 0), 0, None)
P2.crt_tv2('tv', (1.3, WY - 0.6, 0), -25, None, on=True)
P2.armchair2('chair', (-0.2, -0.3, 0), 20, None, colour='#7a3b52')
P2.doily_table2('doily', (0.55, 0.2, 0), 0, None)
P2.wall_clock2(R, 1.1, 2.15, WY)
P2.rug2('rug', (0.1, -0.5, 0), 0, None, w=2.2, d=1.5, colour='#7a3b52', border='#e9d6b6', round_=True)
P2.frame2('portrait', (-0.45, WY, 1.7), 0, None, w_=0.3, h_=0.4, picture='family', moulding='#c9a45a', seed=40)
gma = PP.build_person('grandma', 'grandma', 'bun', 'cardigan', skin=SKIN['light'], colors=dict(top='#7a9a6a', bottom='#5a4a6a', shoes='slippers'), hair_col=HAIR['white'], expr='smile', loc=(-0.2, -0.3, 0))
PO.relax(gma); MO.sit_chair(gma, 1, (-0.094, -0.591, 0.43), yaw=20, dur=1)
kid = PP.build_person('kid', 'kid', 'pigtails', 'sweater', skin=SKIN['light'], colors=dict(top='#f2c94c', print='none', bottom=CLOTH['denim'], shoes='kid', shoe='#c4532f', tie='#c4532f'), hair_col=HAIR['auburn'], expr='grin', loc=(0.7, -0.15, 0))
kid.arm.rotation_euler.z = math.radians(60); PO.relax(kid); MO.look_at(kid, 1, (-0.1, -0.55, 1.0), dur=1)
bpy.context.scene.frame_set(6)
lights(day_fill=55, night_fill=10)
P2.floor_lamp2('lamp', (-0.95, 0.35, 0), 0, None, on=True, power=45 if night else 12)
shoot('grandma', (1.9, -2.5, 1.35), (-0.3, 0.1, 0.8))
