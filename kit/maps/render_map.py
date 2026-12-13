"""Render a silk-camera map: frames + MP4 (Blender only, no ffmpeg).
  blender -b --factory-startup -P kit/maps/render_map.py -- map_beach OUT_DIR [--test] [--still F]
--test = 540x960, 12 samples, every 2nd frame doubled (fast look check). Default = 1080x1920, 32 samples, all 192 frames.
--still F = render only frame F to OUT_DIR/still.png."""
import sys, os, importlib
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_common as M
import render_util as RU

a = sys.argv[sys.argv.index('--') + 1:]
NAME, OUT = a[0], os.path.abspath(a[1])
TEST = '--test' in a
STILL = int(a[a.index('--still') + 1]) if '--still' in a else 0
if '--light' in a:                       # lighting variant, e.g. --light shade (low warm sun, long shadows)
    os.environ['MAP_LIGHT'] = a[a.index('--light') + 1]
os.makedirs(OUT, exist_ok=True)

for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
mod = importlib.import_module(NAME)
spec = mod.build()
RU.setup(samples=12 if TEST else 32, w=540 if TEST else 1080, h=960 if TEST else 1920)
sc = bpy.context.scene
sc.view_settings.view_transform = 'AgX'
try:
    RU.reel_look()
except Exception as e:
    print('reel_look skipped', e)
M.camera_glide(spec['cam'], lens=spec.get('lens', 28))
sc.frame_start, sc.frame_end = 1, spec['cam'][-1][0]
print('MAP', NAME, getattr(mod, 'TITLE', ''), 'objects', len(sc.objects))

if STILL:
    sc.frame_set(STILL); sc.render.filepath = os.path.join(OUT, 'still.png'); bpy.ops.render.render(write_still=True)
    print('STILL', sc.render.filepath); sys.exit(0)

fr = os.path.join(OUT, 'frames'); os.makedirs(fr, exist_ok=True)
sc.frame_step = 2 if TEST else 1
sc.render.filepath = os.path.join(fr, 'f_####')
bpy.ops.render.render(animation=True)
if TEST:   # fill skipped frames with the previous one so the MP4 keeps real timing
    import shutil
    for f in range(2, sc.frame_end + 1, 2):
        src = os.path.join(fr, 'f_%04d.png' % (f - 1))
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(fr, 'f_%04d.png' % f))
print('FRAMES', fr)
