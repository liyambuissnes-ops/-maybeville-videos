"""shared bits for room scripts: arg parsing, setup, day/night lights, camera+render"""
import sys, os, math, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
night = '--' in sys.argv and 'night' in sys.argv[sys.argv.index('--'):]
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU


def start(name):
    RU.setup(samples=int(os.environ.get('SAMPLES', '48')), w=540, h=1170)
    RU.world('#2a1a10' if not night else '#0c1222', 0.15)


def lights(day_fill=60, night_fill=12):
    """reel look: warm key from the side + weak fill (day); night = the room's own lamps + a whisper of fill"""
    if night:
        RU.area('fill', (1.5, -2.6, 1.6), (0, 0.5, 0.8), night_fill * 0.4, 3.0, (1.0, 0.72, 0.48))
    else:
        RU.area('key', (-2.2, -1.2, 2.2), (0, 0.4, 0.8), day_fill * 2.2, 1.0, (1.0, 0.82, 0.6))
        RU.area('fill', (1.5, -2.6, 1.6), (0, 0.5, 0.8), day_fill * 0.35, 3.0, (1.0, 0.86, 0.7))


def shoot(name, cam, aim, lens=26, focus=None):
    RU.camera(cam, aim, lens=lens, fstop=5.6, focus=focus or aim)
    RU.render(os.path.join(LIB, 'out', '%s_%s.png' % (name, 'night' if night else 'day')))
    print('DONE %.1fs' % (time.time() - T0))
