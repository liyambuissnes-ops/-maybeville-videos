"""Full character (body + head) next to the cart reel full-body frames (refs/tpl_cart_fullbody.png).
blender -b --factory-startup -P checks/fullbody_match.py"""
import sys, os, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=600, h=1060)
RU.world('#e8e2d6', 0.5)
R = G.root('studio')
G.box(R, 'floor', (8, 8, 0.02), MT.tiles('#efeae0', '#e4ddd0', 0.5), (0, 0, -0.01))
G.box(R, 'wall', (8, 0.1, 4), MT.solid('#e9e3d6', 0.9), (0, 1.6, 2))
man = PP.build_person('man', 'man', 'short', 'sweater', colors=dict(top='#5a2f9a', bottom='#2c3e66', shoe='#f2efe8', sole='#f2efe8'),
                      hair_col='#4a2a1a', expr='soft', loc=(-0.38, 0, 0), yaw_deg=8)
mom = PP.build_person('mom', 'woman', 'bob', 'sweater', colors=dict(top='#8a4fb0', bottom='#7f858c', shoe='#f2efe8', sole='#f2efe8'),
                      hair_col='#5a2e1c', expr='soft', loc=(0.38, 0.05, 0), yaw_deg=-10)
for p in (man, mom):
    PO.relax(p)
RU.area('ceiling', (0, 0, 3.4), (0, 0, 0), 380, 3.0, (1.0, 0.93, 0.84))
RU.area('fill', (1.5, -4.0, 1.4), (0, 0, 0.9), 200, 4.0, (1.0, 0.92, 0.84))
RU.camera((0.0, -4.4, 1.0), (0, 0, 0.92), lens=40)
RU.render(os.path.join(LIB, 'out', 'fullbody_match.png'))
print('DONE %.1fs' % (time.time() - T0))
