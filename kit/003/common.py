# Maybeville 003 - "What if every car on Earth disappeared?"  (fixed-camera format)
# One locked drone shot over the avenue + parking lot. Eras switch by global time t.
# Render:  python3 scene_cars.py -- OUTDIR f1,f2,f3 0     (specific frames)
#          python3 scene_cars.py -- OUTDIR START END       (range)
import bpy, bmesh, random, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/tmp/t3", "60,130", "0"]
OUT = argv[0]
FRAMES = [int(x) for x in argv[1].split(",")] if "," in argv[1] else None
START, END = int(argv[1].split(",")[0]), int(argv[2])
SAMPLES = int(os.environ.get("SAMPLES", "8"))
RESX, RESY = int(os.environ.get("RESX", "540")), int(os.environ.get("RESY", "960"))
FPS = 24

random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS

# ---------------------------------------------------------------- materials
MATS = {}
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def mat(name, hexcol, rough=0.85, emit=0.0, metal=0.0, tex=None, hex2=None, scale=0.6, bump=0.0):
    """tex: None | 'noise' (two-tone noise, world coords) | 'brick' | 'cobble'"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexcol), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(hexcol), 1)
        b.inputs["Emission Strength"].default_value = emit
    if tex:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        c2 = hex2 or hexcol
        if tex == "noise":
            n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
            n.inputs["Detail"].default_value = 6.0
            nt.links.new(geo.outputs["Position"], n.inputs["Vector"]); fac = n.outputs["Fac"]
        elif tex == "brick":
            n = nt.nodes.new("ShaderNodeTexBrick"); n.inputs["Scale"].default_value = scale
            n.inputs["Color1"].default_value = (*srgb(hexcol), 1); n.inputs["Color2"].default_value = (*srgb(c2), 1)
            n.inputs["Mortar"].default_value = (*srgb(hex2 or hexcol), 1)
            nt.links.new(geo.outputs["Position"], n.inputs["Vector"]); fac = n.outputs["Fac"]
        else:  # cobble / paving: voronoi
            n = nt.nodes.new("ShaderNodeTexVoronoi"); n.inputs["Scale"].default_value = scale
            n.feature = 'DISTANCE_TO_EDGE'
            nt.links.new(geo.outputs["Position"], n.inputs["Vector"]); fac = n.outputs["Distance"]
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        if tex == "cobble":
            ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.08
            ramp.color_ramp.elements[0].color = (*srgb(c2), 1); ramp.color_ramp.elements[1].color = (*srgb(hexcol), 1)
        else:
            ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[1].position = 0.7
            ramp.color_ramp.elements[0].color = (*srgb(hexcol), 1); ramp.color_ramp.elements[1].color = (*srgb(c2), 1)
        nt.links.new(fac, ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
        rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough - 0.12
        rr.inputs["To Max"].default_value = min(1, rough + 0.1)
        nt.links.new(fac, rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
            nt.links.new(fac, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    MATS[name] = m
    return m

# ---------------------------------------------------------------- geometry helpers (shared meshes)
_MESH = {}
def _box_mesh(size, bev):
    key = ("b", round(size[0], 3), round(size[1], 3), round(size[2], 3), round(bev, 3))
    if key in _MESH: return _MESH[key]
    me = bpy.data.meshes.new("b"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    if bev > 0.004:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH[key] = me
    return me

import numpy as np
from mathutils import Matrix, Euler
BATCH = {}      # static geometry merged into one object per group (fast: few objects for Cycles to sync)
CUR = None      # compound accumulator (movable things built from many parts -> one mesh)
_POLY = {}
def _polys(me):
    if me.name not in _POLY: _POLY[me.name] = [tuple(p.vertices) for p in me.polygons]
    return _POLY[me.name]
def build_mesh(items, name="m"):
    mats, V, F, MI, off = [], [], [], [], 0
    for me, M, m in items:
        if m not in mats: mats.append(m)
        mi = mats.index(m); n = len(me.vertices)
        co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        A = np.array(M); V.append(co @ A[:3, :3].T + A[:3, 3])
        for pv in _polys(me): F.append([v + off for v in pv]); MI.append(mi)
        off += n
    out = bpy.data.meshes.new(name); out.from_pydata(np.concatenate(V).tolist(), [], F)
    for m in mats: out.materials.append(m)
    out.polygons.foreach_set("material_index", MI); out.update()
    return out
def obj(me, loc=(0, 0, 0), parent=None, name="d"):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def compound(fn, *a):
    global CUR
    prev = CUR; CUR = []
    fn(*a); items = CUR; CUR = prev
    return build_mesh(items)
def _link(me, loc, m, parent=None, rot=(0, 0, 0), scale=(1, 1, 1), grp=None):
    M = Matrix.LocRotScale(Vector(loc), Euler(rot), Vector(scale))
    if parent is None:
        if CUR is not None: CUR.append((me, M, m))
        else: BATCH.setdefault(grp or "_static", []).append((me, M, m))
        return None
    o = bpy.data.objects.new("o", me); sc.collection.objects.link(o)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    o.matrix_basis = M; o.parent = parent
    return o
def finalize_static():
    for g, items in BATCH.items():
        for i in range(0, len(items), 4000):
            o = obj(build_mesh(items[i:i + 4000], g), name=g)
            GROUPS.setdefault(g, []).append(o)
    BATCH.clear()

GROUPS = {}
def box(loc, size, m, parent=None, rot=(0, 0, 0), bev=None, grp=None):
    mn = min(size)
    if bev is None: bev = min(0.02, 0.15 * mn) if mn > 0.05 else 0.0
    return _link(_box_mesh(size, bev), loc, m, parent, rot, grp=grp)

def _cyl_mesh(v, r2=1.0):
    key = ("c", v, r2)
    if key in _MESH: return _MESH[key]
    me = bpy.data.meshes.new("c"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=1.0, radius2=r2, depth=1.0)
    bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH[key] = me
    return me
def cyl(loc, r, d, m, parent=None, rot=(0, 0, 0), v=12, r2=1.0, grp=None, sy=None):
    return _link(_cyl_mesh(v, r2), loc, m, parent, rot, (r, r if sy is None else sy, d), grp=grp)

def _ico_mesh():
    if "ico" in _MESH: return _MESH["ico"]
    me = bpy.data.meshes.new("ico"); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH["ico"] = me
    return me
def ico(loc, r, m, sz=(1, 1, 1), grp=None, parent=None, rot=(0, 0, 0)):
    return _link(_ico_mesh(), loc, m, parent, rot, (r * sz[0], r * sz[1], r * sz[2]), grp=grp)

def _prism_mesh(w, d, h):
    key = ("p", round(w, 2), round(d, 2), round(h, 2))
    if key in _MESH: return _MESH[key]
    me = bpy.data.meshes.new("p")
    vs = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, d / 2, 0), (-w / 2, d / 2, 0), (0, -d / 2, h), (0, d / 2, h)]
    fs = [(0, 1, 4), (3, 5, 2), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)]
    me.from_pydata(vs, [], fs); me.update(); me.materials.append(None); _MESH[key] = me
    return me

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

# ---------------------------------------------------------------- palette
asphalt = mat("asphalt", "#3a3c42", 0.9, tex="noise", hex2="#4a4c52", scale=2.5, bump=0.15)
asphalt_old = mat("asphalt_old", "#6b6a66", 0.95, tex="noise", hex2="#555650", scale=1.4, bump=0.3)
walkm = mat("walk", "#cbc2b2", 0.9, tex="cobble", hex2="#9e9585", scale=0.9)
curbm = mat("curb", "#e2dccf", 0.8)
linem = mat("line", "#f3f1e8", 0.6); linem_old = mat("line_old", "#9a9890", 0.9)
grass = mat("grass", "#6f9e45", 0.95, tex="noise", hex2="#88b553", scale=0.35, bump=0.2)
grass2 = mat("grass2", "#7fae4f", 0.95, tex="noise", hex2="#5f8f3a", scale=0.5, bump=0.2)
gravel = mat("gravel", "#d9c9a3", 0.95, tex="noise", hex2="#c2b088", scale=3.0, bump=0.2)
soil = mat("soil", "#6a4a32", 0.95, tex="noise", hex2="#563a26", scale=2.0, bump=0.3)
water = mat("water", "#4f9fc2", 0.08)
trunk = mat("trunk", "#6e4b33", 0.8)
leafs = [mat("leafA", "#6fa043", 0.9), mat("leafB", "#8bbd54", 0.9), mat("leafC", "#5a8f3c", 0.9), mat("leafD", "#9cc45e", 0.9)]
blossom = mat("blossom", "#f2a7c3", 0.9)
lampm = mat("lamp", "#2f3640", 0.5); bulbm = mat("bulb", "#fff1c9", 0.3, 1.0)
winm = mat("win", "#2c3a4c", 0.12); winlit = mat("winlit", "#ffd59a", 0.4, 1.2)
trim = mat("trim", "#f4efe4", 0.7)
roofm = [mat("roof1", "#8c8478", 0.9, tex="noise", hex2="#7a7268", scale=1.5),
         mat("roof2", "#b0563f", 0.8, tex="noise", hex2="#9a4a36", scale=2.0),
         mat("roof3", "#6f7a84", 0.85, tex="noise", hex2="#5f6a74", scale=1.5)]
facades = ["#f2c49b", "#f4dca0", "#bcd3e6", "#f0a99a", "#cfe2c4", "#f6ead6", "#e8b7c8", "#d9c6ec", "#e9d3b5"]
FAC = [mat("fac%d" % i, h, 0.9, tex="noise", hex2=h, scale=1.0, bump=0.08) for i, h in enumerate(facades)]
BRICK = mat("brickwall", "#b5654a", 0.9, tex="brick", hex2="#d8cbb8", scale=1.6, bump=0.1)
ivy = mat("ivy", "#4f8a36", 0.95, tex="noise", hex2="#6fa548", scale=1.2, bump=0.3)
tirem = mat("tire", "#1a1a1a", 0.6); glassm = mat("glass", "#26323f", 0.1)
redpaint = mat("bikelane", "#4f9a63", 0.85, tex="noise", hex2="#5aa86e", scale=1.0)
railm = mat("rail", "#b8bcc2", 0.3, metal=1.0)
puffm = mat("puff", "#ffffff", 0.5, 6.0)
greenh = mat("greenhouse", "#dfefee", 0.15)

def show_grp(name, vis):
    for o in GROUPS.get(name, []): o.hide_render = not vis

