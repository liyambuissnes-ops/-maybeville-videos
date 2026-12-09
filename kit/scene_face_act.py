"""Dec 9 acting test for the calm faces (5 s, 540x960): one kid goes neutral -> worried -> sad -> small brave smile.
Shows the overlap (brows, then lids, then mouth), eased changes with a small overshoot, holds, uneven blinks + a
blink on each big change, eyes looking away when sad, and a head tilt / nod paired with each face (motions.act).
render:  blender -b --factory-startup -P kit/scene_face_act.py -- [FRAMES_DIR]
JCHECK=1 prints head pops instead of rendering."""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, 'library'); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(a[0]) if a else os.path.join(LIB, 'out', 'face_act', 'frames')
NF = 120
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, motions as MO, tex2 as TX

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=540, h=960)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF
RU.world('#2a1a10', 0.05)
kid = PP.build_person('kid', 'kid', 'pigtails', 'tshirt', colors=dict(top='#d9453a', print='none', bottom='#4d6fa8'), hair_col='#5a3220', expr='neutral')
bpy.context.view_layer.update()
v = kid.head.matrix_world.translation.copy()
# a quiet warm bedroom corner behind her
G.box(None, 'wall', (4, 0.1, 3.2), TX.plaster('#c98d5c', amount=0.12), (0, 1.3, 1.6))
G.box(None, 'wall_side', (0.1, 4, 3.2), TX.plaster('#b87e52', amount=0.12), (-1.6, 0, 1.6))
G.box(None, 'floor', (6, 6, 0.02), MT.weave('#8a5a3a', 140.0, bump=0.15), (0, 0, -0.01))
G.box(None, 'frame', (0.42, 0.03, 0.52), MT.matte('#6a4024', 0.6), (0.55, 1.24, v.z + 0.15))
G.box(None, 'frame_pic', (0.34, 0.02, 0.44), MT.matte('#e9c46a', 0.8), (0.55, 1.225, v.z + 0.15))
sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -0.35
RU.area('key', (v.x - 1.1, v.y - 1.2, v.z + 0.9), v, 120, 1.0, (1.0, 0.8, 0.58))
RU.area('fill', (v.x + 1.4, v.y - 1.4, v.z + 0.1), v, 35, 2.0, (0.75, 0.84, 1.0))
RU.area('rim', (v.x + 0.6, v.y + 1.0, v.z + 0.8), v, 40, 0.6, (1.0, 0.78, 0.55))
RU.camera((v.x + 0.1, v.y - 1.05, v.z + 0.02), (v.x, v.y, v.z - 0.09), lens=50, fstop=2.8, focus=(v.x, v.y - 0.12, v.z))

# ---------------------------------------------------------------- acting
MO.rest(kid, 1)
MO.act(kid, 1, 'neutral')
MO.act(kid, 26, 'worried')
MO.act(kid, 58, 'sad')
MO.act(kid, 92, 'brave_smile')
MO.blinks(kid, 1, NF, seed=4)
MO.idle(kid, 1, NF, seed=2, breath=1.0, sway=0.4)
MO.body_life(kid, 1, NF)
MO.install_face_handler()

if os.environ.get('JCHECK'):
    prev = []
    for f in range(1, NF + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        prev.append((kid.arm.matrix_world @ PO.pb(kid, 'Head').tail).copy())
    pops = [((prev[i + 1] - 2 * prev[i] + prev[i - 1]).length, i + 1) for i in range(1, len(prev) - 1)]
    pops.sort(reverse=True)
    for j, f in pops[:6]:
        print('HEADJERK frame %d %.4f' % (f, j))
    raise SystemExit

RU.reel_look()
os.makedirs(OUT, exist_ok=True)
t1 = time.time()
for f in ([int(x) for x in os.environ['FRAMES'].split(',')] if os.environ.get('FRAMES') else range(1, NF + 1)):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % f)
    bpy.ops.render.render(write_still=True)
n = len(os.environ['FRAMES'].split(',')) if os.environ.get('FRAMES') else NF
print('DONE build %.1fs render %.1fs (%.2f s/frame)' % (t1 - T0, time.time() - t1, (time.time() - t1) / n))
