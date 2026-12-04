"""Hair styles on full bodies (judge long hair / bob / curly / bald in context)."""
import sys, os, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, mats as MT, geo as G
RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=1400, h=760)
RU.world('#d8c6a4', 0.3)
R = G.root('studio'); G.box(R, 'floor', (12, 8, 0.02), MT.planks(), (2, 0, -0.01)); G.box(R, 'wall', (12, 0.1, 4), MT.solid('#e9dcc0', 0.9), (2, 1.4, 2))
cast = [('mom_long', 'woman', 'long', '#4a2616', 'sweater', '#c9a46a'), ('girl_bob', 'kid', 'bob', '#3e1c10', 'sweater', '#2f6fb0'),
        ('dad_short', 'man', 'short', '#2a1a10', 'sweater', '#5a2f9a'), ('boy_bowl', 'kid', 'bowl', '#3e1c10', 'tshirt', '#d9453a'),
        ('girl_pig', 'kid', 'pigtails', '#5a2a18', 'sweater', '#c8261e')]
x = 0
for i, (n, k, h, hc, o, top) in enumerate(cast):
    p = PP.build_person(n, k, h, o, colors=dict(top=top, bottom='#3f4f66', print='none'), hair_col=hc, expr='soft', loc=(x, 0, 0), yaw_deg=-12 if i % 2 else 12)
    PO.relax(p); x += 0.85
RU.area('key', (0.5, -4, 3.5), (1.7, 0, 1.0), 900, 3.0, (1.0, 0.86, 0.7))
RU.area('fill', (4.5, -3, 1.6), (1.7, 0, 1.0), 300, 3.0, (1.0, 0.92, 0.84))
RU.camera((1.7, -5.2, 1.15), (1.7, 0, 1.0), lens=50)
RU.render(os.path.join(LIB, 'out', 'hair_bodies.png'))
