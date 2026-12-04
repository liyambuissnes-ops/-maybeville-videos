import sys, os, math
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import people as PP, pose as PO
from palette import SKIN
k = PP.build_person('k', 'kid', 'short', 'tshirt', skin=SKIN['tan'], loc=(0, 0, 0))
def probe(b, ax):
    pb = PO.pb(k, b); PO.upd()
    M0 = pb.matrix.copy(); f0 = M0.to_3x3() @ M0.to_3x3().inverted() @ Vector((0, -1, 0))
    # face-forward in rest = armature -Y ; track how bone matrix rotates it
    R0 = pb.matrix.to_3x3().copy()
    setattr(pb.rotation_euler, ax, math.radians(30)); PO.upd()
    R1 = pb.matrix.to_3x3().copy()
    rot = R1 @ R0.inverted()
    fw = rot @ Vector((0, -1, 0)); up = rot @ Vector((0, 0, 1)); side = rot @ Vector((1, 0, 0))
    print('PROBE %-12s %s  fwd(%.2f %.2f %.2f) up(%.2f %.2f %.2f) side(%.2f %.2f %.2f)' % (b, ax, *fw, *up, *side))
    setattr(pb.rotation_euler, ax, 0); PO.upd()
for b in ('neck_01', 'Head', 'spine_02', 'upperarm_r', 'lowerarm_r', 'thigh_r', 'clavicle_r'):
    for ax in 'xyz':
        probe(b, ax)
