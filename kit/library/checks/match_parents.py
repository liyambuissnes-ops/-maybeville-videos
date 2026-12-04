"""Parents' bedroom: double bed, nightstands with lamps, wardrobe, armchair, mirror. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('parents'); R = G.root('parents_room'); WY = 1.4
P2.room_shell2(R, MT.wallpaper('#c9d6c0', '#b9c9ae', kind='stripes', freq=7.0, name='sage_wallpaper'), TX.floor_boards('#7a4a2a', '#94592f'), WY)
P2.window2(R, 1.25, 1.6, WY, w=0.8, h=1.0, night=night, curtain='#c4532f')
P2.bed2('bed', (-0.45, WY - 2.1, 0), 0, None, w=1.55, L=2.05, quilt='#3f6b4e', quilt2='#efe6d2', pattern='plaid', kid=False, tucked=False)
for x in (-1.55, 0.65):
    P2.nightstand2('ns%d' % int(x * 10), (x, WY - 0.3, 0), 0, None, on=night, power=22)
P2.frame2('above_bed', (-0.45, WY, 1.65), 0, None, w_=0.8, h_=0.45, picture='landscape', seed=31)
P2.wardrobe2('wardrobe', (-1.45, -1.0, 0), 90, None)
P2.armchair2('armchair', (1.35, -0.4, 0), -35, None, colour='#c4532f')
P2.rug2('rug', (-0.45, -0.85, 0), 0, None, w=2.0, d=1.2, colour='#c4532f')
P2.mirror2(R, 1.6, 1.4, WY, w=0.4, h=0.7, frame='#c9a45a', oval=True)
P2.switch2(R, 0.25, 1.15, WY)
dad = PP.build_person('dad', 'man', 'short', 'pajamas', skin=SKIN['tan'], colors=dict(top='#3f6b9a', bottom='#3f6b9a', shoes='slippers'), hair_col=HAIR['black'], expr='sleepy' if night else 'smile', loc=(0.5, -0.9, 0))
dad.arm.rotation_euler.z = math.radians(-25); PO.relax(dad); MO.stretch_yawn(dad, 1) if not night else MO.idle(dad, 1, 10, head=False)
bpy.context.scene.frame_set(12)
lights()
shoot('parents', (1.1, -3.3, 1.55), (-0.3, 0.3, 0.9))
