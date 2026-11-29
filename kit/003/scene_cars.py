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

# ---------------------------------------------------------------- timeline
T_NOW, T_VANISH, T_DAY, T_MONTH, T_YEAR, T_TEN, T_HUND, T_END = 1.0, 2.2, 4.5, 8.5, 12.5, 16.5, 21.5, 27.0
def era_of(t):
    if t < T_NOW: return "H", t - T_NOW + 2.0          # hook = 100 years (frames are copied from H anyway)
    if t < T_DAY: return "S", t - T_NOW
    if t < T_MONTH: return "D", t - T_DAY
    if t < T_YEAR: return "M", t - T_MONTH
    if t < T_TEN: return "Y", t - T_YEAR
    if t < T_HUND: return "T", t - T_TEN
    return "H", t - T_HUND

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

# ---------------------------------------------------------------- layout
CROSS = [0.0, 60.0, 120.0, 180.0]
SIDE = [-55.0, 55.0]
Y0, Y1 = -70.0, 260.0
X0, X1 = -130.0, 130.0
CAM = (24.0, -42.0, 40.0)

box(((X0 + X1) / 2, (Y0 + Y1) / 2, -0.15), (X1 - X0, Y1 - Y0 + 400, 0.3), grass, bev=0)   # ground
for gy in (360, 420):   # far hills in the haze
    for k in range(7):
        ico((-220 + k * 75 + random.uniform(-20, 20), gy + random.uniform(-20, 20), -8), random.uniform(40, 70),
            leafs[k % 3], (1.3, 0.8, 0.45))

ROADS = []   # (x0,x1,y0,y1)
ROADS.append((-7, 7, Y0, Y1))                              # avenue
for c in CROSS: ROADS.append((X0, X1, c - 5, c + 5))
for s in SIDE: ROADS.append((s - 4, s + 4, Y0, Y1))
for (a, b_, c, d) in ROADS:
    z_ = 0.0 if a == -7 else -0.01
    box(((a + b_) / 2, (c + d) / 2, z_), (b_ - a, d - c, 0.1), asphalt, bev=0, grp="asph")
    box(((a + b_) / 2, (c + d) / 2, z_), (b_ - a, d - c, 0.1), asphalt_old, bev=0, grp="asph_old")

def walk_strip(x0, x1, y0, y1):
    box(((x0 + x1) / 2, (y0 + y1) / 2, 0.08), (x1 - x0, y1 - y0, 0.16), walkm, bev=0)
for s in (-1, 1):                 # avenue sidewalks
    for i in range(len(CROSS) + 1):
        ya = Y0 if i == 0 else CROSS[i - 1] + 5; yb = Y1 if i == len(CROSS) else CROSS[i] - 5
        walk_strip(s * 7 if s > 0 else -10, 10 if s > 0 else -7, ya, yb)
        box((s * 7.05, (ya + yb) / 2, 0.09), (0.15, yb - ya, 0.17), curbm, bev=0)
for c in CROSS:
    for s in (-1, 1):
        for (xa, xb) in ((X0, -10), (10, X1)):
            walk_strip(xa, xb, c + s * 5 if s > 0 else c - 8, c + 8 if s > 0 else c - 5)

# lane markings (a fresh copy and a faded copy; the era picks one)
def lbox(loc, size, m, rot=(0, 0, 0)):
    box(loc, size, m, rot=rot, bev=0, grp="lines"); box(loc, size, linem_old, rot=rot, bev=0, grp="lines_old")
for y in range(int(Y0), int(Y1), 6):
    if any(abs(y - c) < 7 for c in CROSS): continue
    for lx in (-3.5, 3.5):
        lbox((lx, y, 0.06), (0.15, 3.0, 0.02), linem)
    lbox((-0.15, y + 1.5, 0.06), (0.12, 6.0, 0.02), mat("yellow", "#f2c14e", 0.6))
    lbox((0.15, y + 1.5, 0.06), (0.12, 6.0, 0.02), mat("yellow", "#f2c14e", 0.6))
for c in CROSS:
    for k in range(-6, 7):          # zebra crossings on the avenue
        lbox((k * 1.0, c - 6.3, 0.06), (0.55, 2.2, 0.02), linem)
        lbox((k * 1.0, c + 6.3, 0.06), (0.55, 2.2, 0.02), linem)
    for x in range(int(X0), int(X1), 6):
        if abs(x) < 12: continue
        lbox((x, c, 0.06), (3.0, 0.15, 0.02), linem)

# ---------------------------------------------------------------- parking lot (east block 1)
LOT = (11.0, 50.0, 8.0, 52.0)
lx0, lx1, ly0, ly1 = LOT
box(((lx0 + lx1) / 2, (ly0 + ly1) / 2, 0.02), (lx1 - lx0, ly1 - ly0, 0.12), asphalt, bev=0, grp="asph")
box(((lx0 + lx1) / 2, (ly0 + ly1) / 2, 0.02), (lx1 - lx0, ly1 - ly0, 0.12), asphalt_old, bev=0, grp="asph_old")
STALLS = []
for row, yy in enumerate((13.0, 23.0, 30.0, 40.0, 47.0)):
    for k in range(13):
        x = lx0 + 2.0 + k * 2.8
        lbox((x - 1.4, yy, 0.09), (0.12, 5.0, 0.02), linem)
        STALLS.append((x, yy))
for yy in (13.0, 23.0, 30.0, 40.0, 47.0):
    pass
hedge = mat("hedge", "#4f7f34", 0.95, tex="noise", hex2="#5f9040", scale=1.5, bump=0.3)
box((lx0 - 0.4, (ly0 + ly1) / 2, 0.5), (0.8, ly1 - ly0, 1.0), hedge)
box(((lx0 + lx1) / 2, ly0 - 0.4, 0.5), (lx1 - lx0, 0.8, 1.0), hedge)

# ---------------------------------------------------------------- trees and lamps
def tree(x, y, s=1.0, grp=None, kind=None, z0=0.0):
    k = kind if kind is not None else random.randrange(4)
    box((x, y, z0 + 1.4 * s), (0.35 * s, 0.35 * s, 2.8 * s), trunk, grp=grp)
    lm = blossom if k == 9 else leafs[k % 4]
    ico((x, y, z0 + 3.6 * s), 1.8 * s, lm, (1, 1, 0.95), grp=grp, rot=(0, 0, random.uniform(0, 3)))
    ico((x + 0.6 * s, y - 0.5 * s, z0 + 4.6 * s), 1.1 * s, lm, grp=grp, rot=(0.3, 0, random.uniform(0, 3)))

for s in (-1, 1):
    for y in range(-60, 250, 12):
        if any(abs(y - c) < 10 for c in CROSS): continue
        tree(s * 8.6, y + (6 if s > 0 else 0), random.uniform(0.85, 1.1))
        box((s * 7.6, y + 3, 2.4), (0.14, 0.14, 4.8), lampm)
        box((s * 7.2, y + 3, 4.8), (1.0, 0.12, 0.12), lampm)
        box((s * 6.8, y + 3, 4.72), (0.45, 0.3, 0.12), bulbm)

# ---------------------------------------------------------------- buildings
ROOFTOPS = []
def building(cx, cy, w, d, h, face_x):
    fm = random.choice(FAC) if random.random() > 0.15 else BRICK
    box((cx, cy, h / 2), (w, d, h), fm, bev=0.05)
    box((cx, cy, 0.4), (w + 0.06, d + 0.06, 0.8), mat("base", "#a99c88", 0.9), bev=0.02)
    gable = random.random() < 0.3 and h < 13
    if gable:
        o = _link(_prism_mesh(w + 0.4, d + 0.4, 2.6), (cx, cy, h), random.choice(roofm[1:2] + roofm[1:2] + roofm[2:3]))
    else:
        box((cx, cy, h + 0.25), (w + 0.3, d + 0.3, 0.5), trim, bev=0.04)
        box((cx, cy, h + 0.3), (w - 0.4, d - 0.4, 0.5), roofm[0], bev=0)
        if random.random() < 0.5:
            box((cx + random.uniform(-w / 4, w / 4), cy + random.uniform(-d / 4, d / 4), h + 1.0), (1.4, 1.4, 1.0),
                mat("ac", "#a7b0b8", 0.4), bev=0.05)
        ROOFTOPS.append((cx, cy, w - 1.0, d - 1.0, h + 0.55))
    floors = int((h - 1.0) // 3.0)
    # windows on the south face and on the face toward the camera
    for (nx, ny) in ((0, -1), (face_x, 0)):
        L = w if ny else d
        cols = max(1, int(L // 2.6))
        for f in range(floors):
            z = 2.0 + f * 3.0
            for c in range(cols):
                u = -L / 2 + (c + 0.5) * L / cols
                px, py = (cx + u, cy + ny * (d / 2 + 0.03)) if ny else (cx + nx * (w / 2 + 0.03), cy + u)
                sz = (1.1, 0.08, 1.4) if ny else (0.08, 1.1, 1.4)
                box((px, py, z), sz, winlit if random.random() < 0.07 else winm, bev=0)
                tz = (1.4, 0.14, 0.12) if ny else (0.14, 1.4, 0.12)
                box((px, py, z - 0.78), tz, trim, bev=0)
        if random.random() < 0.6 and ny:   # shop awning on the ground floor
            box((cx, cy - d / 2 - 0.7, 3.0), (w * 0.8, 1.4, 0.15),
                mat("awn%d" % (int(cx) % 3), ["#c8453b", "#3f78c4", "#2f8f6a"][int(abs(cx)) % 3], 0.8),
                rot=(math.radians(-12), 0, 0))
    # ivy patches (100 years)
    if random.random() < 0.6:
        for k in range(random.randint(1, 3)):
            hh = random.uniform(3, h * 0.9)
            box((cx + face_x * (w / 2 + 0.08), cy + random.uniform(-d / 3, d / 3), hh / 2), (0.12, random.uniform(2, 4), hh),
                ivy, bev=0.05, grp="ivy")
            box((cx + random.uniform(-w / 3, w / 3), cy - d / 2 - 0.08, hh / 2), (random.uniform(2, 4), 0.12, hh),
                ivy, bev=0.05, grp="ivy")

def block(x0, x1, y0, y1):
    depth = 9.0
    face_x = 1 if CAM[0] > (x0 + x1) / 2 else -1
    y = y0
    while y < y1 - 3:      # west + east edges
        w = random.uniform(7, 11); w = min(w, y1 - y)
        for (xe, sg) in ((x0 + depth / 2, -1), (x1 - depth / 2, 1)):
            building(xe, y + w / 2, depth - 0.1, w - 0.1, random.choice([7, 9, 10, 12, 13, 15, 17]), face_x)
        y += w
    x = x0 + depth
    while x < x1 - depth - 3:   # south + north edges
        w = random.uniform(7, 11); w = min(w, x1 - depth - x)
        for ye in (y0 + depth / 2, y1 - depth / 2):
            building(x + w / 2, ye, w - 0.1, depth - 0.1, random.choice([7, 9, 10, 12, 14]), face_x)
        x += w
    # courtyard tree
    tree((x0 + x1) / 2, (y0 + y1) / 2, 1.2)

xs = [(-130, -59), (-51, -10), (10, 51), (59, 130)]
ys = [(-70, -8), (8, 52), (68, 112), (128, 172), (188, 260)]
for (ya, yb) in ys:
    for (xa, xb) in xs:
        if (xa, ya) == (10, 8): continue           # parking lot
        if xa == 10 and ya == -70: continue         # under the camera
        block(xa + 1, xb - 1, ya + 1, yb - 1)

# ---------------------------------------------------------------- cars
CARCOL = ["#d94c3d", "#3f78c4", "#f2c14e", "#5aa07a", "#f4f1ea", "#7a5ac4", "#2b2f36", "#e87f3a", "#9aa3ab"]
def _car_parts(col):
    cm = mat("car" + col, col, 0.3)
    box((0, 0, 0.62), (1.8, 4.2, 0.65), cm, bev=0.08)
    box((0, -0.15, 1.2), (1.6, 2.2, 0.55), glassm, bev=0.05)
    box((0, -0.15, 1.5), (1.62, 2.1, 0.08), cm, bev=0.03)
    box((0, 2.12, 0.7), (1.3, 0.04, 0.15), mat("hl", "#fff4d6", 0.3, 2.0), bev=0)
    box((0, -2.12, 0.7), (1.3, 0.04, 0.15), mat("tl", "#d42a2a", 0.3, 2.0), bev=0)
    for dx in (-0.85, 0.85):
        for dy in (-1.35, 1.35):
            cyl((dx, dy, 0.36), 0.36, 0.28, tirem, rot=(0, math.radians(90), 0))
CAR_MESH = {c: compound(_car_parts, c) for c in CARCOL}
def make_car(col): return obj(CAR_MESH[col], name="car")

CARS = []   # dicts: root, x, y, heading, v
def add_car(x, y, heading, v):
    r = make_car(random.choice(CARCOL)); r.rotation_euler = (0, 0, heading)
    CARS.append(dict(root=r, x=x, y=y, h=heading, v=v))
for lane_x, hd in ((-5.25, math.pi), (-1.75, math.pi), (1.75, 0.0), (5.25, 0.0)):
    y = -50 + random.uniform(0, 5)
    while y < 200:
        if not any(abs(y - c) < 8 for c in CROSS):
            add_car(lane_x, y, hd, random.uniform(5.5, 7.5))
        y += random.uniform(8.0, 11.0)
for c in CROSS[:3]:       # cross traffic waiting at red lights
    for lane_y in (c - 2.5, c + 2.5):
        for k in range(9):
            for side in (-1, 1):
                x = side * (12 + k * 6.5)
                add_car(x, lane_y, math.radians(-90) if side < 0 else math.radians(90), 0.0)
for k in range(8):        # side streets
    for s in SIDE:
        add_car(s + 2, 10 + k * 25, 0.0, 6.0); add_car(s - 2, 20 + k * 25, math.pi, 6.0)
PARKED = []
for (x, yy) in STALLS:
    if random.random() < 0.85:
        r = make_car(random.choice(CARCOL)); r.location = (x, yy, 0.08); r.rotation_euler = (0, 0, random.choice((0, math.pi)))
        PARKED.append(r)
PUFF_MESH = compound(lambda: ico((0, 0, 0), 1.0, puffm))
NPUFF = 260
PUFFS = [obj(PUFF_MESH, (0, 0, -500), name="puff") for _ in range(NPUFF)]

# ---------------------------------------------------------------- people pool
SKIN = [mat("sk%d" % i, h, 0.6) for i, h in enumerate(["#f1c7a5", "#e2a97f", "#c68a5e", "#8d5a3b", "#5e3a26"])]
SHIRT = [mat("sh%d" % i, h, 0.85) for i, h in enumerate(["#3f7fc4", "#d94c3d", "#f2c14e", "#5aa07a", "#f4f1ea", "#8d6cc4",
                                                           "#e87f3a", "#2f5d50", "#e8b7c8", "#1f2f4a"])]
PANTS = [mat("pa%d" % i, h, 0.85) for i, h in enumerate(["#2d3550", "#3a3a3a", "#6b5a44", "#4a5a3a", "#22262e"])]
HAIR = [mat("ha%d" % i, h, 0.7) for i, h in enumerate(["#1b1b1b", "#3b2618", "#6b4a2b", "#c9a36b", "#a0a0a0"])]
shoem = mat("shoe", "#2a1f1a", 0.6)
S = 1.25   # people slightly larger than life so they read from the drone
_PM = {}
def pmesh(kind, *mats_):
    key = (kind,) + tuple(m.name for m in mats_)
    if key in _PM: return _PM[key]
    def fn():
        if kind == "torso":
            box((0, 0, 1.25 * S), (0.55 * S, 0.34 * S, 0.66 * S), mats_[0], bev=0.04)
        elif kind == "head":
            sk, ha = mats_
            box((0, 0, 0), (0.46 * S, 0.44 * S, 0.46 * S), sk, bev=0.03)
            box((0, 0.03 * S, 0.25 * S), (0.5 * S, 0.48 * S, 0.12 * S), ha, bev=0.03)
            box((0, 0.22 * S, 0.05 * S), (0.48 * S, 0.07 * S, 0.34 * S), ha, bev=0.02)
        elif kind == "leg":
            box((0, 0, -0.44 * S), (0.22 * S, 0.26 * S, 0.88 * S), mats_[0], bev=0.03)
            box((0, -0.06 * S, -0.88 * S), (0.24 * S, 0.36 * S, 0.1 * S), shoem, bev=0.02)
        elif kind == "arm":
            box((0, 0, -0.34 * S), (0.16 * S, 0.18 * S, 0.68 * S), mats_[0], bev=0.03)
            box((0, 0, -0.72 * S), (0.15 * S, 0.15 * S, 0.12 * S), mats_[1], bev=0.02)
    _PM[key] = compound(fn); return _PM[key]
def make_person():
    sk, sh, pa, ha = random.choice(SKIN), random.choice(SHIRT), random.choice(PANTS), random.choice(HAIR)
    r = obj(pmesh("torso", sh), name="p")
    hd = obj(pmesh("head", sk, ha), (0, 0, 1.86 * S), r)
    legs = [obj(pmesh("leg", pa), (sx * S, 0, 0.92 * S), r) for sx in (-0.14, 0.14)]
    arms = [obj(pmesh("arm", sh, sk), (sx * S, 0, 1.5 * S), r) for sx in (-0.36, 0.36)]
    return dict(root=r, head=hd, legs=legs, arms=arms)
NPEOPLE = 150
PEOPLE = [make_person() for _ in range(NPEOPLE)]

BIKECOL = ["#c8453b", "#3f78c4", "#f2c14e", "#2f8f6a"]
def _bike_parts(col):
    fm = mat("bikef" + col, col, 0.4)
    for dy in (-0.55, 0.55):
        cyl((0, dy, 0.36), 0.36, 0.06, tirem, rot=(0, math.radians(90), 0), v=14)
    box((0, 0, 0.62), (0.08, 1.1, 0.08), fm, bev=0); box((0, -0.15, 0.48), (0.08, 0.08, 0.5), fm, bev=0)
    box((0, 0.5, 0.85), (0.6, 0.06, 0.06), lampm, bev=0)
    box((0, 0.62, 0.62), (0.35, 0.3, 0.2), mat("basket", "#b08a5a", 0.8), bev=0.02)
BIKE_MESH = {c: compound(_bike_parts, c) for c in BIKECOL}
def make_bike():
    r = obj(BIKE_MESH[random.choice(BIKECOL)], name="bike")
    P = make_person(); P["root"].parent = r; P["root"].location = (0, -0.2, -0.25)
    for a in P["arms"]: a.rotation_euler = (math.radians(-55), 0, 0)
    return dict(root=r, rider=P)
NBIKES = 40
BIKES = [make_bike() for _ in range(NBIKES)]

def _bus_parts(col, n_heads=14, length=11.0):
    bm_ = mat("bus" + col, col, 0.4)
    box((0, 0, 1.75), (2.5, length, 2.9), bm_, bev=0.12)
    box((0, 0, 2.35), (2.56, length - 1.0, 1.0), mat("buswin", "#bfe3ee", 0.15, 0.6), bev=0.02)
    box((0, 0, 3.25), (2.3, length - 0.6, 0.12), mat("busroof", "#e8e3d8", 0.6), bev=0.02)
    box((0, length / 2 + 0.02, 2.4), (2.2, 0.04, 1.2), glassm, bev=0)
    for dy in (-length / 2 + 1.8, length / 2 - 1.8):
        for dx in (-1.2, 1.2):
            cyl((dx, dy, 0.5), 0.5, 0.3, tirem, rot=(0, math.radians(90), 0))
    for side in (-1, 1):   # packed faces in the windows
        for j in range(n_heads // 2 + 1):
            y = -length / 2 + 1.0 + j * (length - 2.0) / (n_heads // 2)
            box((side * 1.26, y, 2.3 + random.uniform(-0.1, 0.1)), (0.1, 0.45, 0.45), random.choice(SKIN), bev=0.02)
            box((side * 1.26, y, 2.6), (0.12, 0.5, 0.14), random.choice(HAIR), bev=0.02)
def make_bus(col): return obj(compound(_bus_parts, col), name="bus")
BUS1 = make_bus("#f2c14e"); BUS2 = make_bus("#d94c3d")
def _tram_parts():
    for k, yy in enumerate((-7.2, 7.2)):
        box((0, yy, 1.8), (2.6, 14.0, 2.9), mat("tram", "#f4f1ea", 0.4), bev=0.15)
        box((0, yy, 2.4), (2.66, 12.6, 1.1), mat("tramwin", "#bfe3ee", 0.15, 0.5), bev=0.02)
        box((0, yy, 0.9), (2.66, 14.0, 0.4), mat("tramstripe", "#2f8f6a", 0.5), bev=0.02)
        box((0, yy, 3.3), (2.2, 12.0, 0.2), mat("busroof", "#e8e3d8", 0.6), bev=0.02)
        for j in range(6):
            for side in (-1, 1):
                box((side * 1.34, yy - 5.5 + j * 2.2, 2.3), (0.1, 0.45, 0.45), random.choice(SKIN), bev=0.02)
    box((0, 0, 4.2), (0.1, 3.0, 0.1), lampm, bev=0)
def make_tram(): return obj(compound(_tram_parts), name="tram")
TRAM = make_tram(); TRAM2 = make_tram()

# ---------------------------------------------------------------- era-specific dressing
# 1 YEAR: cracks + grass through the asphalt + weeds in the lot
crackm = mat("crack", "#26262a", 0.95)
tuft = [mat("tuft1", "#7fa84a", 0.95), mat("tuft2", "#9cbc55", 0.95), mat("tuft3", "#6a9a3e", 0.95)]
def crack_line(x, y, n, ang):
    for k in range(n):
        ang += random.uniform(-0.7, 0.7); L = random.uniform(1.0, 2.6)
        nx, ny = x + math.cos(ang) * L, y + math.sin(ang) * L
        box(((x + nx) / 2, (y + ny) / 2, 0.065), (L, 0.12, 0.02), crackm, rot=(0, 0, ang), bev=0, grp="year")
        if random.random() < 0.7:
            for j in range(random.randint(1, 3)):
                cyl((nx + random.uniform(-0.4, 0.4), ny + random.uniform(-0.4, 0.4), 0.25), random.uniform(0.25, 0.55),
                    random.uniform(0.35, 0.8), random.choice(tuft), v=5, r2=0.05, grp="year")
        x, y = nx, ny
for k in range(110):
    if random.random() < 0.55: x, y = random.uniform(-6.5, 6.5), random.uniform(-40, 200)
    elif random.random() < 0.5: x, y = random.uniform(lx0, lx1), random.uniform(ly0, ly1)
    else:
        c = random.choice(CROSS[:3]); x, y = random.uniform(-60, 60), c + random.uniform(-4.5, 4.5)
    crack_line(x, y, random.randint(2, 6), random.uniform(0, 6.3))
for k in range(260):   # grass along curbs and lot edges
    if random.random() < 0.6:
        s = random.choice((-1, 1)); x, y = s * random.uniform(5.6, 6.9), random.uniform(-40, 200)
    else:
        x, y = random.uniform(lx0, lx1), random.choice((ly0 + random.uniform(0, 3), ly1 - random.uniform(0, 3), random.uniform(ly0, ly1)))
    cyl((x, y, 0.25), random.uniform(0.3, 0.7), random.uniform(0.4, 0.9), random.choice(tuft), v=5, r2=0.05, grp="year")
for k in range(40):    # grass patches on the roads
    if k % 2: x, y = random.uniform(-6, 6), random.uniform(-30, 120)
    else:
        c = random.choice(CROSS[:2]); x, y = random.uniform(-50, 50), c + random.uniform(-4, 4)
    box((x, y, 0.06 + 0.003 * (k % 7)), (random.uniform(1.0, 2.2), random.uniform(1.0, 2.8), 0.04), grass2,
        rot=(0, 0, random.uniform(0, 3)), bev=0, grp="year")
    for j in range(4):
        cyl((x + random.uniform(-1, 1), y + random.uniform(-1, 1), 0.3), random.uniform(0.3, 0.6), random.uniform(0.5, 0.9),
            random.choice(tuft), v=5, r2=0.05, grp="year")
for k in range(16):    # grass patches in the lot
    box((random.uniform(lx0 + 2, lx1 - 2), random.uniform(ly0 + 2, ly1 - 2), 0.09 + 0.004 * k),
        (random.uniform(2, 6), random.uniform(2, 5), 0.04), grass2, rot=(0, 0, random.uniform(0, 3)), bev=0, grp="year")

# 10 YEARS: tram median, bike lanes, gardens on the old parking lot, roof gardens
box((0, (Y0 + Y1) / 2, 0.07), (5.0, Y1 - Y0, 0.06), grass2, bev=0, grp="ten")
for rx in (-0.72, 0.72):
    box((rx, (Y0 + Y1) / 2, 0.14), (0.12, Y1 - Y0, 0.1), railm, bev=0, grp="ten")
for y in range(int(Y0), int(Y1), 2):
    box((0, y, 0.11), (2.0, 0.25, 0.06), mat("sleeper", "#7a6a58", 0.9), bev=0, grp="ten")
for s in (-1, 1):
    box((s * 3.9, (Y0 + Y1) / 2, 0.065), (2.6, Y1 - Y0, 0.03), redpaint, bev=0, grp="ten")
    for y in range(-40, 200, 14):
        box((s * 3.9, y, 0.085), (0.9, 1.2, 0.01), mat("bikesym", "#f3f1e8", 0.6), bev=0, grp="ten")
    for y in range(-50, 240, 9):   # planters on the old outer lanes
        if any(abs(y - c) < 8 for c in CROSS): continue
        box((s * 6.0, y, 0.3), (1.6, 5.0, 0.6), mat("planter", "#9a7a5a", 0.8, tex="noise", hex2="#8a6a4a", scale=2), bev=0.04, grp="ten")
        for j in range(3):
            ico((s * 6.0, y - 1.6 + j * 1.6, 0.9), 0.7, random.choice(leafs), grp="ten")
        if random.random() < 0.5:
            ico((s * 6.0 + random.uniform(-0.3, 0.3), y + random.uniform(-1.5, 1.5), 1.25), 0.35,
                random.choice([blossom, mat("flY", "#f6d04d", 0.8), mat("flR", "#e0475b", 0.8)]), grp="ten")
for y in range(-40, 230, 16):       # small trees in the tram median
    if any(abs(y - c) < 9 for c in CROSS): continue
    for sx in (-1.9, 1.9):
        tree(sx, y, 0.6, grp="ten")
# garden beds in the old lot
box(((lx0 + lx1) / 2, (ly0 + ly1) / 2, 0.09), (lx1 - lx0, ly1 - ly0, 0.04), gravel, bev=0, grp="ten")
crop = [mat("crop1", "#5f9a3a", 0.9), mat("crop2", "#8cbf4a", 0.9), mat("crop3", "#d9a03a", 0.9), mat("crop4", "#c8453b", 0.9)]
for i in range(6):
    for j in range(4):
        bx, by = lx0 + 4 + i * 5.6, ly0 + 5 + j * 10.0
        if i >= 4 and j >= 2: continue
        box((bx, by, 0.3), (3.8, 7.5, 0.5), mat("bedwood", "#8a5a3b", 0.8), bev=0.04, grp="ten")
        box((bx, by, 0.52), (3.5, 7.2, 0.1), soil, bev=0, grp="ten")
        cm_ = crop[(i + j) % 4]
        for r_ in range(3):
            for q in range(5):
                ico((bx - 1.1 + r_ * 1.1, by - 2.8 + q * 1.4, 0.75), 0.42, cm_, (1, 1, 0.8), grp="ten")
# greenhouse
gx, gy = lx0 + 30, ly0 + 32
box((gx, gy, 1.6), (8.0, 12.0, 3.2), greenh, bev=0.05, grp="ten")
_link(_prism_mesh(8.2, 12.2, 2.0), (gx, gy, 3.2), greenh, grp="ten")
for k in range(7):
    box((gx, gy - 6 + k * 2, 2.6), (8.3, 0.12, 0.12), trim, bev=0, grp="ten")
for (rx, ry, rw, rd, rz) in ROOFTOPS:
    if random.random() < 0.45:
        box((rx, ry, rz + 0.1), (rw, rd, 0.2), grass2, bev=0.03, grp="roofTH")
        if random.random() < 0.4: tree(rx, ry, 0.45, grp="roofTH", z0=rz)
    elif random.random() < 0.6:
        box((rx, ry, rz + 0.1), (rw, rd, 0.2), grass2, bev=0.03, grp="hund")
        if random.random() < 0.5: tree(rx, ry, 0.5, grp="hund", z0=rz)

# 100 YEARS: roads become parks with paths, a pond, trees everywhere
for i_, (a, b_, c, d) in enumerate(ROADS):
    box(((a + b_) / 2, (c + d) / 2, 0.2 + 0.003 * i_), (b_ - a + 0.4, d - c, 0.08), grass, bev=0, grp="hund")
for s in (-1, 1):
    box((s * 8.5, (Y0 + Y1) / 2, 0.2), (3.4, Y1 - Y0, 0.09), grass2, bev=0, grp="hund")
box(((lx0 + lx1) / 2, (ly0 + ly1) / 2, 0.2), (lx1 - lx0, ly1 - ly0, 0.08), grass, bev=0, grp="hund")
def path_pt(y): return 3.2 * math.sin(y / 17.0)
y = Y0
while y < Y1:   # winding gravel path down the old avenue
    x1_, x2_ = path_pt(y), path_pt(y + 2.0)
    ang = math.atan2(x2_ - x1_, 2.0)
    box(((x1_ + x2_) / 2, y + 1.0, 0.25 + 0.004 * (int(y) % 4)), (3.0, 2.3, 0.04), gravel, rot=(0, 0, -ang), bev=0, grp="hund")
    y += 2.0
for c in CROSS[:3]:
    box((0, c, 0.235), (X1 - X0, 2.6, 0.04), gravel, bev=0, grp="hund")
# pond in the old lot
pcx, pcy = 31.0, 32.0
cyl((pcx, pcy, 0.22), 11.0, 0.06, mat("pondedge", "#d9c9a3", 0.9), v=28, sy=14.0, grp="hund")
cyl((pcx, pcy, 0.26), 10.0, 0.06, water, v=28, sy=13.0, grp="hund")
box((pcx - 10, pcy, 0.4), (6.0, 1.6, 0.2), mat("deck", "#9a6a45", 0.7, tex="noise", hex2="#7a5235", scale=3), bev=0.03, grp="hund")
def ok_tree(x, y):
    if abs(x - path_pt(y)) < 3.2: return False
    if ((x - pcx) / 12) ** 2 + ((y - pcy) / 15) ** 2 < 1: return False
    if any(abs(y - c) < 2.5 for c in CROSS[:3]) and abs(x) > 8: return False
    return True
n = 0
while n < 130:
    if random.random() < 0.55: x, y = random.uniform(-9, 9), random.uniform(-45, 230)
    elif random.random() < 0.6: x, y = random.uniform(lx0 + 1, lx1 - 1), random.uniform(ly0 + 1, ly1 - 1)
    else:
        c = random.choice(CROSS[:3]); x, y = random.uniform(-70, 70), c + random.uniform(-4.5, 4.5)
    if ok_tree(x, y):
        tree(x, y, random.uniform(0.8, 1.5), grp="hund", kind=9 if random.random() < 0.15 else None); n += 1
flm = [mat("flY", "#f6d04d", 0.8), mat("flR", "#e0475b", 0.8), mat("flW", "#ffffff", 0.8), blossom]
for k in range(220):
    x, y = random.uniform(-9, 9), random.uniform(-40, 200)
    if abs(x - path_pt(y)) < 2: continue
    ico((x, y, 0.3), random.uniform(0.18, 0.3), random.choice(flm), (1, 1, 0.6), grp="hund")
for k in range(10):   # benches along the path
    y = -20 + k * 21; x = path_pt(y) + 2.2
    box((x, y, 0.65), (0.6, 2.0, 0.12), mat("benchw", "#8a5a3b", 0.7, tex="noise", hex2="#6e4630", scale=4), bev=0.02, grp="hund")
    box((x + 0.3, y, 0.95), (0.1, 2.0, 0.5), mat("benchw", "#8a5a3b", 0.7), bev=0.02, grp="hund")

finalize_static()
# ---------------------------------------------------------------- light, world, camera
sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 4.2; sun_d.color = (1.0, 0.84, 0.66); sun_d.angle = math.radians(1.5)
sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(57), 0, math.radians(-120))   # low sun from the west-south-west
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links
bg = wn["Background"]
tc = wn.new("ShaderNodeTexCoord"); sep = wn.new("ShaderNodeSeparateXYZ"); ramp = wn.new("ShaderNodeValToRGB")
wl.new(tc.outputs["Generated"], sep.inputs[0]); wl.new(sep.outputs["Z"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*srgb("#ffd9a8"), 1)
ramp.color_ramp.elements[1].position = 0.16; ramp.color_ramp.elements[1].color = (*srgb("#7fb0e8"), 1)
wl.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.35

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = CAM
TGT = Vector((3.0, 27.0, 0.0))
cam.rotation_euler = (TGT - Vector(CAM)).to_track_quat('-Z', 'Y').to_euler()
cam_d.lens = 26; cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36; cam_d.clip_end = 1500

# ---------------------------------------------------------------- animation
FAR = (0, 0, -500)
def hide(o): o.location = FAR
def set_person(P, x, y, heading, walk_ph=None, look=0.0, arms_up=0.0, z=0.0, bend=0.0):
    r = P["root"]; r.location = (x, y, 0.16 + z); r.rotation_euler = (bend, 0, heading)
    if walk_ph is not None:
        s = math.sin(walk_ph)
        P["legs"][0].rotation_euler = (0.5 * s, 0, 0); P["legs"][1].rotation_euler = (-0.5 * s, 0, 0)
        P["arms"][0].rotation_euler = (-0.4 * s, 0, 0); P["arms"][1].rotation_euler = (0.4 * s, 0, 0)
    else:
        for l_ in P["legs"]: l_.rotation_euler = (0, 0, 0)
        P["arms"][0].rotation_euler = (0, -2.4 * arms_up, 0); P["arms"][1].rotation_euler = (0, 2.4 * arms_up, 0)
    P["head"].rotation_euler = (0, 0, look)

def loop_walk(P, i, tl, x0, y0, x1, y1, speed, phase):
    L = math.hypot(x1 - x0, y1 - y0); u = ((phase * L + speed * tl) % L) / L
    x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    hd = math.atan2(-(x1 - x0), (y1 - y0))     # local +y is forward
    set_person(P, x, y, hd + FACE, walk_ph=tl * speed * 3.2 + i)
    return x, y, hd

# people's "front" is -y in make_person (face hair at +y back) -> rotate so they face the walking direction
FACE = math.pi

R = random.Random(42)
def plan_walkers(n, lanes, speed=(1.1, 1.6)):
    out = []
    for k in range(n):
        x0, y0, x1, y1 = R.choice(lanes)
        if R.random() < 0.5: x0, y0, x1, y1 = x1, y1, x0, y0
        off = R.uniform(-1, 1)
        if abs(x1 - x0) < 1: x0 += off * 1.0; x1 += off * 1.0
        else: y0 += off * 1.0; y1 += off * 1.0
        out.append((x0, y0, x1, y1, R.uniform(*speed), R.random()))
    return out
SIDEWALKS = [(-8.5, -60, -8.5, 240), (8.5, -60, 8.5, 240), (-130, -6.5, 130, -6.5), (-130, 6.5, 130, 6.5),
             (-130, 53.5, 130, 53.5), (-130, 66.5, 130, 66.5)]
ROADLANES = [(-5.0, -60, -5.0, 240), (-1.8, -60, -1.8, 240), (1.8, -60, 1.8, 240), (5.0, -60, 5.0, 240),
             (-130, -2.0, 130, -2.0), (-130, 2.0, 130, 2.0), (-130, 58, 130, 58), (-130, 62, 130, 62)]
PLAN = {
    "S_side": plan_walkers(10, SIDEWALKS),
    "D": plan_walkers(NPEOPLE, ROADLANES * 3 + SIDEWALKS),
    "M": plan_walkers(45, SIDEWALKS),
    "Y": plan_walkers(16, ROADLANES + SIDEWALKS),
    "T": plan_walkers(45, SIDEWALKS),
}
H_PATHS = []
for k in range(26):
    H_PATHS.append((R.uniform(-40, 180), R.choice((-1, 1)), R.uniform(0.9, 1.3), R.random()))
H_SIT = [(R.uniform(-8, 8), R.uniform(-30, 190)) for _ in range(14)]
H_SIT = [(x, y) for (x, y) in H_SIT if abs(x - path_pt(y)) > 2.5][:10]
BIKE_LANES_M = [(-2.8, -35, -2.8, 120), (-1.6, -35, -1.6, 120), (1.8, -35, 1.8, 120), (2.8, -35, 2.8, 120),
                (-60, -2.0, 60, -2.0), (-60, 2.0, 60, 2.0), (-60, 58, 60, 58)]
BIKE_LANES_T = [(-3.9, -60, -3.9, 240), (3.9, -60, 3.9, 240), (-130, -2.0, 130, -2.0), (-130, 58, 130, 58)]
BPLAN = {"M": [], "Y": [], "T": [], "H": []}
for e, n_, lanes, sp in (("M", 40, BIKE_LANES_M, (4.0, 5.5)), ("Y", 8, BIKE_LANES_M, (4, 5)), ("T", 26, BIKE_LANES_T, (4, 5.5))):
    for k in range(n_):
        x0, y0, x1, y1 = R.choice(lanes)
        if R.random() < 0.5: x0, y0, x1, y1 = x1, y1, x0, y0
        BPLAN[e].append((x0 + R.uniform(-0.5, 0.5) * (abs(x1 - x0) < 1), y0, x1, y1, R.uniform(*sp), R.random()))
for k in range(5):
    BPLAN["H"].append((R.uniform(-40, 180), 1 if k % 2 else -1, 3.5, R.random()))
QUEUE = [(8.6 + (k % 3) * 0.75, 22.0 + (k // 3) * 0.85) for k in range(21)]   # crowd at the bus stop (east sidewalk)
GARDENERS = [(lx0 + 4 + R.randrange(4) * 5.6 + 2.3, ly0 + 5 + R.randrange(4) * 10.0 + R.uniform(-2, 2)) for _ in range(7)]

DRIVER_IDX = sorted(range(len(CARS)), key=lambda i: math.hypot(CARS[i]["x"] - 5, (CARS[i]["y"] - 30) * 0.7))
PUFF_SRC = DRIVER_IDX[:NPUFF - len(PARKED)]
def car_pos(C, tl):
    hd = C["h"]; d = C["v"] * tl
    return C["x"] - math.sin(hd) * d, C["y"] + math.cos(hd) * d

def apply_frame(f):
    t = (f - 1) / FPS
    era, tl = era_of(t)
    # ---- static dressing per era
    show_grp("lines", era in "SDM"); show_grp("lines_old", era == "Y")
    show_grp("asph", era != "Y"); show_grp("asph_old", era == "Y")
    show_grp("year", era == "Y")
    show_grp("ten", era == "T")
    show_grp("roofTH", era in "TH")
    show_grp("hund", era == "H")
    show_grp("ivy", era == "H")
    # ---- cars
    vanish_tl = T_VANISH - T_NOW
    for i, C in enumerate(CARS):
        r = C["root"]
        if era == "S" and tl < vanish_tl:
            x, y = car_pos(C, tl); r.location = (x, y, 0.0); r.scale = (1, 1, 1)
        elif era == "S" and tl < vanish_tl + 2 / FPS:      # 2-frame shrink pop
            x, y = car_pos(C, vanish_tl); k = 1 - (tl - vanish_tl) * FPS / 2
            r.location = (x, y, 0.0); r.scale = (1.0 * k + 0.05,) * 3
        else:
            hide(r)
    for i, r in enumerate(PARKED):
        if era == "S" and tl < vanish_tl + 2 / FPS:
            r.location.z = 0.08; k = 1 if tl < vanish_tl else 1 - (tl - vanish_tl) * FPS / 2
            r.scale = (k + 0.05,) * 3
        else:
            r.location.z = -500
    # puffs
    pk = (tl - vanish_tl) / 0.35 if era == "S" else -1
    allc = [car_pos(CARS[i], vanish_tl) for i in PUFF_SRC] + [(r.location.x, r.location.y) for r in PARKED]
    for P_, (x, y) in zip(PUFFS, allc):
        if 0 <= pk < 1:
            s = 0.5 + 1.6 * pk; P_.location = (x, y, 0.8); P_.scale = (s, s * 1.5, s * 0.6)
        else:
            hide(P_)
    puffm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.0 * max(0, 1 - pk) if 0 <= pk < 1 else 0
    puffm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.7 * max(0.0, 1 - pk) ** 1.5 if 0 <= pk < 1 else 0
    # ---- people
    used = 0
    def nxt():
        nonlocal used
        P = PEOPLE[used]; used += 1; return P
    if era == "S":
        for (x0, y0, x1, y1, sp, ph) in PLAN["S_side"]:
            loop_walk(nxt(), used, tl, x0, y0, x1, y1, sp, ph)
        if tl >= vanish_tl:
            kk = tl - vanish_tl
            for i in DRIVER_IDX:
                C = CARS[i]
                if used >= NPEOPLE: break
                x, y = car_pos(C, vanish_tl)
                drop = max(0.0, 0.45 * (1 - kk / 0.18))
                P = nxt()
                look = 0.9 * math.sin(kk * (1.5 + (i % 5) * 0.3) + i)
                up = 0.55 * max(0, 1 - abs(kk - 0.5) / 0.5) if i % 3 == 0 else 0.15
                set_person(P, x + (0.45 if i % 2 else -0.45), y, C["h"] + FACE + look * 0.4, look=look, arms_up=up, z=drop)
    elif era in "DMYT":
        for i, (x0, y0, x1, y1, sp, ph) in enumerate(PLAN[era]):
            if used >= NPEOPLE: break
            loop_walk(nxt(), i, tl, x0, y0, x1, y1, sp, ph)
        if era == "M":
            for i, (x, y) in enumerate(QUEUE):
                set_person(nxt(), x, y, math.radians(-90) + FACE + 0.3 * math.sin(i), look=0.3 * math.sin(tl * 1.3 + i))
        if era == "T":
            for i, (x, y) in enumerate(GARDENERS):
                set_person(nxt(), x, y, i * 1.7, bend=0.5 + 0.15 * math.sin(tl * 2 + i), arms_up=0.0)
    elif era == "H":
        for i, (y0, dirn, sp, ph) in enumerate(H_PATHS):
            y = y0 + dirn * sp * tl
            x = path_pt(y) + (0.6 if dirn > 0 else -0.6)
            dx = path_pt(y + dirn * 0.5) - path_pt(y)
            set_person(nxt(), x, y, math.atan2(-dx, dirn * 0.5) + FACE, walk_ph=tl * sp * 3.2 + i, z=0.1)
        for i, (x, y) in enumerate(H_SIT):
            P = nxt(); set_person(P, x, y, i * 2.1, z=-0.45, look=0.2 * math.sin(tl + i))
            P["legs"][0].rotation_euler = (-1.5, 0, 0); P["legs"][1].rotation_euler = (-1.5, 0, 0)
    for P in PEOPLE[used:]: hide(P["root"])
    # ---- bikes
    bu = 0
    if era in BPLAN:
        for i, pl in enumerate(BPLAN[era]):
            B = BIKES[bu]; bu += 1
            if era == "H":
                y0, dirn, sp, ph = pl; y = y0 + dirn * sp * tl + ph * 3
                x = path_pt(y) + (0.6 if dirn > 0 else -0.6); dx = path_pt(y + dirn * 0.5) - path_pt(y)
                B["root"].location = (x, y, 0.25); B["root"].rotation_euler = (0, 0, math.atan2(-dx, dirn * 0.5))
            else:
                x0, y0, x1, y1, sp, ph = pl
                L = math.hypot(x1 - x0, y1 - y0); u = ((ph * L + sp * tl) % L) / L
                B["root"].location = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 0.06 + (0.1 if era == "T" else 0))
                B["root"].rotation_euler = (0, 0, math.atan2(-(x1 - x0), (y1 - y0)))
            ph2 = tl * sp * 2.0 + i
            B["rider"]["legs"][0].rotation_euler = (math.radians(-60) + 0.4 * math.sin(ph2), 0, 0)
            B["rider"]["legs"][1].rotation_euler = (math.radians(-60) - 0.4 * math.sin(ph2), 0, 0)
            B["rider"]["root"].rotation_euler = (0, 0, FACE)
    for B in BIKES[bu:]: hide(B["root"])
    # ---- buses / trams
    if era == "M":
        BUS1.location = (5.25, 30.0, 0.0); BUS1.rotation_euler = (0, 0, 0)                      # at the stop
        BUS2.location = (-5.25, 70 - 5.0 * tl, 0.0); BUS2.rotation_euler = (0, 0, math.pi)       # driving south
    else:
        hide(BUS1); hide(BUS2)
    if era == "T":
        TRAM.location = (0.0, -10 + 5.5 * tl, 0.15); TRAM.rotation_euler = (0, 0, 0)
        TRAM2.location = (0.0, 150 - 4.0 * tl, 0.15); TRAM2.rotation_euler = (0, 0, math.pi)
    elif era == "H":
        hide(TRAM); TRAM2.location = (-100, 300, 0)
        hide(TRAM2)
    else:
        hide(TRAM); hide(TRAM2)

def _h(scene, *a): apply_frame(scene.frame_current)
bpy.app.handlers.frame_change_pre.append(_h)

sc.render.engine = 'CYCLES'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
try: sc.cycles.device = 'CPU'
except Exception: pass
sc.render.use_persistent_data = True
sc.render.resolution_x = RESX; sc.render.resolution_y = RESY
try: sc.view_settings.look = 'AgX - Punchy'
except Exception:
    try: sc.view_settings.look = 'Punchy'
    except Exception: pass
sc.render.image_settings.file_format = 'PNG'
os.makedirs(OUT, exist_ok=True)
print("objects:", len(bpy.data.objects))
if FRAMES:
    for fr in FRAMES:
        sc.frame_set(fr); sc.render.filepath = OUT + "/f_%04d.png" % fr
        bpy.ops.render.render(write_still=True)
else:
    sc.frame_start, sc.frame_end = START, END
    sc.render.filepath = OUT + "/f_"
    bpy.ops.render.render(animation=True)
