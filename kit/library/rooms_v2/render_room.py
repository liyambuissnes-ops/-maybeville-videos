"""Render ONE room still (540x960, Cycles GPU) (rooms only; env PEOPLE=1 adds the two kit characters for scale).
  blender -b --factory-startup -P kit/library/rooms_v2/render_room.py -- <room_key> [variant] [out.png]
env SAMPLES (default 56), SAVEBLEND=path.blend to save instead of render."""
import sys, os, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.dirname(HERE)
for p in (LIB, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
key = a[0]; variant = a[1] if len(a) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
import light_presets as LP, registry as REG, rk
import render_util as RU
info = REG.get(key)
variant = variant or info['variants'][0]
out = a[2] if len(a) > 2 else os.path.join(HERE, 'stills', '%02d_%s_%s.png' % (info['n'], key, variant))
LP.render_setup(samples=int(os.environ.get('SAMPLES', '56')))
mod = importlib.import_module(info['module'])
spec = getattr(mod, 'build_' + key)(variant)
rk.finish_pose()
preset = spec.get('preset') or info['presets'].get(variant, variant)
LP.apply(preset, spec['L'])
cam = spec['cam']
rk.camera(cam[0], cam[1], lens=cam[2], fstop=spec.get('fstop', 4.0), focus=spec.get('focus'))
for o in bpy.context.scene.objects:
    if o.type == "LIGHT": print("LIGHT", o.name, o.data.type, round(o.data.energy, 1))
T1 = time.time()
RU.render(out)
print('BUILD %.1fs RENDER %.1fs TOTAL %.1fs -> %s' % (T1 - T0, time.time() - T1, time.time() - T0, out))
