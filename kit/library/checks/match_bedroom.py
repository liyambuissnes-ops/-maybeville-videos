"""Kid bedroom v2 (no clay), day / night. blender -b --factory-startup -P checks/match_bedroom.py [-- night]"""
import sys, os, math, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
T0 = time.time()
night = '--' in sys.argv and 'night' in sys.argv[sys.argv.index('--'):]
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO, props as P
import tex2 as TX
from palette import CLOTH, HAIR, SKIN

RU.setup(samples=int(os.environ.get('SAMPLES', '48')), w=540, h=1170)
RU.world('#2a1a10' if not night else '#0c1222', 0.15)
R = G.root('kid_bedroom')
WY = 1.4
wp = MT.wallpaper('#e9d3a8', '#dcc192', kind='stripes', freq=10.0, name='kid_wallpaper')
G.box(R, 'wall_back', (6, 0.1, 3.2), wp, (0, WY + 0.05, 1.6))
G.box(R, 'wall_left', (0.1, 5, 3.2), wp, (-1.9, -1.0, 1.6))
G.box(R, 'wainscot', (6, 0.02, 0.9), MT.matte('#3f6b4e', 0.75), (0, WY - 0.01, 0.45))
G.box(R, 'chair_rail', (6, 0.035, 0.04), MT.matte('#efe6d2', 0.6), (0, WY - 0.02, 0.91), bevel=0.004)
G.box(R, 'ceiling', (8, 7, 0.05), MT.matte('#efe6d2', 0.9), (0, 0, 2.95))
G.box(R, 'floor', (8, 7, 0.02), TX.floor_boards('#8a5a34', '#a8723f'), (0, 0, -0.01))
P2.baseboard2(R, -3, 3, WY - 0.02)
P2.window2(R, 0.75, 1.55, WY, w=0.9, h=1.0, night=night, curtain='#3f6b9a')
P2.frame2('frame_bed', (-0.95, WY, 1.65), 0, None, w_=0.36, h_=0.28, picture='landscape', seed=7)
P2.wall_shelf2('shelf', (-1.0, WY, 1.25), 0, None, w=0.6, books=5, seed=8)
P2.switch2(R, 1.5, 1.15, WY - 0.02)
# bed: head against the back wall, foot towards the camera
P2.bed2('bed', (-0.95, WY - 2.05, 0), 0, None, w=0.95, L=2.0, quilt='#c4532f', pattern='gingham', tucked=night)
P2.nightstand2('ns', (-0.1, WY - 0.3, 0), 0, None, on=night, power=25)
P2.dresser2('dresser', (1.35, WY - 0.25, 0), 0, None)
P2.toy_box2('toys', (0.95, -0.2, 0), -20, None)
P2.rug2('rug', (0.3, -0.6, 0), 0, None, w=1.5, d=1.0, colour='#3f6b9a', round_=True)
kid = PP.build_person('kid', 'kid', 'short', 'pajamas', skin=SKIN['tan'], colors=dict(top='#7fa6d6', bottom='#7fa6d6', shoes='socks', sock='#e9e2d2'),
                      hair_col=HAIR['brown'], expr='eyes_closed' if night else 'smile', loc=(0.3, -0.6, 0))
PO.relax(kid)
if night:
    MO.lie_asleep(kid, 1, 10, (-0.95, WY - 1.3, 0.55), yaw=0)
else:
    MO.idle(kid, 1, 10, head=False); MO.wave(kid, 1, 30, side='r')
bpy.context.scene.frame_set(9)
if night:
    RU.area('fill', (1.5, -2.6, 1.6), (0, 0.5, 0.8), 15, 3.0, (1.0, 0.72, 0.48))
    RU.area('moon', (0.75, WY + 1.2, 2.0), (0.0, 0.0, 0.6), 80, 1.0, (0.5, 0.62, 1.0))
    G.point_light(R, 'nightlight', (1.45, WY - 0.05, 0.3), 6, (1.0, 0.65, 0.35), 0.03)
else:
    RU.area('fill', (1.5, -2.6, 1.6), (0, 0.5, 0.8), 45, 3.0, (1.0, 0.86, 0.7))
RU.camera((0.55, 0.0, 1.55) if night else (0.9, -2.9, 1.45), (-1.0, 1.0, 0.62) if night else (-0.2, 0.2, 0.7), lens=26, fstop=5.6, focus=(-0.95, 1.15, 0.65) if night else (-0.3, -0.2, 0.6))
RU.render(os.path.join(LIB, 'out', 'bedroom_%s.png' % ('night' if night else 'day')))
print('DONE %.1fs' % (time.time() - T0))
