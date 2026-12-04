"""Check render: one sheet per prop group.  blender -b --factory-startup -P checks/props_sheet.py -- GROUP
GROUP = lights | furniture | decor | small"""
import sys, os, math, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
grp = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'furniture'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, props as P, mats as MT, geo as G

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=1600, h=900)
RU.world('#8a735e', 0.5)
fl = bpy.data.meshes.new('floor'); fl.from_pydata([(-8, -4, 0), (8, -4, 0), (8, 4, 0), (-8, 4, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new('floor', fl); bpy.context.scene.collection.objects.link(fo); fl.materials.append(MT.planks())
wl = bpy.data.meshes.new('wall'); wl.from_pydata([(-8, 1.2, 0), (8, 1.2, 0), (8, 1.2, 4), (-8, 1.2, 4)], [], [(0, 1, 2, 3)])
wo = bpy.data.objects.new('wall', wl); bpy.context.scene.collection.objects.link(wo); wl.materials.append(MT.solid('#e9d8b8', 0.9))
cam_h, look_z, ortho = 1.0, 0.9, 7.6
if grp == 'lights':
    P.floor_lamp('fl', (-3.0, 0.4, 0)); P.table_lamp('tl', (-1.8, 0.4, 0))
    P.wall_lamp('wl', (-0.8, 1.19, 1.5)); P.ceiling_lamp('cl', (0.4, 0.3, 2.6))
    P.string_lights('sl', (1.2, 1.1, 2.2), (3.4, 1.1, 2.2))
    P.fluorescent_tube('ft', (2.3, 0.3, 2.65))
    cam_h, look_z, ortho = 1.3, 1.3, 7.8
elif grp == 'furniture':
    P.couch('couch', (-2.6, 0.5, 0)); P.armchair('arm', (-0.9, 0.5, 0), rot=15)
    P.bed('bed', (0.6, 0.0, 0), rot=0, width=1.0, length=1.9)
    P.crib('crib', (2.4, 0.6, 0)); P.rocking_chair('rock', (3.9, 0.5, 0), rot=-20)
    P.table_set('table', (-2.2, -1.9, 0), chairs=2)
    P.shelves('shelves', (-0.3, 1.0, 0)); P.tv_stand('tv', (1.4, -1.6, 0)); P.workbench('bench', (3.7, -1.5, 0), w=1.2)
    cam_h, look_z, ortho = 3.2, 0.5, 9.5
elif grp == 'decor':
    for i, pk in enumerate(('landscape', 'sunset', 'family')):
        P.picture_frame('pf%d' % i, (-3.4 + i * 0.6, 1.19, 1.5), picture=pk, w_=0.4, h_=0.3)
    P.wall_clock('clock', (-1.4, 1.17, 1.6))
    P.window('win', (0.2, 1.2, 1.4), sky='golden', w=0.9, h=1.0)
    P.curtains('cur', (0.2, 1.05, 2.05), width=1.2, height=1.25, col='#d96c4e')
    P.door('door', (2.0, 1.2, 0), open_deg=0); P.plant('plant', (-3.2, 0.5, 0), size=1.4)
    P.rug_braided('rug', (-1.0, -0.4, 0), rx=1.0, ry=0.65)
    P.books('books', (3.0, 0.6, 0), count=9)
    cam_h, look_z, ortho = 1.4, 1.1, 7.6
else:
    P.phone('phone', (-3.4, 0, 0.12)); P.controller('ctrl', (-2.8, 0, 0.1), cable_to=(-2.2, 0.8, 0.45))
    P.tv('tv', (-1.8, 0.7, 0), w=0.8)
    P.toys('toys', (-3.4, -1.2, 0))
    P.plate_food('plate', (-0.6, -0.3, 0)); P.mug('mug', (-0.25, -0.3, 0)); P.cake('cake', (0.3, -0.3, 0))
    P.shopping_cart('cart', (1.6, 0.4, 0)); P.groceries('groc', (1.6, 0.4, 0.46), n=8, spread=(0.6, 0.3))
    P.bike('bike', (3.2, 0.3, 0))
    P.tools_pegboard('peg', (0.2, 1.18, 1.3), w=1.4, h=0.9)
    cam_h, look_z, ortho = 2.0, 0.6, 8.2
RU.area('key', (-3, -5, 4.5), (0, 0, 0.8), 1500, 5.0, (1, 0.86, 0.7))
RU.area('fill', (4, -4, 2.5), (0, 0, 0.8), 700, 5.0, (0.95, 0.9, 0.85))
c = RU.camera((0.3, -9, cam_h + 1.5), (0.3, 0, look_z), lens=50)
c.data.type = 'ORTHO'; c.data.ortho_scale = ortho
t1 = time.time()
RU.render(os.path.join(LIB, 'out', 'props_%s.png' % grp))
print('BUILD %.1fs RENDER %.1fs' % (t1 - T0, time.time() - t1))
