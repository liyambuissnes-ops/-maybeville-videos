"""Small mesh builders (no bpy.ops, so they work anywhere): rounded boxes, cylinders, balls, tori, rods, tubes.
Every builder takes a parent (an Empty from root()) and local coordinates, and returns the object."""
import math
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

_mesh_cache = {}


LOWPOLY = True   # Dec 4: everything is low-poly in the reels (caps segments + chamfer bevels)


def coll_link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob); return ob


def root(name, loc=(0, 0, 0), rot_z=0.0, coll=None):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.2
    coll_link(e, coll); e.location = loc; e.rotation_euler = (0, 0, math.radians(rot_z))
    return e


_PC = {}


def _parent_coll(parent):
    """the parent's collection, cached: users_collection scans every collection, which made big builds
    quadratic (supermarket: 1.6 s of a 3.3 s build). Cache is checked against the live collection."""
    if not parent:
        return None
    k = parent.as_pointer()
    c = _PC.get(k)
    if c is not None:
        try:
            if c.objects.get(parent.name) == parent:
                return c
        except ReferenceError:
            pass
    uc = parent.users_collection
    c = uc[0] if uc else None
    _PC[k] = c
    return c


def _obj(parent, name, me, m, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
    ob = bpy.data.objects.new(name, me)
    coll_link(ob, _parent_coll(parent))
    if m is not None:
        if len(me.materials) == 0:
            me.materials.append(None)
        ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = m
    ob.parent = parent; ob.location = loc; ob.rotation_euler = rot; ob.scale = scale
    return ob


def _unit_cube():
    if 'cube' not in _mesh_cache:
        me = bpy.data.meshes.new('u_cube'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
        _mesh_cache['cube'] = me
    return _mesh_cache['cube']


def box(parent, name, size, m, loc, rot=(0, 0, 0), bevel=0.0, seg=2):
    """box with optional bevel (rounded edges). size = full dimensions"""
    if LOWPOLY:
        seg = min(seg, 1 if bevel < 0.02 else 2)
    if bevel <= 0:
        return _obj(parent, name, _unit_cube(), m, loc, rot, size)
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * 0.49), segments=seg, profile=0.5, affect='EDGES')
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return _obj(parent, name, me, m, loc, rot)


def cyl(parent, name, r, h, m, loc, rot=(0, 0, 0), seg=12, r2=None, smooth=True, cap=True):
    """cylinder/cone standing on loc (z from 0 to h in its local frame)"""
    if LOWPOLY:
        seg = max(6, min(seg, 10))
    key = ('cyl', round(r, 4), round(h, 4), seg, None if r2 is None else round(r2, 4), cap)
    me = _mesh_cache.get(key)
    if me is None:
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
        bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts); bm.to_mesh(me); bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = abs(p.normal.z) < 0.7
        _mesh_cache[key] = me
    return _obj(parent, name, me, m, loc, rot)


def ball(parent, name, r, m, loc, scale=(1, 1, 1), seg=12, rings=8, rot=(0, 0, 0)):
    if LOWPOLY:
        seg, rings = min(seg, 10), min(rings, 6)
    key = ('ball', round(r, 4), seg, rings)
    me = _mesh_cache.get(key)
    if me is None:
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r); bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        _mesh_cache[key] = me
    return _obj(parent, name, me, m, loc, rot, scale)


def torus(parent, name, R, r, m, loc, rot=(0, 0, 0), seg=20, rseg=6, scale=(1, 1, 1), arc=2 * math.pi):
    if LOWPOLY:
        seg, rseg = min(seg, 16), min(rseg, 4)
    key = ('tor', round(R, 4), round(r, 4), seg, rseg, round(arc, 3))
    me = _mesh_cache.get(key)
    if me is None:
        me = bpy.data.meshes.new(name); bm = bmesh.new(); rows = []
        full = arc >= 2 * math.pi - 1e-6
        n = seg if full else seg + 1
        for i in range(n):
            a = arc * i / seg; c = Vector((math.cos(a), math.sin(a), 0))
            rows.append([bm.verts.new(c * (R + r * math.cos(b)) + Vector((0, 0, r * math.sin(b)))) for b in [2 * math.pi * j / rseg for j in range(rseg)]])
        for i in range(seg if full else seg):
            i2 = (i + 1) % n
            for j in range(rseg):
                bm.faces.new((rows[i][j], rows[i2][j], rows[i2][(j + 1) % rseg], rows[i][(j + 1) % rseg]))
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        _mesh_cache[key] = me
    return _obj(parent, name, me, m, loc, rot, scale)


def rod(parent, p0, p1, r, m, name='rod', seg=12):
    p0, p1 = Vector(p0), Vector(p1)
    ob = cyl(parent, name, 1.0, 1.0, m, p0, seg=seg)
    ob.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler()
    ob.scale = (r, r, (p1 - p0).length)
    return ob


def tube(parent, points, r, m, name='tube', res=2):
    """smooth curve tube through points (cables, wires, handles)"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res
    cu.resolution_u = 8; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    sp.use_endpoint_u = True; sp.order_u = min(4, len(points))
    ob = bpy.data.objects.new(name, cu); cu.materials.append(m)
    coll_link(ob, parent.users_collection[0] if parent and parent.users_collection else None); ob.parent = parent
    return ob


def sag(p0, p1, n, droop):
    return [tuple(Vector(p0).lerp(Vector(p1), i / n) - Vector((0, 0, droop * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)]


def plane(parent, name, w, h, m, loc, rot=(0, 0, 0)):
    """flat w x h quad in its local XZ plane, facing -Y, with UVs 0..1 (pictures, screens, posters)"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    return _obj(parent, name, me, m, loc, rot)


def text(parent, body, size, m, loc, rot=(math.radians(90), 0, 0), font='C:/Windows/Fonts/georgiab.ttf', extrude=0.002):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    try:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new('t', cu); cu.materials.append(m)
    coll_link(ob, parent.users_collection[0] if parent and parent.users_collection else None)
    ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    return ob


def point_light(parent, name, loc, energy, col=(1, 0.75, 0.45), radius=0.05):
    d = bpy.data.lights.new(name, 'POINT'); d.energy = energy; d.color = col; d.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, d); coll_link(ob, parent.users_collection[0] if parent and parent.users_collection else None)
    ob.parent = parent; ob.location = loc
    return ob


def area_light(parent, name, loc, energy, size, col=(1, 0.9, 0.8), rot=(0, 0, 0), sy=None):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = col
    if sy:
        d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy
    else:
        d.size = size
    ob = bpy.data.objects.new(name, d); coll_link(ob, parent.users_collection[0] if parent and parent.users_collection else None)
    ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    return ob
