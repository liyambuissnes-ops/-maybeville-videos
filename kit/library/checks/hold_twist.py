"""Dec 6 check: forearm TWIST (palm down / side / up with the twist bones) + HOLDING props in the hand_prop socket.
blender -b --factory-startup -P checks/hold_twist.py -- OUT.png [twist|hold]"""
import sys, os
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0] if a else 'hold_twist.png'
which = a[1] if len(a) > 1 else 'hold'
bpy.ops.wm.read_factory_settings(use_empty=True)
import render_util as RU, people as PP, pose as PO, motions as MO, props as PR
RU.setup(samples=32, w=2100, h=1100)
RU.world('#e9dccb', 0.5)
FWD, UP = Vector((0, -1, 0)), Vector((0, 0, 1))


def shoulder(p, s):
    PO.upd(); return p.arm.matrix_world @ PO.pb(p, 'upperarm_' + s).head


if which == 'twist':
    # three dads in t-shirts (bare forearms), both arms forward; palms: down, facing in, up
    for i, (lab, palm) in enumerate((('down', Vector((0, 0, -1))), ('in', None), ('up', Vector((0, 0, 1))))):
        p = PP.build_person('dad%d' % i, 'man', 'short', 'tshirt', colors=dict(top='#3f7a4f', bottom='#3d5578'),
                            loc=(i * 0.8 - 0.8, 0, 0), yaw_deg=0)
        PO.relax(p)
        for s, sx in (('l', 1), ('r', -1)):
            sh = shoulder(p, s)
            PO.hand_to(p, s, sh + FWD * 0.42 + Vector((sx * 0.02, 0, -0.08)))
            pd = palm if palm is not None else Vector((-sx, 0, 0))
            PO.hand_orient(p, s, FWD, pd)
            PO.grip(p, s, 'open')
    RU.area('key', (-1.5, -3, 2.6), (0, 0, 1.1), 500, 3); RU.area('fill', (2.5, -2.5, 1.6), (0, 0, 1.1), 200, 3)
    RU.camera((0.9, -2.3, 1.55), (0, -0.2, 1.05), lens=32)
else:
    # dad: mug (right) + phone (left)   mom: bag (right) + bottle (left)   kid: plate on the palm (right)
    dad = PP.build_person('dad', 'man', 'short', 'tshirt', colors=dict(top='#3f7a4f', bottom='#3d5578'), loc=(-0.85, 0, 0))
    mom = PP.build_person('mom', 'woman', 'bob', 'turtleneck', colors=dict(top='#e3c16f', bottom='#4d5d73'), loc=(0, 0, 0))
    kid = PP.build_person('kid', 'kid', 'pigtails', 'tshirt', colors=dict(top='#d9453a', bottom='#4d6fa8'), loc=(0.75, 0, 0))
    for p in (dad, mom, kid):
        PO.relax(p)
    # dad mug: hand in front of the chest, fingers forward-in, palm facing in (thumb up -> mug stands up)
    sh = shoulder(dad, 'r')
    PO.hand_to(dad, 'r', sh + FWD * 0.3 + Vector((0.1, 0, -0.28)))
    PO.hand_orient(dad, 'r', (FWD + Vector((0.6, 0, 0))).normalized(), Vector((1, 0.3, 0)))
    MO.hold_item(dad, 'r', PR.mug('mug', col='#d96c4e'), 'upright')
    # dad phone: hand up in front of the face, fingers up, palm (and screen) toward his eyes
    sh = shoulder(dad, 'l')
    PO.hand_to(dad, 'l', sh + FWD * 0.3 + Vector((-0.13, 0, -0.26)))
    PO.hand_orient(dad, 'l', (FWD * 0.55 + UP * 0.8 + Vector((-0.25, 0, 0))).normalized(), Vector((0.1, 0.75, 0.6)))
    MO.hold_item(dad, 'l', PR.phone('phone', screen='chat'), 'phone')
    PO.setr(dad, 'Head', x=12); PO.setr(dad, 'neck_01', x=6)
    # mom: bag on the right (arm hanging), bottle on the left (arm hanging)
    import geo as G, mats as MT
    R = bpy.data.objects.new('bag', None); bpy.context.scene.collection.objects.link(R)
    G.box(R, 'bag_body', (0.26, 0.1, 0.24), MT.solid('#2f5a7a', 0.8), (0, 0, 0.12), bevel=0.01, seg=2)
    G.torus(R, 'bag_handle', 0.06, 0.008, MT.solid('#2a2420', 0.6), (0, 0, 0.27), rot=(1.5708, 0, 0), seg=16, rseg=6)
    MO.hold_item(mom, 'r', R, 'bag')
    B = bpy.data.objects.new('bottle', None); bpy.context.scene.collection.objects.link(B)
    G.cyl(B, 'bt', 0.03, 0.2, MT.solid('#7fb8c9', 0.25), (0, 0, 0), seg=20)
    G.cyl(B, 'cap', 0.016, 0.03, MT.solid('#e9e4d6', 0.5), (0, 0, 0.2), seg=12)
    MO.hold_item(mom, 'l', B, 'bottle')
    # kid: plate flat on the palm, arm forward
    sh = shoulder(kid, 'r')
    PO.hand_to(kid, 'r', sh + FWD * 0.26 + Vector((-0.02, 0, -0.18)))
    PO.hand_orient(kid, 'r', FWD, UP)
    MO.hold_item(kid, 'r', PR.plate_food('plate', food='pancakes'), 'flat')
    RU.area('key', (-1.5, -3, 2.6), (0, 0, 1.0), 600, 3); RU.area('fill', (2.5, -2.5, 1.6), (0, 0, 1.0), 220, 3)
    if len(a) > 2 and a[2] == 'close':
        RU.camera((-0.45, -1.55, 1.5), (-0.82, -0.1, 1.1), lens=38)
    else:
        RU.camera((0.2, -3.1, 1.35), (0, 0, 0.9), lens=30)
RU.render(os.path.join(LIB, 'out', out))
