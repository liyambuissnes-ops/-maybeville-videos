import bpy, random, math, sys, os, json
import bmesh
from mathutils import Vector, Quaternion, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/home/claude/v2/test", "1,2", "0"]
OUT = argv[0]
FRAMES = [int(x) for x in argv[1].split(",")] if "," in argv[1] else None
START, END = int(argv[1].split(",")[0]), int(argv[2])
PROJ_MODE = "proj" in sys.argv
SAMPLES = 8
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/home/claude/v2"

random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FPS = 24
TOTAL = 35 * FPS
sc.render.fps = FPS

MATS = {}
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def mat(name, hexcol, rough=0.85, emit=0.0, metal=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexcol), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(hexcol), 1)
        b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m

# ---------- rounded geometry ----------
_MESH = {}
def _rbox_mesh(size, bev, segs):
    key = (round(size[0], 4), round(size[1], 4), round(size[2], 4), round(bev, 4), segs)
    if key in _MESH: return _MESH[key]
    me = bpy.data.meshes.new("rb"); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    for f in bm.faces: f.smooth = False
    if bev > 0.002:
        r = bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bev, segments=segs,
                            profile=0.5, affect='EDGES', clamp_overlap=True)
        for f in r["faces"]: f.smooth = True
    bm.to_mesh(me); bm.free()
    me.materials.append(None)
    _MESH[key] = me
    return me

def _link(me, loc, m, parent, rot, scale=(1, 1, 1)):
    o = bpy.data.objects.new("o", me); sc.collection.objects.link(o)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    if parent: o.parent = parent
    return o

BEV_DEFAULT = 0.05
def box(loc, size, m, parent=None, rot=(0, 0, 0), bev=None, segs=2):
    mn = min(size)
    if bev is None: bev = min(BEV_DEFAULT, 0.22 * mn) if mn >= 0.03 else 0.0
    return _link(_rbox_mesh(size, min(bev, 0.49 * mn), segs), loc, m, parent, rot)

def _cyl_mesh(v):
    key = ("cyl", v)
    if key in _MESH: return _MESH[key]
    me = bpy.data.meshes.new("cyl"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=1.0, radius2=1.0, depth=1.0)
    for f in bm.faces: f.smooth = len(f.verts) == 4
    bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH[key] = me
    return me

def cyl(loc, r, d, m, parent=None, rot=(0, 0, 0), v=20):
    return _link(_cyl_mesh(v), loc, m, parent, rot, (r, r, d))

def _sph_mesh():
    if "sph" in _MESH: return _MESH["sph"]
    me = bpy.data.meshes.new("sph"); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH["sph"] = me
    return me

def sph(loc, r, m, parent=None, sz=(1, 1, 1)):
    return _link(_sph_mesh(), loc, m, parent, (0, 0, 0), (r * sz[0], r * sz[1], r * sz[2]))

def ico(loc, r, m, sz=(1, 1, 1)):
    return sph(loc, r, m, None, sz)

def empty(name, loc=(0, 0, 0), parent=None, quat=False):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e)
    e.location = loc
    if parent: e.parent = parent
    if quat: e.rotation_mode = 'QUATERNION'
    return e

FEATURES = [(-1, 20), (1, 34), (1, 28), (1, 21), (-1, 60), (-1, 88)]
def near_feature(s, y, r=4.5):
    return any(fs == s and abs(fy - y) < r for fs, fy in FEATURES)

exec(open(os.path.join(HERE, "town_part.py")).read())

# ---------- shop window (mirror) for the twist ----------
MY = 88.0
MIRROR_X = -6.74
box((-6.88, MY, 1.6), (0.24, 3.6, 3.2), mat("shopframe", "#23262d", 0.5), bev=0.04)
box((-6.76, MY, 1.55), (0.04, 3.0, 2.5), mat("mirror", "#c9d2dc", 0.03, metal=1.0), bev=0.0)
box((-6.7, MY, 3.05), (0.12, 3.3, 0.5), mat("signbg", "#2b2f3a", 0.5))
bpy.ops.object.text_add(location=(-6.63, MY, 2.97), rotation=(math.radians(90), 0, math.radians(90)))
tx = bpy.context.object; tx.data.body = "OPEN LATE"; tx.data.align_x = 'CENTER'; tx.data.extrude = 0.01; tx.data.size = 0.2
tx.data.materials.append(mat("neon", "#ff6fae", 0.4, 6.0))

# ---------- arcade (interior set) ----------
AY = -200.0
def build_arcade():
    floor = mat("arcfloor", "#1c1730", 0.4); wall = mat("arcwall", "#241b3d", 0.9)
    box((0.9, AY, -0.05), (9, 8, 0.1), floor, bev=0.0)
    for k in range(-3, 4):                                   # checker strips
        box((k * 1.0, AY, 0.002), (0.04, 8, 0.004), mat("arcline", "#3a2f63", 0.5), bev=0.0)
    box((-3.2, AY, 2.0), (0.2, 8, 4.0), wall, bev=0.0)
    box((5.1, AY, 2.0), (0.2, 8, 4.0), wall, bev=0.0)
    box((0.9, AY - 4.0, 2.0), (9, 0.2, 4.0), wall, bev=0.0)
    box((0.9, AY + 4.0, 2.0), (9, 0.2, 4.0), wall, bev=0.0)
    box((0.9, AY, 4.0), (9, 8, 0.2), wall, bev=0.0)
    neon = [mat("neonp", "#ff4fa3", 0.4, 8.0), mat("neonb", "#3fc9ff", 0.4, 8.0), mat("neony", "#ffd84a", 0.4, 6.0)]
    box((-3.08, AY, 3.2), (0.05, 7.6, 0.06), neon[0])
    box((-3.08, AY, 0.25), (0.05, 7.6, 0.06), neon[1])
    box((0, AY + 3.88, 3.2), (6.6, 0.05, 0.06), neon[1])
    box((0, AY - 3.88, 3.2), (6.6, 0.05, 0.06), neon[0])
    # back-row cabinets facing +x (screens toward camera, behind the players)
    cols = ["#5b2bd6", "#d6332b", "#1f8fd6", "#2bb36b", "#d6a12b"]
    for i, yy in enumerate([-3.0, -1.8, -0.6, 0.6, 1.8, 3.0]):
        cm = mat("cab%d" % i, cols[i % len(cols)], 0.5)
        x = -2.55
        box((x, AY + yy, 0.95), (0.85, 0.95, 1.9), cm, bev=0.06)
        box((x + 0.44, AY + yy, 1.42), (0.04, 0.72, 0.6), neon[i % 2], bev=0.01)
        box((x + 0.48, AY + yy, 1.02), (0.25, 0.9, 0.08), mat("panel", "#16131f", 0.5), bev=0.02)
        box((x + 0.3, AY + yy, 1.98), (0.3, 0.95, 0.22), neon[2], bev=0.03)
    # the two-player cabinet the boys play (invisible to camera; its glow lights them)
    cab = []
    cab.append(box((2.55, AY, 0.95), (0.9, 1.7, 1.9), mat("cabmain", "#2b2b6b", 0.5), bev=0.06))
    scr = mat("cabscreen", "#6fc7ff", 0.3, 5.0)
    cab.append(box((2.1, AY, 1.55), (0.04, 1.3, 0.7), scr, bev=0.0))
    cab.append(box((2.0, AY, 1.05), (0.35, 1.6, 0.08), mat("panel", "#16131f", 0.5), bev=0.02))
    for o in (cab[0], cab[1]): o.visible_camera = False
    bcol = [mat("btnr", "#ff3b4a", 0.4, 1.5), mat("btny", "#ffd84a", 0.4, 1.5), mat("btnb", "#3fc9ff", 0.4, 1.5)]
    stickm = mat("stick", "#2b2b2f", 0.4)
    for py_ in (AY - 0.42, AY + 0.42):
        cyl((1.92, py_ - 0.16, 1.15), 0.015, 0.1, stickm)
        sph((1.92, py_ - 0.16, 1.2), 0.045, bcol[0])
        for k in range(3):
            cyl((1.90, py_ + 0.08 + k * 0.09, 1.105), 0.032, 0.03, bcol[k])
    # visible stools / props
    for dy in (-1.2, 1.2):
        cyl((0.3, AY + dy + 1.6, 0.35), 0.22, 0.06, mat("stool", "#d94c7a", 0.5))
        cyl((0.3, AY + dy + 1.6, 0.18), 0.04, 0.34, mat("lamp", "#2f3640", 0.5))
    for k, yy in enumerate((-3.4, 3.4)):
        L = bpy.data.lights.new("arcfill%d" % k, 'POINT'); L.energy = 60; L.color = (0.7, 0.4, 1.0) if k else (0.3, 0.7, 1.0)
        o = bpy.data.objects.new("arcfill", L); sc.collection.objects.link(o); o.location = (0.5, AY + yy, 3.0)
    A = bpy.data.lights.new("screenglow", 'AREA'); A.energy = 70; A.size = 1.2; A.color = (0.55, 0.8, 1.0)
    o = bpy.data.objects.new("screenglow", A); sc.collection.objects.link(o); o.location = (2.05, AY, 1.6)
    o.rotation_euler = (0, math.radians(90), 0)
    return [A]
ARC_LIGHTS = build_arcade()

# ---------- rooftop (sunset + night) ----------
RY = -300.0
def build_roof():
    roof = mat("roof", "#8c8478", 0.9); led = mat("ledge", "#b7ad9f", 0.85)
    box((0, RY, -0.1), (14, 10, 0.2), roof, bev=0.0)
    box((0, RY + 4.7, 0.25), (14, 0.6, 0.5), led, bev=0.06)         # front ledge (they sit here)
    box((-6.7, RY, 0.25), (0.6, 10, 0.5), led, bev=0.06)
    box((6.7, RY, 0.25), (0.6, 10, 0.5), led, bev=0.06)
    box((3.5, RY - 2.0, 0.6), (1.2, 1.2, 1.2), mat("hvac", "#9aa3ab", 0.4), bev=0.08)
    box((-4.0, RY - 3.0, 1.0), (0.9, 0.9, 2.0), mat("vent", "#7c858f", 0.5), bev=0.08)
    cyl((-4.0, RY + 1.5, 1.2), 0.6, 2.4, mat("tank", "#a0603a", 0.7))
    # strings of bulbs
    bm_ = mat("bulbs", "#fff1c9", 0.3, 6.0)
    for i in range(9):
        x = -6 + i * 0.7; z = 2.6 - 0.25 * math.sin(i / 8 * math.pi)
        sph((x, RY - 1.0, z), 0.06, bm_)
    # skyline: building blocks below and ahead
    random.seed(4)
    sky = []
    for i in range(60):
        x = random.uniform(-150, 150); y = RY + random.uniform(45, 220); h = random.uniform(3, 14 + (y - RY) / 14)
        w = random.uniform(6, 16)
        o = box((x, y, h / 2 - 22), (w, w, h + 22), mat("sky%d" % (i % 4), ["#4a3d5a", "#5a4a66", "#3d3450", "#66506e"][i % 4], 0.9), bev=0.0)
        sky.append(o)
        for k in range(max(0, int((h - 1.5) // 3))):
            if random.random() < 0.5:
                box((x + random.uniform(-w / 3, w / 3), y - w / 2 - 0.02, k * 3 + 1.5 + random.uniform(-0.3, 0.3)), (0.9, 0.05, 1.1),
                    mat("winlit", "#ffd28a", 0.5, 3.0), bev=0.0)
    sun_m = mat("sundisk", "#ffb35c", 0.5, 18.0)
    sunb = sph((6, RY + 330, 8.0), 24, sun_m)
    return sunb
SUNBALL = build_roof()
WINS = [o for o in bpy.data.objects if o.type == 'MESH' and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name == 'winlit']
def build_sky():
    m = bpy.data.materials.new("skygrad"); m.use_nodes = True
    nt = m.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    tc = nodes.new("ShaderNodeTexCoord"); sep = nodes.new("ShaderNodeSeparateXYZ"); mr = nodes.new("ShaderNodeMapRange")
    ramp = nodes.new("ShaderNodeValToRGB"); em = nodes.new("ShaderNodeEmission"); out = nodes.new("ShaderNodeOutputMaterial")
    mr.inputs["From Min"].default_value = -0.05; mr.inputs["From Max"].default_value = 0.8
    mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = 1.0; mr.clamp = True
    stops = [(0.0, "#ff8c3a"), (0.10, "#ff7a52"), (0.30, "#d9618a"), (0.60, "#7a5aa8"), (1.0, "#2a3a7a")]
    cr = ramp.color_ramp
    while len(cr.elements) < len(stops): cr.elements.new(0.5)
    for el, (pos, hx) in zip(cr.elements, stops):
        el.position = pos; el.color = (*srgb(hx), 1)
    em.inputs["Strength"].default_value = 1.4
    links.new(tc.outputs["Object"], sep.inputs[0]); links.new(sep.outputs["Z"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], ramp.inputs["Fac"]); links.new(ramp.outputs["Color"], em.inputs["Color"])
    links.new(em.outputs[0], out.inputs["Surface"])
    o = sph((0, RY, 0), 1.0, m); o.scale = (600, 600, 600); o.visible_shadow = False
    return o
SKY = build_sky()

# ================= characters =================
skin = mat("skin", "#e7b48f", 0.6); black = mat("eye", "#111111", 0.4); mouthm = mat("mouth", "#7a3530", 0.6)
sclera = mat("sclera", "#ffffff", 0.3); hl = mat("hl", "#ffffff", 0.2, 2.0)
shoe = mat("shoe", "#2a1f1a", 0.6); belt = mat("belt", "#4a3426", 0.6)
cheek = mat("cheek", "#f08f86", 0.7)

UP = Vector((0, 0, -1))
def two_bone(S, T, L1, L2, pole):
    S, T, pole = Vector(S), Vector(T), Vector(pole)
    d = T - S; dist = max(0.05, min(d.length, L1 + L2 - 1e-3)); dr = d.normalized()
    ca = (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist); a = math.acos(max(-1, min(1, ca)))
    p = pole - dr * pole.dot(dr)
    p = p.normalized() if p.length > 1e-6 else Vector((0, 1, 0))
    E = S + dr * math.cos(a) * L1 + p * math.sin(a) * L1
    H = S + dr * dist
    q1 = UP.rotation_difference((E - S).normalized())
    qw = UP.rotation_difference((H - E).normalized())
    return q1, q1.inverted() @ qw, qw

def make_char(name, shirt, pants, hair, style="short", apron=False):
    C = {"name": name}
    root = empty(name); C["root"] = root
    sm, pm, hm = mat(name + "s", shirt, 0.8), mat(name + "p", pants), mat(name + "h", hair, 0.7)
    box((0, 0, 1.22), (0.62, 0.36, 0.68), sm, root, bev=0.12, segs=3)
    box((0, 0, 0.92), (0.63, 0.37, 0.07), belt, root, bev=0.03)
    cyl((0, 0, 1.62), 0.1, 0.14, skin, root)
    if apron: box((0, -0.18, 1.05), (0.48, 0.03, 0.6), mat("apron", "#2f5d50"), root, bev=0.012)
    hp = empty(name + "head", (0, 0, 1.94), root); C["head"] = hp
    box((0, 0, 0), (0.52, 0.5, 0.52), skin, hp, bev=0.15, segs=4)
    # ears
    for ex in (-0.265, 0.265): sph((ex, 0.02, -0.0), 0.05, skin, hp, (0.6, 1, 1.2))
    if style == "quiff":
        box((0, 0.02, 0.27), (0.56, 0.54, 0.16), hm, hp, bev=0.07, segs=3)
        box((0, -0.06, 0.4), (0.46, 0.36, 0.22), hm, hp, bev=0.1, segs=3)
        box((0, 0.26, 0.05), (0.54, 0.06, 0.38), hm, hp, bev=0.03)
        box((-0.27, 0.06, 0.12), (0.05, 0.36, 0.2), hm, hp, bev=0.02)
        box((0.27, 0.06, 0.12), (0.05, 0.36, 0.2), hm, hp, bev=0.02)
    else:
        box((0, 0.03, 0.27), (0.56, 0.54, 0.16), hm, hp, bev=0.07, segs=3)
        box((0, -0.245, 0.2), (0.5, 0.07, 0.1), hm, hp, bev=0.03)
        box((-0.27, 0.06, 0.12), (0.05, 0.36, 0.2), hm, hp, bev=0.02)
        box((0.27, 0.06, 0.12), (0.05, 0.36, 0.2), hm, hp, bev=0.02)
        box((0, 0.26, 0.05), (0.54, 0.06, 0.38), hm, hp, bev=0.03)
    C["eyes"] = []
    for ex in (-0.1, 0.1):
        e = empty(name + "eye", (ex, -0.252, 0.04), hp); C["eyes"].append(e)
        box((0, 0, 0), (0.13, 0.02, 0.15), sclera, e, bev=0.008)
        box((0.008, -0.011, -0.01), (0.075, 0.02, 0.095), black, e, bev=0.008)
        box((0.026, -0.022, 0.022), (0.024, 0.01, 0.024), hl, e, bev=0.0)
    for ex in (-0.17, 0.17): sph((ex, -0.245, -0.08), 0.04, cheek, hp, (1, 0.2, 0.6))
    C["browL"] = empty(name + "bl", (-0.1, -0.262, 0.165), hp); box((0, 0, 0), (0.12, 0.02, 0.035), black, C["browL"], bev=0.008)
    C["browR"] = empty(name + "br", (0.1, -0.262, 0.165), hp); box((0, 0, 0), (0.12, 0.02, 0.035), black, C["browR"], bev=0.008)
    C["mouth"] = empty(name + "m", (0, -0.258, -0.14), hp)
    C["mc"] = box((0, 0, 0), (1, 1, 1), mouthm, C["mouth"], bev=0.3, segs=3)
    C["mL"] = box((-0.06, 0, 0), (0.04, 0.02, 0.028), mouthm, C["mouth"], bev=0.009)
    C["mR"] = box((0.06, 0, 0), (0.04, 0.02, 0.028), mouthm, C["mouth"], bev=0.009)
    sph((0, -0.262, -0.03), 0.04, mat("nose", "#d9a07c", 0.6), hp, (1, 0.8, 1))
    for side, sx in (("L", -0.42), ("R", 0.42)):
        sh = empty(name + "sh" + side, (sx, 0, 1.5), root, quat=True)
        sph((0, 0, -0.02), 0.11, sm, sh)
        box((0, 0, -0.17), (0.2, 0.22, 0.38), sm, sh, bev=0.08, segs=3)
        el = empty(name + "el" + side, (0, 0, -0.34), sh, quat=True)
        box((0, 0, -0.15), (0.17, 0.2, 0.32), sm, el, bev=0.07, segs=3)
        hd = empty(name + "hd" + side, (0, 0, -0.32), el, quat=True)
        sph((0, 0, -0.07), 0.085, skin, hd, (0.95, 1.05, 1.0))
        th = sph((0, -0.07, -0.13), 0.035, skin, hd, (1, 1, 1.5))
        C["sh" + side], C["el" + side], C["hd" + side], C["th" + side] = sh, el, hd, th
    for side, sx in (("L", -0.16), ("R", 0.16)):
        hip = empty(name + "hip" + side, (sx, 0, 0.9), root, quat=True)
        box((0, 0, -0.22), (0.27, 0.32, 0.46), pm, hip, bev=0.09, segs=3)
        kn = empty(name + "kn" + side, (0, 0, -0.45), hip, quat=True)
        box((0, 0, -0.2), (0.25, 0.3, 0.42), pm, kn, bev=0.09, segs=3)
        box((0, -0.06, -0.41), (0.28, 0.42, 0.11), shoe, kn, bev=0.05, segs=3)
        C["hip" + side], C["kn" + side] = hip, kn
    return C

def qx(a): return Quaternion((1, 0, 0), a)

def pose(C, armL=None, armR=None, legs=None, head=(0, 0, 0), brows=(0, 0), blink=0.0, smile=0.0, talk=0.0,
         thumb=(False, False), poleL=(0.2, 0.6, -1), poleR=(0.2, 0.6, -1)):
    out = {}
    for side, tgt, pole in (("L", armL, poleL), ("R", armR, poleR)):
        S = C["sh" + side].location
        if tgt is None: tgt = (S.x * 1.08, 0.02, S.z - 0.72)
        p = Vector(pole); p.x = abs(p.x) * (1 if side == "R" else -1)
        q1, q2, qw = two_bone(S, tgt, 0.34, 0.39, p)
        C["sh" + side].rotation_quaternion = q1; C["el" + side].rotation_quaternion = q2
        C["hd" + side].rotation_quaternion = Quaternion()
        out[side] = qw
    if legs is None: legs = ((0, 0), (0, 0))
    for side, (a, b) in zip(("L", "R"), legs):
        C["hip" + side].rotation_quaternion = qx(a); C["kn" + side].rotation_quaternion = qx(b)
    C["head"].rotation_euler = head
    C["browL"].rotation_euler = (0, brows[0], 0); C["browR"].rotation_euler = (0, brows[1], 0)
    for e in C["eyes"]: e.scale = (1, 1, max(0.08, 1 - blink))
    C["mL"].location = (-0.06, 0, 0.02 * smile); C["mR"].location = (0.06, 0, 0.02 * smile)
    C["mc"].scale = (0.1 + 0.03 * abs(smile), 0.02, 0.03 + 0.06 * talk)
    C["thL"].hide_render = not thumb[0]; C["thR"].hide_render = not thumb[1]
    return out

def gait(t, speed=1.7):
    ph = t * 2 * math.pi * speed
    s = math.sin(ph)
    legs = ((-0.45 * s, 0.7 * max(0, math.sin(ph + 1.2))), (0.45 * s, 0.7 * max(0, math.sin(ph + 1.2 + math.pi))))
    return legs, 0.18 * s, abs(math.cos(ph)) * 0.03

ME = make_char("me", "#3f7fc4", "#2d3550", "#3b2618")
BAR = make_char("bar", "#f4f1ea", "#2a2a2a", "#1b1b1b", apron=True)
FR = make_char("fr", "#e0a23c", "#4a5a3a", "#5a3a22", style="quiff")
PEDS = [make_char("pa", "#c0504d", "#2d3550", "#6b4a2b"), make_char("pb", "#5aa07a", "#3a3a3a", "#222222"),
        make_char("pc", "#8d6cc4", "#2a2f3a", "#c9a36b", style="quiff"), make_char("pd", "#e8b04a", "#3a4a6a", "#2b1a10")]
ALL = {"me": ME, "bar": BAR, "fr": FR, "pa": PEDS[0], "pb": PEDS[1], "pc": PEDS[2], "pd": PEDS[3]}

def prop_cup(parent):
    p = empty("cup", (0, 0, 0), parent, quat=True)
    c = cyl((0, 0, 0), 0.1, 0.26, mat("kraft", "#c98b4f", 0.7), p)
    l = cyl((0, 0, 0.145), 0.105, 0.04, white, p)
    s = cyl((0, 0, 0.0), 0.103, 0.09, mat("sleeve", "#5a3b2a", 0.8), p)
    return p, [c, l, s]

cupMe, cupMe_objs = prop_cup(ME["hdR"])
cupBar, cupBar_objs = prop_cup(BAR["hdR"])

def attach(prop, qw, offset_root, rot_root):
    inv = qw.inverted()
    prop.location = inv @ (Vector(offset_root)) + Vector((0, 0, -0.07))
    prop.rotation_quaternion = inv @ rot_root

def show(objs, vis):
    for o in objs: o.hide_render = not vis

def look(cam, tgt): return (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler()
def lerp(a, b, k): return a + (b - a) * max(0, min(1, k))
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def lerpv(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def blink_at(t, period=3.1, off=0.0):
    p = (t + off) % period
    return 1.0 if p < 0.09 else 0.0
def talk_at(t, a, b):
    return (0.5 + 0.5 * math.sin(t * 22)) if a <= t <= b else 0.0

bpy.ops.object.light_add(type='SUN'); sunobj = bpy.context.object; sun = sunobj.data; sun.angle = math.radians(2)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
shoplight = bpy.data.lights.new("shop", 'AREA'); shoplight.size = 2.5; shoplight.color = (1.0, 0.75, 0.55)
sl = bpy.data.objects.new("shop", shoplight); sc.collection.objects.link(sl)
sl.location = (-6.3, MY, 2.95); sl.rotation_euler = (0, math.radians(-50), 0); sl.visible_glossy = False
rooflight = bpy.data.lights.new("roofbulbs", 'AREA'); rooflight.size = 6; rooflight.color = (1.0, 0.8, 0.55)
rl = bpy.data.objects.new("roofbulbs", rooflight); sc.collection.objects.link(rl); rl.location = (0, RY - 1.0, 3.2)
cafefill = bpy.data.lights.new("cafefill", 'AREA'); cafefill.size = 3.0; cafefill.color = (1.0, 0.93, 0.82)
cf = bpy.data.objects.new("cafefill", cafefill); sc.collection.objects.link(cf)
cf.location = (-1.2, CY - 2.2, 3.4); cf.rotation_euler = look((-1.2, CY - 2.2, 3.4), (-5.0, CY + 0.2, 1.4))

UPRIGHT = Quaternion()
SIT = ((-math.pi / 2, math.pi / 2), (-math.pi / 2, math.pi / 2))

ME_OBJS = [o for o in ME['root'].children_recursive if o.type == 'MESH']
def park(C, loc):
    C["root"].location = loc; pose(C)

def apply_frame(f):
    t = (f - 1) / FPS
    # ---- lighting per section ----
    shoplight.energy = 0; rooflight.energy = 0
    cafefill.energy = 700 if 5.0 <= t < 10.0 else 0
    if t < 15.0:
        sunobj.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35)); sun.energy = 5.4; sun.color = (1.0, 0.9, 0.76)
        bg.inputs[0].default_value = (0.25, 0.5, 1.0, 1); bg.inputs[1].default_value = 1.0
    elif t < 20.0:   # arcade interior
        sun.energy = 0.0; bg.inputs[0].default_value = (0.02, 0.01, 0.04, 1); bg.inputs[1].default_value = 0.2
    elif t < 25.0:   # sunset
        sunobj.rotation_euler = (math.radians(84), 0, math.radians(185)); sun.energy = 4.2; sun.color = (1.0, 0.5, 0.25)
        bg.inputs[0].default_value = (1.0, 0.55, 0.3, 1); bg.inputs[1].default_value = 1.1
        rooflight.energy = 260
    elif t < 30.0:   # rooftop night
        sunobj.rotation_euler = (math.radians(55), 0, math.radians(150)); sun.energy = 0.5; sun.color = (0.55, 0.65, 1.0)
        bg.inputs[0].default_value = (0.05, 0.06, 0.16, 1); bg.inputs[1].default_value = 0.6
        rooflight.energy = 180
    else:            # street night
        sunobj.rotation_euler = (math.radians(55), 0, math.radians(-60)); sun.energy = 0.45; sun.color = (0.55, 0.65, 1.0)
        bg.inputs[0].default_value = (0.04, 0.05, 0.13, 1); bg.inputs[1].default_value = 0.6
        shoplight.energy = 260
    SUNBALL.hide_render = not (20.0 <= t < 25.0)
    SKY.hide_render = not (20.0 <= t < 25.0)
    for _o in ME_OBJS: _o.visible_camera = not (t >= 30.0)
    for _o in WINS: _o.hide_render = True

    # ---- defaults: park everyone far away ----
    for i, C in enumerate(ALL.values()):
        park(C, (40 + i * 3, -50, 0))
    vis = dict(cupme=False, cupbar=False)
    lens, bob = 28, 0.0

    if t < 5.0:  # S1 POV: walking up the street, strangers with numbers
        y = lerp(25.6, 30.4, t / 5.0)
        peds = [(PEDS[0], 6.2, 40.5, -1, 1.05), (PEDS[2], 4.25, 30.0, 1, 1.0)]
        for i, (P, x, y0, dirn, sp) in enumerate(peds):
            P["root"].location = (x, y0 + dirn * sp * t, 0.16); P["root"].rotation_euler = (0, 0, 0 if dirn < 0 else math.pi)
            lg, sw2, bb = gait(t + i * 0.37, 1.5)
            pose(P, legs=lg, armL=(-0.45, -0.18 * math.sin(t * 9.4 + i), 0.8), armR=(0.45, 0.18 * math.sin(t * 9.4 + i), 0.8),
                 blink=blink_at(t, 3.0, i), smile=0.4, head=(0, 0, 0.35 * ease((t - 2.6) / 0.5) if i == 0 else 0))
            P["head"].location = (0, 0, 1.94 + bb)
        PEDS[3]["root"].location = (4.6, 44.0, 0.16); PEDS[3]["root"].rotation_euler = (0, 0, math.radians(-20))
        pose(PEDS[3], blink=blink_at(t, 2.8, 0.3), smile=0.6, head=(0, 0, 0.3), talk=talk_at(t, 1.0, 2.0))
        PEDS[1]["root"].location = (-5.3, 40.0 - 0.9 * t, 0.16); PEDS[1]["root"].rotation_euler = (0, 0, 0)
        lg, sw2, bb = gait(t + 0.8, 1.4)
        pose(PEDS[1], legs=lg, armL=(-0.45, -0.15 * math.sin(t * 8.8), 0.8), armR=(0.45, 0.15 * math.sin(t * 8.8), 0.8))
        step = abs(math.cos(t * 2 * math.pi * 0.85))
        cl = (5.0 + 0.025 * math.sin(t * 2 * math.pi * 0.85), y, 2.12 + 0.035 * step)
        camtgt = (5.0 + 0.9 * math.sin(t * 0.7 - 0.4), y + 9.0, 1.85); lens = 24
    elif t < 10.0:  # S2 cafe, barista 18,000
        BAR["root"].location = (-5.75, CY, 0.16); BAR["root"].rotation_euler = (0, 0, math.radians(90))
        ME["root"].location = (-4.15, CY + 0.1, 0.16); ME["root"].rotation_euler = (0, 0, math.radians(-90))
        tt = t - 5.0
        kb = ease((tt - 0.3) / 0.7) - ease((tt - 1.7) / 0.6)
        qb = pose(BAR, armR=lerpv((0.45, 0.0, 0.8), (0.25, -0.75, 1.25), kb), blink=blink_at(t, 2.7, 0.8), smile=0.7,
                  talk=talk_at(tt, 0.4, 1.2))
        vis["cupbar"] = tt < 1.4
        attach(cupBar, qb["R"], (-0.12, -0.05, 0.1), UPRIGHT)
        if tt < 1.4:
            k = ease((tt - 0.8) / 0.6)
            pose(ME, armR=lerpv((0.46, 0.0, 0.8), (0.25, -0.62, 1.25), k), blink=blink_at(t), head=(-0.08, 0, 0))
        else:
            k = ease((tt - 1.5) / 0.5)
            tgt = lerpv((0.25, -0.62, 1.25), (0.3, -0.38, 1.3), k)
            qw = pose(ME, armR=tgt, poleR=(1, 0.2, -1), blink=blink_at(t, 2.6, 0.2), head=(-0.08, 0, 0),
                      brows=(0.25, -0.25) if tt > 2.4 else (0, 0), smile=0.3)
            vis["cupme"] = True
            attach(cupMe, qw["R"], (0.06, -0.08, 0.06), UPRIGHT)
        cl = (lerp(-1.4, -1.7, tt / 5) + 0.02 * math.sin(t * 1.4), CY - 3.4, 1.8 + 0.02 * math.sin(t * 1.9))
        camtgt = (-4.95, CY + 0.1, 1.6)
    elif t < 15.0:  # S3 POV: best friend waves at the camera, red 2
        tt = t - 10.0
        FR["root"].location = (4.75, 34.8, 0.16); FR["root"].rotation_euler = (0, 0, math.radians(lerp(8, 0, ease(tt / 0.8))))
        wave_on = 0.35 < tt < 3.3
        wv = 0.14 * math.sin(tt * 13) if wave_on else 0.0
        up = ease((tt - 0.35) / 0.4) - ease((tt - 3.3) / 0.5)
        armR = lerpv((0.46, 0.02, 0.8), (0.58 + wv, -0.12, 2.28), up)
        pose(FR, blink=blink_at(t, 3.3, 1.4), smile=1.0 if tt < 3.4 else 0.7,
             talk=talk_at(tt, 0.5, 1.3) + talk_at(tt, 3.7, 4.4),
             armR=armR, poleR=(1, 0.3, 0), brows=(-0.05, 0.05), head=(-0.05, 0, 0.12 * math.sin(tt * 1.4)))
        lg, sw, bb = gait(t + 0.3, 1.3)
        if tt > 3.2: lg = ((0, 0), (0, 0))
        PEDS[1]["root"].location = (-5.3, 40.0 - 0.9 * (t - 5.0), 0.16); PEDS[1]["root"].rotation_euler = (0, 0, 0)
        l2, s2_, b2 = gait(t + 0.8, 1.4)
        pose(PEDS[1], legs=l2, armL=(-0.45, -0.15 * math.sin(t * 8.8), 0.8), armR=(0.45, 0.15 * math.sin(t * 8.8), 0.8))
        walk = ease(min(1.0, tt / 3.4))
        step = abs(math.cos(t * 2 * math.pi * 0.85)) * (1 - walk * 0.0) * (1 if tt < 3.4 else 0)
        cl = (4.75 + 0.02 * math.sin(t * 1.3), lerp(28.6, 31.0, walk), 2.12 + 0.03 * step)
        camtgt = (4.75, 34.8, lerp(1.9, 1.98, tt / 5)); lens = lerp(26, 30, ease(tt / 5))
    elif t < 20.0:  # S4 arcade
        tt = t - 15.0
        for C, yy in ((ME, AY - 0.42), (FR, AY + 0.42)):
            C["root"].location = (1.42, yy, 0.0); C["root"].rotation_euler = (0, 0, math.radians(90))
        mash = 0.03 * math.sin(tt * 26); mash2 = 0.03 * math.sin(tt * 23 + 1)
        turn = ease((tt - 2.6) / 0.35) - ease((tt - 4.2) / 0.4)
        laugh = turn > 0.3
        pose(ME, armR=(0.16, -0.5, 1.12 + mash), armL=(-0.16, -0.5, 1.12 - mash), poleR=(1, 0.3, -1), poleL=(1, 0.3, -1),
             head=(0.12 * (1 - turn), 0, -0.55 * turn), smile=1.0 if laugh else 0.4, talk=talk_at(tt, 2.7, 3.9),
             brows=(0.0, 0.0) if not laugh else (-0.05, 0.05), blink=blink_at(t, 2.4))
        pose(FR, armR=(0.16, -0.5, 1.12 + mash2), armL=(-0.16, -0.5, 1.12 - mash2), poleR=(1, 0.3, -1), poleL=(1, 0.3, -1),
             head=(0.12 * (1 - turn), 0, 0.55 * turn), smile=1.0, talk=talk_at(tt, 2.8, 4.0) + talk_at(tt, 0.5, 1.2),
             brows=(0.0, 0.0) if tt < 2.5 else (-0.05, 0.05), blink=blink_at(t, 2.9, 1.1))
        for C in (ME, FR): C["head"].location = (0, 0, 1.94 + (0.02 * abs(math.sin(tt * 14)) if laugh else 0))
        cl = (lerp(3.95, 3.5, ease(tt / 5)), AY + 0.06 * math.sin(tt * 0.5), 1.75)
        camtgt = (1.42, AY, 1.72); lens = lerp(24, 25, tt / 5)
        bob = None
    elif t < 25.0:  # S5 rooftop sunset
        tt = t - 20.0
        for C, xx in ((ME, -0.45), (FR, 0.45)):
            C["root"].location = (xx, RY + 4.75, -0.27); C["root"].rotation_euler = (0, 0, math.pi)
        tlk = ease((tt - 2.5) / 0.4)
        sw = 0.15 * math.sin(tt * 2.2)
        pose(ME, legs=((-1.5, 1.35 + sw), (-1.5, 1.35 - sw)), armL=(-0.3, -0.25, 0.56), armR=(0.3, -0.25, 0.56),
             poleL=(1, 0, -1), poleR=(1, 0, -1), head=(-0.08, 0, -0.45 * tlk), blink=blink_at(t, 3.4), smile=0.5)
        pose(FR, legs=((-1.5, 1.35 - sw), (-1.5, 1.35 + sw)), armL=(-0.48, 0.2, 0.55), armR=(0.48, 0.2, 0.55),
             poleL=(1, 0, -1), poleR=(1, 0, -1), head=(-0.12, 0, 0.5 * tlk), blink=blink_at(t, 3.0, 0.7),
             smile=1.0, talk=talk_at(tt, 2.8, 3.8))
        cl = (lerp(-1.5, -0.9, ease(tt / 5)), RY + lerp(0.9, 1.6, tt / 5), 1.45)
        camtgt = (0.0, RY + 4.9, 1.2); lens = 30
        bob = None
    elif t < 30.0:  # S6 last hug, rooftop night: your face over his shoulder
        tt = t - 25.0
        k = ease((tt - 0.2) / 1.2)
        rel = ease((tt - 4.3) / 0.6)
        gap = lerp(0.62, 0.23, k) + 0.2 * rel
        lat = 0.22
        ME["root"].location = (-gap, RY + lat, 0.0); ME["root"].rotation_euler = (0, 0, math.radians(90))
        FR["root"].location = (gap, RY - lat, 0.0); FR["root"].rotation_euler = (0, 0, math.radians(-90))
        a = ease((tt - 0.5) / 0.9) * (1 - rel)
        sway = 0.025 * math.sin(tt * 1.4) * a
        for C, s_, bl in ((ME, 1, 1.0 if 1.5 < tt < 4.3 else blink_at(t, 9)), (FR, -1, blink_at(t, 9, 0.5))):
            hugR = (-0.05, -0.68, 1.55); hugL = (-0.8, -0.62, 1.15)
            pose(C, armR=lerpv((0.46, 0.02, 0.8), hugR, a), armL=lerpv((-0.46, 0.02, 0.8), hugL, a),
                 poleR=(1, 0.2, -0.3), poleL=(1, 0.3, -0.8), head=(0.1 * a, 0.12 * a, 0.25 * a), blink=bl,
                 smile=0.25 if C is ME else 0.5, brows=(0.12, -0.12) if C is ME else (0, 0))
            C["root"].rotation_euler = (0, 0, C["root"].rotation_euler.z + sway * s_)
        cl = (lerp(3.1, 2.7, ease(tt / 5)), RY + 0.55, 1.95)
        camtgt = (-0.1, RY + 0.12, 1.82); lens = lerp(36, 42, ease(tt / 5))
        bob = None
    else:  # S7 POV: walking home, the shop window shows YOUR number
        tt = t - 30.0
        walk_end = 2.0
        if tt < walk_end:
            y = lerp(84.4, MY, ease(tt / walk_end) * 0.4 + 0.6 * tt / walk_end)
            rz = math.pi + 0.35 * ease((tt - 0.6) / 1.4)
            legs, sw, bob = gait(t, 1.3)
            ME["root"].location = (-5.2, y, 0.16)
            pose(ME, legs=legs, armL=(-0.46, -0.16 * math.sin(t * 8.2), 0.8), armR=(0.46, 0.16 * math.sin(t * 8.2), 0.8),
                 blink=blink_at(t))
            pitch = -0.08
        else:
            k = ease((tt - walk_end) / 0.65)
            shock = ease((tt - 2.95) / 0.35)
            rz = lerp(math.pi + 0.35, 1.5 * math.pi, k)
            ME["root"].location = (-5.2 + 0.12 * shock, MY, 0.16)
            pose(ME, brows=(-0.45 * shock, 0.45 * shock), blink=blink_at(t, 9, 0.7) * (1 - shock),
                 smile=lerp(0.2, -0.6, shock), talk=0.45 * shock,
                 armL=lerpv((-0.46, 0.02, 0.8), (-0.44, -0.12, 0.95), shock), armR=lerpv((0.46, 0.02, 0.8), (0.44, -0.12, 0.95), shock))
            bob = 0.0
            pitch = lerp(-0.08, -0.05, k)
        ME["root"].rotation_euler = (0, 0, rz)
        r = ME["root"].location
        fwd = Vector((math.sin(rz), -math.cos(rz), 0))  # local -y rotated
        fwd = Vector((-(-1) * math.sin(rz), (-1) * math.cos(rz), 0))
        eye = Vector((r.x, r.y, r.z + 2.0 + bob)) + fwd * 0.02
        cl = tuple(eye)
        camtgt = tuple(eye + fwd * 4.0 + Vector((0, 0, 4.0 * pitch)))
        lens = 26 if tt < walk_end else lerp(26, 30, ease((tt - 2.7) / 2.3))
        bob = None
    if bob is not None: ME["head"].location = (0, 0, 1.94 + bob)
    cam.location = cl; cam.rotation_euler = look(cl, camtgt)
    cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(camtgt) - Vector(cl)).length
    show(cupMe_objs, vis["cupme"]); show(cupBar_objs, vis["cupbar"])

def _h(scene, *a):
    apply_frame(scene.frame_current)
bpy.app.handlers.frame_change_pre.append(_h)
apply_frame(1)
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 3.5
sc.render.resolution_x = 540; sc.render.resolution_y = 960

if PROJ_MODE:
    from bpy_extras.object_utils import world_to_camera_view
    pj = os.path.join(HERE, "headproj.json")
    P = json.load(open(pj)) if os.path.exists(pj) else [None] * TOTAL
    lo, hi = (START, END) if END > 1 else (1, TOTAL)
    for f in range(lo, hi + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        row = {}
        for k, C in ALL.items():
            w = C["head"].matrix_world @ Vector((0, 0, 0.5))
            v = world_to_camera_view(sc, cam, w)
            row[k] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
        w = ME["head"].matrix_world @ Vector((0, 0, 0.5))
        wm = Vector((2 * MIRROR_X - w.x, w.y, w.z))
        v = world_to_camera_view(sc, cam, wm)
        row["mirror"] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
        P[f - 1] = row
    json.dump(P, open(pj, "w")); print("PROJ_DONE")
    raise SystemExit

sc.render.engine = 'CYCLES'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.use_persistent_data = True
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.render.image_settings.file_format = 'PNG'
os.makedirs(OUT, exist_ok=True)
if FRAMES:
    for fr in FRAMES:
        sc.frame_set(fr); sc.render.filepath = OUT + "/f_%04d.png" % fr
        bpy.ops.render.render(write_still=True)
else:
    sc.frame_start, sc.frame_end = START, END
    sc.render.filepath = OUT + "/f_"
    bpy.ops.render.render(animation=True)
