"""Hallway v2 (no clay): long view down the hall, pencil height marks on the door frame, coat hooks, runner,
stairs at the end, night light. blender -b --factory-startup -P checks/match_hallway.py [-- night]"""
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
R = G.root('hallway')
HW = 1.3                                                        # hall width (x from -0.65 to 0.65), runs along +Y
wp = MT.wallpaper('#e7cf9f', '#d9bd86', kind='stripes', freq=9.0, name='hall_wallpaper')
G.box(R, 'wall_l', (0.1, 7, 3.0), wp, (-HW / 2 - 0.05, 2.0, 1.5))
for (y0, y1, z0, z1) in ((-1.5, 0.775, 0, 3.0), (1.625, 5.5, 0, 3.0), (0.775, 1.625, 2.05, 3.0)):
    G.box(R, 'wall_r', (0.1, y1 - y0, z1 - z0), wp, (HW / 2 + 0.05, (y0 + y1) / 2, (z0 + z1) / 2))
G.box(R, 'wall_end', (HW + 0.2, 0.1, 3.0), wp, (0, 5.5, 1.5))
G.box(R, 'ceiling', (HW + 0.2, 7, 0.05), MT.matte('#efe6d2', 0.9), (0, 2.0, 3.0))
G.box(R, 'floor', (HW + 0.2, 7, 0.02), TX.floor_boards('#8a5a34', '#a8723f'), (0, 2.0, -0.01))
for sx in (-1, 1):
    for (y0, y1) in (((-1.5, 5.5),) if sx < 0 else ((-1.5, 0.73), (1.67, 5.5))):
        G.box(R, 'wainscot', (0.02, y1 - y0, 0.9), MT.matte('#3f6b4e', 0.75), (sx * (HW / 2 - 0.01), (y0 + y1) / 2, 0.45))
        G.box(R, 'chair_rail', (0.035, y1 - y0, 0.04), MT.matte('#efe6d2', 0.6), (sx * (HW / 2 - 0.02), (y0 + y1) / 2, 0.91), bevel=0.004)
P2.runner2('runner', (0, 1.6, 0), 0, None, w=0.7, L=3.4)
P2.stairs2('stairs', (0.08, 3.1, 0), 0, None, w=0.8, n=9, wood='#6a4024', stringer='#f2ead8')
# right wall: a bedroom door with the pencil marks on its frame (door frame faces -X, so build in a rotated root)
D = G.root('door_r', (HW / 2, 1.2, 0), -90)
P2.door_opening2(D, 0, 0.0, 0.85, 2.05, light=not night)
P2.height_marks2(D, 0.62, 0.0)
P2.switch2(D, -0.6, 1.15, 0.0)
# left wall: coat hooks + frames + night light
H = G.root('wall_left_items', (-HW / 2, 1.6, 0), 90)
hk = P2.coat_hooks2('hooks', (0, 0, 1.6), 0, None, w=0.9); hk.parent = H; hk.location = (0, 0, 1.6)
P2.night_light2(H, 1.2, 0.3, 0.0, on=night)
for i, (y, pic) in enumerate(((-1.2, 'family'), (2.0, 'landscape'))):
    f = P2.frame2('hall_frame%d' % i, (0, 0, 1.55), 0, None, w_=0.35, h_=0.45, picture=pic, seed=11 + i)
    f.parent = H; f.location = (y, 0, 1.55)
P2.pendant2('hall_pendant', (0, 2.4, 3.0), 0, None, shade='#efe6d2', drop=0.35, power=45 if night else 15)
kid = PP.build_person('kid', 'kid', 'pigtails', 'dress', skin=SKIN['tan'], colors=dict(top='#c4532f', shoes='kid', shoe=CLOTH['mustard'], tie='#e8b23a'),
                      hair_col=HAIR['brown'], expr='grin', loc=(0.42, 1.25, 0))
kid.arm.rotation_euler.z = math.radians(-90)
PO.relax(kid); MO.look_at(kid, 1, (0.6, 1.0, 0.4), dur=1)
dad = PP.build_person('dad', 'man', 'short', 'tartan_shirt', skin=SKIN['tan'], colors=dict(bottom=CLOTH['denim'], shoes='dark'),
                      hair_col=HAIR['black'], expr='smile', loc=(-0.05, 0.75, 0))
dad.arm.rotation_euler.z = math.radians(-60)
PO.relax(dad); MO.point(dad, 1, (0.65, 1.25, 1.1), dur=1, hold=2)
bpy.context.scene.frame_set(3)
if night:
    RU.area('fill', (0.0, -2.0, 1.6), (0, 1.5, 1.0), 10, 1.5, (1.0, 0.72, 0.48))
else:
    RU.area('fill', (0.0, -2.0, 1.8), (0, 1.5, 1.0), 60, 1.5, (1.0, 0.86, 0.7))
    RU.area('stair_window', (0.0, 4.6, 2.6), (0.2, 3.0, 0.5), 120, 0.8, (1.0, 0.85, 0.62))
RU.camera((-0.3, -1.6, 1.25), (0.05, 2.0, 1.0), lens=22, fstop=5.6, focus=(0.2, 1.1, 1.0))
RU.render(os.path.join(LIB, 'out', 'hallway_%s.png' % ('night' if night else 'day')))
print('DONE %.1fs' % (time.time() - T0))
