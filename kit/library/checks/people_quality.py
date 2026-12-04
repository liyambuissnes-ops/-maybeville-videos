"""People quality test (Dec 4): reel-cover outfits under warm room light, tight camera. -> out/people_quality.png"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, tex2 as TX
from palette import CLOTH, HAIR, SKIN
RU.setup(samples=int(os.environ.get('SAMPLES', '64')), w=900, h=1170)
RU.world('#1a120c', 0.1)
R = G.root('room'); WY = 1.2
G.box(R, 'wall', (6, 0.1, 3.0), TX.wallpaper_motif('#e0a650', '#f6e7c8', '#7a4a2a'), (0, WY + 0.05, 1.5))
G.box(R, 'wainscot', (6, 0.02, 0.9), MT.matte('#2f4f6f', 0.7), (0, WY - 0.01, 0.45))
G.box(R, 'floor', (8, 7, 0.02), TX.floor_boards('#c0874e', '#8a5530'), (0, 0, -0.01))
mom = PP.build_person('mom', 'woman', 'long', 'cardigan', skin=SKIN['tan'], colors=dict(top='#c8a2d4', placket='#b48cc2', bottom=CLOTH['denim'], shoes='dark', belt='#d9472f'), hair_col=HAIR['dark_brown'], expr='smile', loc=(-0.38, 0.2, 0))
boy = PP.build_person('boy', 'kid', 'short', 'sweater', skin=SKIN['tan'], colors=dict(top='#9cc3e0', print='none', band='#1f2f4f', bottom='#3a3f46', shoes='kid', shoe='#f4efe6'), hair_col=HAIR['brown'], expr='surprised', loc=(0.42, -0.1, 0))
mom.arm.rotation_euler.z = math.radians(-12); boy.arm.rotation_euler.z = math.radians(30)
PO.relax(mom); PO.relax(boy)
MO.look_at(boy, 1, (-0.38, 0.2, 1.5), dur=1); MO.look_at(mom, 1, (0.42, -0.1, 1.0), dur=1)
bpy.context.scene.frame_set(3)
G.point_light(R, 'lamp', (-1.2, -0.6, 2.0), 160, (1.0, 0.75, 0.48), 0.3)
RU.area('window', (1.8, -1.0, 2.0), (0, 0.2, 1.0), 120, 1.2, (1.0, 0.9, 0.78))
RU.area('fill', (0, -3.0, 1.4), (0, 0, 1.0), 25, 3.0, (1.0, 0.85, 0.7))
RU.camera((0.05, -2.6, 1.25), (0.02, 0.1, 1.0), lens=40, fstop=3.2, focus=(0.0, 0.05, 1.1))
RU.render(os.path.join(LIB, 'out', 'people_quality.png'))
print('DONE %.1fs' % (time.time() - T0))
