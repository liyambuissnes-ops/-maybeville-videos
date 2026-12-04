"""Christmas living room: the living-room set + tree, gifts, stockings, string lights; kids opening a gift. -- night"""
import sys, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'match_living.py')
src = open(p).read()
xmas = '''
P2.xmas_tree2('xmas', (1.5, 0.45, 0), 0, None, lights_on=True)
P2.stockings2(R, 0.6, 1.25, WALL_Y, n=3)
P2.string_lights2(R, (-1.9, WALL_Y - 0.04, 2.4), (1.9, WALL_Y - 0.04, 2.4), n=22, droop=0.18)
for ob in [o for o in bpy.data.objects if o.name.startswith(('ct1', 'ct2'))] + [c for r in ('ct1', 'ct2', 'lamp') for c in bpy.data.objects[r].children_recursive]:
    ob.hide_render = True
'''
src = src.replace("RU.camera((-0.55, -2.15, 1.0), (0.12, 0.45, 0.85), lens=30", xmas + "RU.camera((0.35, -2.7, 1.1), (0.4, 0.45, 0.9), lens=28", 1).replace("'living_%s.png'", "'christmas_%s.png'")
src = src.replace("MO.hold_controller(bro, 2, 3, c1); MO.hold_controller(sis, 2, 3, c2)", "MO.expr(sis, 2, 'laugh'); MO.expr(bro, 2, 'grin')")
exec(compile(src, p, 'exec'))
