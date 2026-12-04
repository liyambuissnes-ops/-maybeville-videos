"""Bunk room (siblings): bunk bed, desk, posters, rug. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('bunk'); R = G.root('bunk_room'); WY = 1.4
P2.room_shell2(R, TX.plaster('#7fa6c4', amount=0.1), TX.floor_boards('#8a5a34', '#a8723f'), WY, wainscot='#efe6d2')
P2.window2(R, 0.6, 1.6, WY, w=0.85, h=0.95, night=night, curtain='#f2c94c')
P2.bunk_bed2('bunk', (-1.35, WY - 2.05, 0), 0, None)
P2.desk2('desk', (0.75, WY - 0.6, 0), 0, None, on=night)
P2.rug2('rug', (0.2, -0.4, 0), 0, None, w=1.4, d=0.9, colour='#c4532f')
P2.toy_box2('toys', (1.4, -0.6, 0), -30, None, colour='#2f5a3a')
for i, (x, pic) in enumerate(((-0.35, 'cartoon'), (1.4, 'sunset'))):
    P2.frame2('poster%d' % i, (x, WY, 1.75), 0, None, w_=0.4, h_=0.55, picture=pic, moulding='#2b2522', seed=20 + i)
P2.switch2(R, -0.75, 1.15, WY - 0.02)
a = PP.build_person('top', 'kid', 'curly', 'pajamas', skin=SKIN['brown'], colors=dict(top='#c4532f', bottom='#c4532f', shoes='socks', sock='#e9e2d2'), hair_col=HAIR['black'], expr='grin', loc=(-1.35, -0.2, 1.4))
PO.relax(a); MO.sit_cross_legged(a, 1, (-1.35, WY - 1.05, 1.46), yaw=20, dur=1)
b = PP.build_person('bot', 'kid', 'bowl', 'pajamas', skin=SKIN['brown'], colors=dict(top='#3f6b9a', bottom='#3f6b9a', shoes='socks', sock='#e9e2d2'), hair_col=HAIR['black'], expr='smile', loc=(0.1, -0.5, 0))
b.arm.rotation_euler.z = math.radians(-20); PO.relax(b); MO.wave(b, 1, 30, side='r')
bpy.context.scene.frame_set(10)
lights()
shoot('bunk', (1.0, -3.0, 1.5), (-0.3, 0.3, 0.9))
