"""Halloween porch: the porch set + carved pumpkins, cobwebs, candy bowl, kid in a costume; dusk. -- night"""
import sys, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'match_porch.py')
src = open(p).read()
hw = '''
for i, (x, y, r) in enumerate(((-0.9, WY - 1.25, 0.2), (-0.6, WY - 1.35, 0.14), (0.75, WY - 1.3, 0.17))):
    P2.pumpkin2('pumpkin%d' % i, (x, y, DH), 0, None, r=r, lit=True)
for i, z in enumerate((0.12, 0.27, 0.42)):
    P2.pumpkin2('step_pumpkin%d' % i, (0.68, WY - 1.75 - i * 0.3 + 0.3, z - 0.1), 0, None, r=0.12, face=(i == 1), lit=True)
P2.cobweb2(R, (-1.67, WY - 1.55, DH + 2.55), 0.55)
P2.cobweb2(R, (1.67, WY - 1.55, DH + 2.55), 0.45)
G.cyl(R, 'candy_bowl', 0.16, 0.09, MT.matte('#7a3b52', 0.5), (0.35, WY - 0.45, DH), r2=0.11, seg=24)
for i in range(7):
    G.box(R, 'candy', (0.05, 0.03, 0.02), MT.matte(('#e8762f', '#7a3b52', '#f2c94c')[i % 3], 0.4), (0.35 + 0.06 * math.cos(i), WY - 0.45 + 0.06 * math.sin(i), DH + 0.1), rot=(0, 0, i), bevel=0.005)
'''
src = src.replace("kid = PP.build_person('kid', 'kid', 'short', 'hoodie'", hw + "kid = PP.build_person('kid', 'kid', 'short', 'hoodie'", 1)
src = src.replace("colors=dict(top='#c4532f', bottom=CLOTH['navy'], shoes='kid', shoe=CLOTH['mustard'], backpack=True)", "colors=dict(top='#2b2826', bottom='#2b2826', shoes='kid', shoe='#e8762f')")
src = src.replace("'porch_%s.png'", "'halloween_%s.png'").replace("kid.arm.rotation_euler.z = math.radians(160)", "kid.arm.rotation_euler.z = math.radians(-20)")
src = src.replace("RU.world('#9cc3e0' if not night else '#1a2850', 0.6 if not night else 0.6)", "RU.world('#d98a5a' if not night else '#1a2850', 0.6)")
exec(compile(src, p, 'exec'))
