"""Dec 8: sheet of the new hand-held items (props3). blender -b --factory-startup -P checks/props3_sheet.py -- OUT.png"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0] if a else 'props3_sheet.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, props3 as P3, geo as G, mats as MT
RU.setup(samples=32, w=2000, h=900)
RU.world('#e9dccb', 0.5)
G.box(G.root('floor'), 'floor', (6, 4, 0.02), MT.matte('#d8c3a5', 0.8), (0, 0.5, -0.01))
row1 = [('book', dict()), ('book', dict(open_=False)), ('laptop', dict()), ('bowl', dict()), ('bowl', dict(food='soup')),
        ('spoon', dict()), ('wooden_spoon', dict()), ('toothbrush', dict())]
row2 = [('box', dict()), ('ball', dict()), ('sandwich', dict()), ('ice_cream', dict()), ('apple', dict()), ('gift', dict()),
        ('backpack', dict()), ('umbrella', dict(r=0.3))]
for y, row, z0 in ((0.0, row1, 0.0), (0.7, row2, 0.0)):
    x = -1.45
    for i, (fn, kw) in enumerate(row):
        zz = 0.1 if fn == 'book' and kw.get('open_', True) else 0.0
        zz = 0.09 if fn == 'ball' else zz
        getattr(P3, fn)('%s_%d_%d' % (fn, int(y * 10), i), (x, y, zz), 0, **kw)
        x += 0.42
RU.area('key', (-1.5, -3, 2.6), (0, 0.3, 0.2), 600, 3); RU.area('fill', (2.5, -2.5, 1.6), (0, 0.3, 0.2), 220, 3)
RU.camera((0.0, -3.3, 1.7), (0, 0.35, 0.12), lens=34)
RU.render(os.path.join(LIB, 'out', out))
