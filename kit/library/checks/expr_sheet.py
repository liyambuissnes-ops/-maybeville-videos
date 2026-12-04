"""All expressions on one new-look head (re-rendered per expression), saved as a grid.
blender -b --factory-startup -P checks/expr_sheet.py"""
import sys, os, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, faces as F
RU.setup(samples=int(os.environ.get('SAMPLES', '24')), w=360, h=360)
RU.world('#d8c6a4', 0.35)
NAMES = ['neutral', 'soft', 'smile', 'grin', 'laugh', 'laugh_closed', 'joy', 'sad', 'teary', 'cry', 'surprised', 'worried',
         'angry', 'sleepy', 'eyes_closed', 'whistle', 'wink', 'talk_a']
p = PP.build_person('kid', 'kid', 'bowl', 'tshirt', colors=dict(print='none', top='#c8261e'), hair_col='#3e1c10', expr='neutral')
bpy.context.view_layer.update()
v = p.head.matrix_world.translation.copy()
RU.area('key', (v.x - 1.2, -2.0, v.z + 1.0), v, 160, 1.2, (1.0, 0.82, 0.62))
RU.area('fill', (v.x + 1.6, -2.0, v.z), v, 60, 2.5, (1.0, 0.92, 0.84))
c = RU.camera((v.x, -3.0, v.z + 0.02), (v.x, 0, v.z - 0.03), lens=50); c.data.type = 'ORTHO'; c.data.ortho_scale = 0.36
paths = []
for ex in NAMES:
    F.set_expr(p.face, ex)
    out = os.path.join(LIB, 'out', 'expr', ex + '.png'); RU.render(out); paths.append(out)
open(os.path.join(LIB, 'out', 'expr', 'list.txt'), 'w').write('\n'.join(paths))
print('DONE %.1fs' % (time.time() - T0))
