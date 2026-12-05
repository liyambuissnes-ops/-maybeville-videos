"""Wearables check sheet (beanie, cap, scarf, apron, snow boots, glasses, puffer).
blender -b --factory-startup -P checks/wear_sheet.py      env YAW=deg, OUT=file"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G
from palette import SKIN, HAIR, CLOTH
RU.setup(samples=int(os.environ.get('SAMPLES', '28')), w=1600, h=700)
RU.world('#6b4a32', 0.3)
R = G.root('room'); G.box(R, 'floor', (30, 8, 0.02), MT.planks(), (3, 2, -0.01)); G.box(R, 'wall', (30, 0.1, 4), MT.solid('#e8d6bc', 0.9), (3, 1.4, 2))
yaw = float(os.environ.get('YAW', '-15'))
L = [
    ('kid', 'bowl', 'puffer', ['beanie', 'scarf', 'snow_boots', 'mittens'], dict(top=CLOTH['warm_red'], bottom=CLOTH['navy'], hat=CLOTH['mustard'], scarf=CLOTH['sky_blue'])),
    ('man', 'short', 'puffer', ['beanie', 'scarf'], dict(top=CLOTH['navy'], bottom=CLOTH['denim'], hat='#c8402e', scarf='#d9a33a')),
    ('man', 'short', 'tshirt', ['cap'], dict(top=CLOTH['forest_green'], bottom=CLOTH['denim'], hat='#2f5fa8', print='none')),
    ('woman', 'bob', 'sweater', ['apron'], dict(top=CLOTH['purple'], bottom=CLOTH['gray'], apron='#f1ebdf')),
    ('grandpa', 'receding', 'cardigan', ['glasses'], dict(top=CLOTH['forest_green'], bottom=CLOTH['brown'])),
    ('kid', 'pigtails', 'jacket', ['beanie', 'rain_boots', 'mittens'], dict(top=CLOTH['purple'], bottom=CLOTH['gray'], hat='#e9b0a6', boot='#e8b23a')),
    ('teen', 'short', 'hoodie', ['cap', 'glasses'], dict(top=CLOTH['sky_blue'], bottom=CLOTH['navy'], hat='#c8261e')),
]
x = 0
for i, (k, hair, o, wear, col) in enumerate(L):
    p = PP.build_person('w%d' % i, k, hair, o, colors=col, wear=wear, hair_col=HAIR['white'] if k == 'grandpa' else HAIR['brown'],
                        skin=SKIN['tan'], loc=(x, 0, 0), yaw_deg=yaw)
    PO.relax(p); x += 0.75
cx, cz = (x - 0.75) / 2, 0.85
RU.area('key', (cx - 3, -5, 3.5), (cx, 0, cz), 1100, 4.0, (1.0, 0.85, 0.68))
RU.area('fill', (cx + 4, -4, 1.5), (cx, 0, cz), 320, 4.0, (1.0, 0.9, 0.8))
c = RU.camera((cx, -8, cz + 0.4), (cx, 0, cz), lens=50); c.data.type = 'ORTHO'; c.data.ortho_scale = 5.6
RU.render(os.path.join(LIB, 'out', os.environ.get('OUT', 'wear_sheet.png')))
