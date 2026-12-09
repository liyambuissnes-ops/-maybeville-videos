"""Render the window-view plates (Dec 9): real 3D outside scenes built from the rooms_v2 outdoor kit, used by
rk.view_mat as what you see through every window. One wide plate per look; each window shows a slice of it.
    blender -b --factory-startup -P kit/library/rooms_v2/tools/make_views.py -- [name ...]      (default: all)
-> rooms_v2/views/<name>.png  (garden_day, garden_golden, garden_dawn, garden_snow, garden_night, street_day, street_night)"""
import sys, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LIB = os.path.dirname(HERE)
for p in (LIB, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy
import rk, light_presets as LP, render_util as RU
import geo as G, mats as MT, props2 as P2
from rk import m

OUT = os.path.join(HERE, 'views')
PLATES = {   # name: (scene, preset, snow, night, extra light settings)
    'garden_day': ('garden', 'outdoor_sun', False, False, dict(sun_az=200, sun_el=40)),
    'garden_golden': ('garden', 'outdoor_golden', False, False, dict(sun_az=250, sun_el=8)),
    'garden_dawn': ('garden', 'outdoor_golden', False, False, dict(sun_az=110, sun_el=4)),
    'garden_snow': ('garden', 'snow', True, False, dict(sun_az=210, sun_el=18)),
    'garden_night': ('garden', 'outdoor_night', False, True, dict(sun_az=140)),
    'street_day': ('street', 'outdoor_sun', False, False, dict(sun_az=220, sun_el=38)),
    'street_night': ('street', 'outdoor_night', False, True, dict(sun_az=140)),
}


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)


def garden(snow, night):
    """back garden seen from a window: lawn, picket fence + flower bushes, a near tree, neighbours beyond, treeline"""
    rk.ground(rk.lawn(snow), 0, 10, w=80, d=40)
    if not snow:
        rk.grass_tufts(-6, 6, 1.0, 5.6, n=9000, seed=21)
    P2.fence2('v_fence', (-16, 6.0, 0), 0, None, L=32, h=1.0, colour='#efe4cc' if not snow else '#e6e2da')
    for k, x in enumerate((-7.5, -4.6, -1.2, 2.4, 5.8, 8.9)):
        rk.bush2('v_bush%d' % k, (x, 5.45, 0), r=0.55, flowers=None if snow else (('#e9573f', '#f6c453'), ('#f2b6c4', '#fbf8f1'))[k % 2], seed=k, snow=snow)
    for k, (x, y, h, kind, leaf) in enumerate(((-3.2, 3.8, 5.6, 'round', '#5a8a40'), (3.6, 8.5, 6.2, 'round', '#4f7a3a'),
                                              (9.0, 4.6, 5.0, 'round', '#6a9a48'), (-9.5, 7.5, 6.0, 'tall', '#5a8a40'),
                                              (0.8, 16.5, 6.5, 'round', '#5f8a44'))):
        rk.tree('v_tree%d' % k, (x, y, 0), 0, None, h=h, leaf=leaf, snow=snow, kind='bare' if snow else kind)
    for k, (x0, x1, y, col, roof) in enumerate(((-12.5, -7.0, 13.5, '#9fb8c8', '#3a3a44'), (-4.5, 1.0, 14.5, '#e2c896', '#6a3a2a'),
                                               (4.5, 10.0, 13.5, '#e8b8a0', '#5a3a2a'), (12.5, 18.0, 14.0, '#d9d0b0', '#4a3a3a'))):
        rk.neighbour('v_nb%d' % k, x0, x1, y, col=col, roof=roof, night=night, seed=k)
    rk.backdrop(26.0, x0=-40, x1=40, snow=snow, night=night, n=22)


def street(snow, night):
    """front window view across a quiet street: our sidewalk, the road, houses + street trees on the far side"""
    rk.ground(rk.lawn(snow), 0, -2.0, w=80, d=7.0)                 # our front lawn (y -5.5 .. 1.5)
    G.box(None, 'v_walk', (80, 1.5, 0.12), P2.concrete('#c9c2b4'), (0, 2.25, 0.06))
    G.box(None, 'v_curb', (80, 0.16, 0.14), m('#b9b4aa', 0.85), (0, 3.08, 0.06), bevel=0.012)
    P2.curb_sidewalk2(None, -40, 40, 11.0, walk_w=1.6, road_w=8.0)  # road y 3..11, far curb, strip + sidewalk
    rk.ground(rk.lawn(snow), 0, 26.5, w=80, d=26)                  # far lawns (y 13.5 .. 39.5)
    for k, x in enumerate((-13.0, -6.6, -0.2, 6.2, 12.6)):
        cols = (('#e2c896', '#7a3a2a'), ('#9fb8c8', '#3a3a44'), ('#e8b8a0', '#5a3a2a'), ('#d9d0b0', '#4a3a3a'), ('#c9a27a', '#6a3a2a'))[k]
        rk.neighbour('v_house%d' % k, x - 2.4, x + 2.4, 17.5, col=cols[0], roof=cols[1], night=night, seed=k)
        rk.path_slabs(x, 13.4, 17.3)
        rk.tree('v_stree%d' % k, (x + 3.2, 11.9, 0), 0, None, h=5.4, leaf=('#5a8a40', '#6a9a48', '#4f7a3a')[k % 3], snow=snow)
    P2.streetlight2('v_light', (1.5, 11.45, 0), 180, None, on=night, power=260)
    P2.car2('v_car', (-4.0, 9.8, 0), 180, None, colour='#2f6b9a')
    rk.mailbox('v_mail', (3.0, 1.7, 0), 0, col='#2f4f6f')
    rk.backdrop(32.0, x0=-40, x1=40, snow=snow, night=night, n=22)


def render(name):
    scene, preset, snow, night, kw = PLATES[name]
    clear()
    LP.render_setup(samples=48, w=1536, h=768)
    (garden if scene == 'garden' else street)(snow, night)
    cam = ((0.0, -1.0, 1.6), (0.0, 12.0, 1.9))
    L = dict(c=(0, 8, 1.5), size=(20, 20, 6), cam=cam[0], window=None, lamps=[], **kw)
    LP.apply(preset, L)
    rk.camera(cam[0], cam[1], lens=18, fstop=8.0, focus=(0, 8, 1.5))
    os.makedirs(OUT, exist_ok=True)
    RU.render(os.path.join(OUT, name + '.png'))
    print('PLATE', name)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for n in (args or list(PLATES)):
    render(n)
