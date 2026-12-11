"""kit audit helper (Dec 10): free floor spots in a room, for placing audit actors clear of furniture.
  blender -b --factory-startup -P tools/audit/probe_rooms.py -- out.json <room>      (one room per run)
A grid cell (0.1 m) is free when there is floor under it and inside the walls, and no room mesh (walls, furniture, rails; the floor
and rugs don't count) is within `clear` of the point at 0.25-1.8 m height. Merges {room: {free, anchors}} into out.json."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'kit')
for p in (os.path.join(KIT, 'library'), os.path.join(KIT, 'library', 'rooms_v2')):
    sys.path.insert(0, p)
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import registry as REG

out, key = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
info, variant, spec = REG.build(key, None)
dg = bpy.context.evaluated_depsgraph_get()
verts, polys, fv, fp = [], [], [], []
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.hide_render:
        continue
    e = ob.evaluated_get(dg); m = e.to_mesh(); M = ob.matrix_world
    W = [M @ v.co for v in m.vertices]
    for p in m.polygons:
        pts = [W[i] for i in p.vertices]
        if max(v.z for v in pts) < 0.04:                 # floor / rug: only for "is there floor here"
            n0 = len(fv); fv += pts; fp.append(list(range(n0, n0 + len(pts))))
        else:
            n0 = len(verts); verts += pts; polys.append(list(range(n0, n0 + len(pts))))
    e.to_mesh_clear()
T = BVHTree.FromPolygons(verts, polys); F = BVHTree.FromPolygons(fv, fp)
xs = [v.x for v in fv]; ys = [v.y for v in fv]
x0, x1 = max(min(xs), -6), min(max(xs), 6); y0, y1 = max(min(ys), -8), min(max(ys), 8)
free = []
for i in range(int((x1 - x0) / 0.1) + 1):
    for j in range(int((y1 - y0) / 0.1) + 1):
        x, y = x0 + i * 0.1, y0 + j * 0.1
        if F.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1)), 0.6)[0] is None:
            continue
        if T.ray_cast(Vector((x, y, 0.05)), Vector((0, 0, 1)), 2.0)[0] is not None and \
                T.ray_cast(Vector((x, y, 0.05)), Vector((0, 0, 1)), 2.0)[0].z < 2.0:
            continue                                     # something overhead below 2 m (table top, stairs)
        if any(T.ray_cast(Vector((x, y, 1.2)), Vector(d), 8.0)[0] is None for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0))):
            continue                                     # outside the walls (left / right / back must all be closed)
        c = 0.8
        for z in (0.25, 0.5, 0.8, 1.1, 1.4, 1.8):
            loc = T.find_nearest(Vector((x, y, z)), 0.8)[0]
            if loc is not None:
                c = min(c, (loc - Vector((x, y, z))).length)
        if c > 0.3:
            free.append([round(x, 2), round(y, 2), round(c, 2)])
res = json.load(open(out)) if os.path.exists(out) else {}
res[key] = dict(free=free, anchors={k: dict(p=[round(x, 3) for x in v['p']], yaw=v.get('yaw'), kind=v.get('kind'))
                                    for k, v in spec['anchors'].items()})
json.dump(res, open(out, 'w'), indent=0)
print('PROBE', key, len(free), 'free cells')
