"""Check render: one portrait still per set with a person for scale.
blender -b --factory-startup -P checks/set_still.py -- SETNAME [LIGHT]"""
import sys, os, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:]
name = a[0]; light = a[1] if len(a) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, sets as ST, people as PP, pose as PO

RU.setup(samples=int(os.environ.get('SAMPLES', '32')), w=540, h=960)
st = ST.build(name, light)
A = st['anchors']
who = {
    'living_room': ('mom', 'woman', 'bob', 'turtleneck', dict(top='#e3c16f', bottom='#4d5d73'), 'rug'),
    'nursery': ('dad', 'man', 'short', 'tartan_shirt', dict(bottom='#3d5578'), 'crib_side'),
    'kid_bedroom': ('sister', 'kid', 'pigtails', 'tshirt', dict(top='#d9453a', print='star', print_col='#fbf6ea', bottom='#4d6fa8'), 'rug'),
    'kitchen': ('grandma', 'grandma', 'bun', 'cardigan', dict(top='#b9584a', bottom='#5f5a6e'), 'stove'),
    'hallway': ('dad', 'man', 'short', 'sweater', dict(top='#8b6b4a', bottom='#3d5578'), 'middle'),
    'garage': ('dad', 'man', 'short', 'tartan_shirt', dict(bottom='#3d5578'), 'bike_rear'),
    'supermarket': ('mom', 'woman', 'ponytail', 'hoodie', dict(top='#8fb3d9', bottom='#3f4f66'), 'aisle_mid'),
    'car': ('dad', 'man', 'short', 'tartan_shirt', dict(bottom='#3d5578'), None),
    'porch': ('grandpa', 'grandpa', 'bald_fringe', 'sweater', dict(top='#8b6b4a', bottom='#6b6258'), 'porch_front'),
    'fair': ('dad', 'man', 'short', 'tartan_shirt', dict(bottom='#3d5578'), 'booth_mid'),
}[name]
if who[5]:
    p = PP.build_person(who[0], who[1], who[2], who[3], colors=who[4], beard='#5a3a26' if who[0] == 'dad' else None,
                        hair_col='#cfc9bf' if who[1].startswith('grand') else '#3b2a20', loc=A[who[5]], yaw_deg=0)
    PO.relax(p)
loc, look, lens = st['cam']
c = RU.camera(loc, look, lens=lens, fstop=4.0, focus=look)
t1 = time.time()
RU.render(os.path.join(LIB, 'out', 'set_%s.png' % name))
print('BUILD %.1fs RENDER %.1fs' % (t1 - T0, time.time() - t1))
