"""Clothes + shoes check sheets.  blender -b --factory-startup -P checks/clothes_sheet.py -- clothes|shoes"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
mode = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'clothes'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G
from palette import SKIN, HAIR, CLOTH
RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=1800, h=760 if mode == 'clothes' else 520)
RU.world('#6b4a32', 0.25)
R = G.root('room'); G.box(R, 'floor', (30, 8, 0.02), MT.planks(), (6, 0, -0.01)); G.box(R, 'wall', (30, 0.1, 4), MT.wallpaper('#e9b48a', '#e2a87c', 'stripes', 6), (6, 1.3, 2))
if mode == 'clothes':
    L = [('tartan_shirt', 'man', dict(bottom=CLOTH['denim'])), ('tshirt', 'kid', dict(top=CLOTH['warm_red'], print='star', print_col='#f4efe6', bottom=CLOTH['denim'])),
         ('tshirt', 'kid', dict(top=CLOTH['purple'], print='planet', print_col='#f4efe6', bottom=CLOTH['gray'])), ('sweater', 'woman', dict(top=CLOTH['mustard'], bottom=CLOTH['navy'])),
         ('turtleneck', 'man', dict(top=CLOTH['forest_green'], bottom=CLOTH['brown'])), ('cardigan', 'grandma', dict(top=CLOTH['warm_red'], bottom=CLOTH['gray'])),
         ('hoodie', 'teen', dict(top=CLOTH['sky_blue'], bottom=CLOTH['navy'])), ('pajamas', 'kid', dict(pj1='#f4f0e6', pj2=CLOTH['sky_blue'])),
         ('dress', 'kid', dict(top=CLOTH['warm_red'])), ('overalls', 'toddler', dict(top=CLOTH['mustard'], bottom=CLOTH['denim'])),
         ('shorts', 'kid', dict(top=CLOTH['forest_green'], print='heart', print_col='#f4efe6', bottom=CLOTH['navy'])), ('skirt', 'woman', dict(top=CLOTH['cream'], bottom=CLOTH['navy'], print='none')),
         ('jacket', 'man', dict(top=CLOTH['navy'], bottom=CLOTH['denim'])), ('sweater', 'kid', dict(top=CLOTH['warm_red'], bottom=CLOTH['navy'], backpack=True))]
    x = 0
    for i, (o, k, col) in enumerate(L):
        p = PP.build_person('c%d' % i, k, {'man': 'short', 'woman': 'bob', 'grandma': 'bun', 'teen': 'short', 'kid': 'bowl', 'toddler': 'bowl'}[k], o, colors=col,
                            hair_col=HAIR['brown'] if k != 'grandma' else HAIR['white'], skin=SKIN['tan'], loc=(x, 0, 0), yaw_deg=10 if i % 2 else -10)
        PO.relax(p); x += 0.62
    cx, cz, ortho = (x - 0.62) / 2, 0.85, 9.0
else:
    L = ['sneaker', 'kid', 'dark', 'slippers', 'socks', 'booties']
    for i, st in enumerate(L):
        k = 'baby' if st == 'booties' else ('kid' if st == 'kid' else 'woman')
        p = PP.build_person('s%d' % i, k, 'bowl', 'trousers_sweater', colors=dict(top=CLOTH['cream'], bottom=CLOTH['navy'], shoes=st, shoe=CLOTH['warm_red'] if st == 'kid' else '#f2efe8'),
                            hair_col=HAIR['brown'], loc=(i * 0.5, 0, 0))
        PO.relax(p)
    cx, cz, ortho = 1.25, 0.15, 3.4
RU.area('key', (cx - 3, -5, 3.5), (cx, 0, cz), 1100, 4.0, (1.0, 0.82, 0.62))
RU.area('fill', (cx + 4, -4, 1.5), (cx, 0, cz), 320, 4.0, (1.0, 0.9, 0.8))
c = RU.camera((cx, -8, cz + 0.6), (cx, 0, cz), lens=50); c.data.type = 'ORTHO'; c.data.ortho_scale = ortho
RU.render(os.path.join(LIB, 'out', mode + '_sheet.png'))
