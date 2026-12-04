"""Bathroom: tub, toilet, vanity, mirror, towel rail, tiles with grout. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('bathroom'); R = G.root('bathroom'); WY = 1.2
P2.room_shell2(R, TX.plaster('#a9cbc6', amount=0.08), MT.tile_grout('#f1ebe0', '#b9ad9c', 0.2), WY, left_x=-1.4, height=2.7, base=False)
tile = MT.tile_grout('#e9f0ec', '#a9b8b2', 0.15)
G.box(R, 'wall_tile', (7, 0.012, 1.2), tile, (0, WY - 0.006, 0.6))
G.box(R, 'wall_tile_l', (0.012, 6, 1.2), tile, (-1.394, WY - 3.0, 0.6))
G.box(R, 'tile_cap', (7, 0.03, 0.04), MT.matte('#3f6b9a', 0.5), (0, WY - 0.015, 1.21), bevel=0.004)
P2.tub2('tub', (-0.55, WY - 0.42, 0), 0, None, water=True)
P2.vanity2('vanity', (0.75, WY - 0.5, 0), 0, None)
P2.mirror2(R, 0.75, 1.55, WY, w=0.55, h=0.7, frame='#8a5530')
P2.toilet2('toilet', (1.6, WY - 0.75, 0), 0, None)
P2.towel_rail2(R, -0.6, 1.75, WY, towels=('#efb6c0', '#f2c94c'))
P2.window2(R, -0.55, 2.0, WY, w=0.6, h=0.45, night=night, panes=(2, 1))
P2.rug2('bathmat', (0.0, -0.3, 0), 0, None, w=0.7, d=0.45, colour='#f2c94c', border='#efe6d2')
P2.pendant2('light', (0.2, 0.0, 2.7), 0, None, shade='#efe6d2', drop=0.25, power=40 if night else 15)
kid = PP.build_person('kid', 'kid', 'curly', 'pajamas', skin=SKIN['brown'], colors=dict(top='#f2c94c', bottom='#f2c94c', shoes='socks', sock='#e9e2d2'), hair_col=HAIR['black'], expr='grin', loc=(0.6, -0.15, 0))
kid.arm.rotation_euler.z = math.radians(-160); PO.relax(kid); MO.idle(kid, 1, 10, head=False)
bpy.context.scene.frame_set(8)
lights()
shoot('bathroom', (0.9, -2.6, 1.5), (0.0, 0.5, 0.95))
