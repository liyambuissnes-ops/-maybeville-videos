"""Diner booth: two red booths facing over a table, milkshakes, condiments, window to the street, neon sign. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('diner'); R = G.root('diner'); WY = 1.0
P2.room_shell2(R, TX.plaster('#efe2c4', amount=0.06), P2._checker('#f4efe4', '#2b2826', 0.3), WY, left_x=-1.4, height=2.8, wainscot='#9fc4cf')
P2.window2(R, 0.0, 1.55, WY, w=1.6, h=0.9, night=night, panes=(3, 1))
P2.jukebox_sign2(R, -0.95, 2.25, WY, text='EAT')
P2.booth2('booth_back', (0.0, 0.6, 0), 0, None)
P2.diner_table2('table', (0.0, -0.18, 0), 0, None)
P2.milkshake2('shake1', (-0.2, -0.05, 0.76), 0, None, flavour='#f2b6c4')
P2.milkshake2('shake2', (0.25, -0.1, 0.76), 0, None, flavour='#8a5530')
P2.condiments2(R, 0.2, 0.08, 0.76)
P.plate_food('fries', (-0.05, -0.3, 0.76), 0, None, food='pancakes')
P2.pendant2('pendant', (0.0, -0.18, 2.8), 0, None, shade='#c4322a', drop=0.9, power=40 if night else 15)
dad = PP.build_person('dad', 'man', 'short', 'jacket', skin=SKIN['brown'], colors=dict(top='#2f5a3a', bottom=CLOTH['denim'], shoes='dark'), hair_col=HAIR['black'], expr='smile', loc=(0.3, 0.45, 0))
kid = PP.build_person('kid', 'kid', 'pigtails', 'sweater', skin=SKIN['brown'], colors=dict(top='#f2c94c', print='none', bottom=CLOTH['denim'], shoes='kid', shoe='#c4322a', tie='#c4322a'), hair_col=HAIR['black'], expr='grin', loc=(-0.3, 0.45, 0))
for p, x in ((dad, 0.32), (kid, -0.3)):
    PO.relax(p); MO.sit_chair(p, 1, (x, 0.43, 0.47), yaw=0, dur=1)
bpy.context.scene.frame_set(3)
lights(day_fill=60, night_fill=12)
shoot('diner', (0.55, -2.3, 1.35), (0.0, 0.3, 0.9), lens=24, focus=(0.0, 0.4, 0.9))
