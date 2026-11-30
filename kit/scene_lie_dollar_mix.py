import bpy, random, math, sys
from mathutils import Vector, Quaternion, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/home/claude/blend/v2t", "1,2", "0"]
OUT = argv[0]
FRAMES = [int(x) for x in argv[1].split(",")] if "," in argv[1] else None
START, END = int(argv[1].split(",")[0]), int(argv[2])
PROJ_MODE = "proj" in sys.argv

random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FPS = 24
TOTAL = 30 * FPS
sc.render.fps = FPS

MATS = {}
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def mat(name, hexcol, rough=0.85, emit=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexcol), 1)
    b.inputs["Roughness"].default_value = min(rough, 0.6)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 6.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 0.15
    mix.inputs[6].default_value = (*srgb(hexcol), 1)
    L.new(nz.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value = min(rough,0.6)-0.15; rr.inputs[4].default_value = min(rough,0.6)+0.1
    L.new(nz.outputs["Fac"], rr.inputs[0]); L.new(rr.outputs[0], b.inputs["Roughness"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.06; bp.inputs["Distance"].default_value = 0.02
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(hexcol), 1)
        b.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m

import bmesh
_MESH = {}
def _unit(kind, v=12):
    key = (kind, v)
    if key in _MESH: return _MESH[key]
    me = bpy.data.meshes.new(kind + str(v)); bm = bmesh.new()
    if kind == "cube": bmesh.ops.create_cube(bm, size=1.0)
    elif kind == "cyl": bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=1.0, radius2=1.0, depth=1.0)
    elif kind == "ico": bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bm.to_mesh(me); bm.free()
    me.materials.append(None)
    _MESH[key] = me
    return me

def _obj(kind, loc, scale, m, parent, rot, v=12):
    o = bpy.data.objects.new(kind, _unit(kind, v)); sc.collection.objects.link(o)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    o.location = loc; o.scale = scale; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def box(loc, size, m, parent=None, rot=(0, 0, 0)):
    return _obj("cube", loc, size, m, parent, rot)

def cyl(loc, r, d, m, parent=None, rot=(0, 0, 0), v=12):
    return _obj("cyl", loc, (r, r, d), m, parent, rot, v)

def ico(loc, r, m, sz=(1, 1, 1)):
    return _obj("ico", loc, (r * sz[0], r * sz[1], r * sz[2]), m, None, (0, 0, 0))

def empty(name, loc=(0, 0, 0), parent=None, quat=False):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e)
    e.location = loc
    if parent: e.parent = parent
    if quat: e.rotation_mode = 'QUATERNION'
    return e

FEATURES = [(-1, 20), (1, 34), (-1, 60)]
def near_feature(s, y, r=4.5):
    return any(fs == s and abs(fy - y) < r for fs, fy in FEATURES)

# ================= town =================
road = mat("road", "#3d3f45", 0.9); walk = mat("walk", "#c2bbae", 0.9)
curb = mat("curb", "#ddd7cb", 0.8); line = mat("line", "#f2f0e8", 0.6)
box((0, 30, -0.05), (7, 160, 0.1), road)
for s in (-1, 1):
    box((s * 5.25, 30, 0.08), (3.5, 160, 0.16), walk)
    box((s * 3.55, 30, 0.08), (0.12, 160, 0.17), curb)
    for y in range(-40, 110, 2):          # paving joints
        box((s * 5.25, y, 0.161), (3.4, 0.03, 0.005), mat("joint", "#a9a294"))
for y in range(-40, 110, 4):
    box((0, y, 0.005), (0.12, 1.8, 0.02), line)

facades = ["#f2c49b", "#f4dca0", "#bcd3e6", "#f0a99a", "#cfe2c4", "#f6ead6", "#e8b7c8", "#d9c6ec"]
shutters = ["#4f8fb3", "#5aa07a", "#c0504d", "#3e6e8e", "#7fb6a4"]
flowers = ["#e0475b", "#f29ac0", "#f6d04d", "#ffffff"]
win = mat("win", "#2a3442", 0.12); trim = mat("trim", "#f7f3ea", 0.7)
for s in (-1, 1):
    y = -30.0
    while y < 105:
        w = random.uniform(4.5, 7.0); h = random.choice([7.5, 9.5, 11.0, 12.5]); d = 6
        x = s * (7.0 + d / 2)
        fm = mat("f" + str(random.randrange(len(facades))), random.choice(facades))
        box((x, y + w / 2, h / 2), (d, w - 0.06, h), fm)
        box((x, y + w / 2, h + 0.15), (d + 0.2, w + 0.1, 0.3), trim)
        box((x - s * (d / 2 - 0.05), y + w / 2, 0.45), (0.1, w - 0.06, 0.9), mat("base", "#b9ab98"))
        fx = s * 7.0
        floors = int((h - 1) // 2.6); cols = max(2, int(w // 1.8))
        sm = mat("s" + str(random.randrange(len(shutters))), random.choice(shutters))
        for f in range(floors):
            z = 1.9 + f * 2.6
            for c in range(cols):
                wy = y + (c + 0.5) * (w / cols)
                if f == 0 and c == cols // 2:
                    box((fx - s * 0.03, wy, 1.15), (0.1, 1.1, 2.3), mat("door", "#6b4a35"))
                    box((fx - s * 0.05, wy, 2.4), (0.12, 1.3, 0.12), trim)
                    continue
                box((fx - s * 0.02, wy, z), (0.08, 0.75, 1.2), win)
                box((fx - s * 0.04, wy, z), (0.06, 0.05, 1.2), trim)          # mullion
                box((fx - s * 0.05, wy, z + 0.66), (0.1, 0.9, 0.08), trim)   # lintel
                box((fx - s * 0.06, wy - 0.55, z), (0.06, 0.3, 1.25), sm)
                box((fx - s * 0.06, wy + 0.55, z), (0.06, 0.3, 1.25), sm)
                box((fx - s * 0.1, wy, z - 0.68), (0.18, 0.95, 0.08), trim)
                if f >= 1 and random.random() < 0.35:                        # flower box
                    box((fx - s * 0.2, wy, z - 0.58), (0.2, 0.8, 0.14), mat("pot", "#8a5a3b"))
                    for k in range(4):
                        box((fx - s * 0.2, wy - 0.3 + k * 0.2, z - 0.46), (0.14, 0.14, 0.12),
                            mat("fl" + str(k % 4), random.choice(flowers), 0.8))
        y += w

trunk = mat("trunk", "#6e4b33"); leaf = mat("leaf", "#7fae4f", 0.9); leaf2 = mat("leaf2", "#6a9a42", 0.9)
lampm = mat("lamp", "#2f3640", 0.5); bulb = mat("bulb", "#fff1c9", 0.3, 1.5)
for s in (-1, 1):
    for y in range(-20, 100, 11):
        yy = y + (5 if s > 0 else 0)
        if not near_feature(s, yy):
            box((s * 4.3, yy, 1.3), (0.22, 0.22, 2.6), trunk)
            ico((s * 4.3, yy, 3.4), 1.35, leaf, (1, 1, 0.9))
            ico((s * 4.3 + 0.4, yy - 0.5, 4.2), 0.8, leaf2)
            box((s * 4.3, yy, 0.17), (1.0, 1.0, 0.03), mat("soil", "#5a4636"))
        if not near_feature(s, yy + 5.5):
            box((s * 4.0, yy + 5.5, 1.9), (0.1, 0.1, 3.8), lampm)
            box((s * 4.0, yy + 5.5, 3.9), (0.35, 0.35, 0.45), bulb)
            box((s * 4.0, yy + 5.5, 4.17), (0.45, 0.45, 0.08), lampm)

# parked cars
carcols = ["#d94c3d", "#3f78c4", "#f2c14e", "#5aa07a", "#f4f1ea", "#7a5ac4"]
tire = mat("tire", "#1a1a1a", 0.6); glass = mat("glass", "#2b3a4a", 0.1)
def car(x, y, col):
    cm = mat("car" + col, col, 0.35)
    box((x, y, 0.55), (1.7, 3.8, 0.55), cm)
    box((x, y - 0.2, 1.08), (1.5, 2.0, 0.5), glass)
    box((x, y - 0.2, 1.35), (1.52, 2.02, 0.06), cm)
    box((x, y + 1.92, 0.6), (1.2, 0.04, 0.12), mat("lightw", "#fff4d6", 0.3, 1.0))
    for dx in (-0.8, 0.8):
        for dy in (-1.2, 1.2):
            cyl((x + dx, y + dy, 0.33), 0.33, 0.25, tire, rot=(0, math.radians(90), 0))
for (cx, cy) in [(-2.7, 2), (2.7, 14), (-2.7, 31), (2.7, 44), (-2.7, 48), (2.7, 66), (-2.7, 75), (2.7, 82)]:
    car(cx, cy, random.choice(carcols))

# cafe
CY = 20
wood = mat("wood", "#8a5a3b", 0.7); red = mat("awning", "#c8453b", 0.8); white = mat("white", "#f4f1ea", 0.7)
box((-5.0, CY, 0.66), (0.7, 2.6, 1.0), wood)
box((-5.0, CY, 1.2), (0.85, 2.8, 0.08), white)
for i in range(6):
    box((-6.2, CY - 1.45 + i * 0.58 + 0.29, 3.0), (1.7, 0.58, 0.1), red if i % 2 == 0 else white, rot=(0, math.radians(-18), 0))
bpy.ops.object.text_add(location=(-6.93, CY, 3.75), rotation=(math.radians(90), 0, math.radians(90)))
tx = bpy.context.object; tx.data.body = "COFFEE"; tx.data.align_x = 'CENTER'; tx.data.extrude = 0.03; tx.data.size = 0.7
tx.data.materials.append(mat("signtxt", "#3b2a20", 0.5))
box((-6.98, CY, 3.98), (0.04, 3.2, 0.95), white)
box((-5.0, CY + 0.9, 1.4), (0.3, 0.4, 0.32), mat("machine", "#9aa3ab", 0.3))   # espresso machine
for k in range(3):
    cyl((-4.9, CY - 1.0 + k * 0.18, 1.32), 0.06, 0.16, white)                 # stacked cups
box((-6.2, CY - 2.2, 0.6), (0.5, 0.5, 0.9), mat("board", "#2c2c2c", 0.6))      # chalk board

# bench
BY = 60
box((-5.25, BY, 0.45), (0.6, 2.0, 0.1), wood)
box((-5.6, BY, 0.85), (0.08, 2.0, 0.55), wood)
for dy in (-0.85, 0.85):
    box((-5.25, BY + dy, 0.3), (0.5, 0.1, 0.3), lampm)

# ================= characters =================
skin = mat("skin", "#e7b48f", 0.7); black = mat("eye", "#111111", 0.4); mouthm = mat("mouth", "#7a3530", 0.6)
sclera = mat("sclera", "#ffffff", 0.3); hl = mat("hl", "#ffffff", 0.2, 2.0)
phone_body = mat("phone", "#16181c", 0.3); screen = mat("screen", "#cfe8ff", 0.2, 2.5)
shoe = mat("shoe", "#2a1f1a", 0.6); belt = mat("belt", "#4a3426", 0.6)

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

def make_char(name, shirt, pants, hair, tall_hair=False, apron=False, simple=False):
    C = {"name": name}
    root = empty(name); C["root"] = root
    sm, pm, hm = mat(name + "s", shirt), mat(name + "p", pants), mat(name + "h", hair)
    dark = mat(name + "c", shirt, 0.9)
    box((0, 0, 1.22), (0.62, 0.34, 0.66), sm, root)
    box((0, 0, 1.56), (0.36, 0.36, 0.05), mat("collar" + name, "#e9e4da" if not apron else "#2f5d50"), root)
    box((0, 0, 0.92), (0.64, 0.36, 0.07), belt, root)
    box((0, 0, 1.62), (0.2, 0.2, 0.1), skin, root)
    if apron: box((0, -0.18, 1.05), (0.5, 0.02, 0.6), mat("apron", "#2f5d50"), root)
    hp = empty(name + "head", (0, 0, 1.92), root); C["head"] = hp
    box((0, 0, 0), (0.5, 0.5, 0.5), skin, hp)
    if tall_hair:
        box((0, 0.02, 0.55), (0.46, 0.46, 0.75), hm, hp)
        box((0, 0.02, 0.27), (0.54, 0.54, 0.12), hm, hp)
    else:
        box((0, 0.03, 0.28), (0.54, 0.52, 0.14), hm, hp)
        box((0, -0.24, 0.2), (0.54, 0.08, 0.1), hm, hp)       # fringe
        box((-0.255, 0.05, 0.12), (0.06, 0.4, 0.2), hm, hp)    # sideburns
        box((0.255, 0.05, 0.12), (0.06, 0.4, 0.2), hm, hp)
        box((0, 0.255, 0.05), (0.52, 0.06, 0.36), hm, hp)       # back
    C["eyes"] = []
    for ex in (-0.11, 0.11):
        e = empty(name + "eye", (ex, -0.252, 0.04), hp); C["eyes"].append(e)
        box((0, 0, 0), (0.15, 0.02, 0.17), sclera, e)
        box((0.01, -0.01, -0.01), (0.08, 0.02, 0.1), black, e)
        box((0.03, -0.02, 0.02), (0.025, 0.01, 0.025), hl, e)
    C["browL"] = empty(name + "bl", (-0.11, -0.26, 0.17), hp); box((0, 0, 0), (0.13, 0.02, 0.035), black, C["browL"])
    C["browR"] = empty(name + "br", (0.11, -0.26, 0.17), hp); box((0, 0, 0), (0.13, 0.02, 0.035), black, C["browR"])
    C["mouth"] = empty(name + "m", (0, -0.258, -0.14), hp)
    C["mc"] = box((0, 0, 0), (0.1, 0.02, 0.035), mouthm, C["mouth"])
    C["mL"] = box((-0.065, 0, 0), (0.04, 0.02, 0.03), mouthm, C["mouth"])
    C["mR"] = box((0.065, 0, 0), (0.04, 0.02, 0.03), mouthm, C["mouth"])
    box((0, -0.26, -0.03), (0.06, 0.03, 0.06), mat("nose", "#d9a07c", 0.7), hp)
    # arms
    for side, sx in (("L", -0.42), ("R", 0.42)):
        sh = empty(name + "sh" + side, (sx, 0, 1.5), root, quat=True)
        box((0, 0, -0.17), (0.2, 0.24, 0.38), sm, sh)
        el = empty(name + "el" + side, (0, 0, -0.34), sh, quat=True)
        box((0, 0, -0.15), (0.18, 0.22, 0.32), sm, el)
        hd = empty(name + "hd" + side, (0, 0, -0.32), el, quat=True)
        box((0, 0, -0.07), (0.15, 0.17, 0.14), skin, hd)
        th = box((0, -0.06, -0.17), (0.05, 0.05, 0.09), skin, hd)
        C["sh" + side], C["el" + side], C["hd" + side], C["th" + side] = sh, el, hd, th
    # legs
    for side, sx in (("L", -0.16), ("R", 0.16)):
        hip = empty(name + "hip" + side, (sx, 0, 0.9), root, quat=True)
        box((0, 0, -0.22), (0.27, 0.32, 0.46), pm, hip)
        kn = empty(name + "kn" + side, (0, 0, -0.45), hip, quat=True)
        box((0, 0, -0.2), (0.25, 0.3, 0.42), pm, kn)
        box((0, -0.06, -0.41), (0.28, 0.42, 0.1), shoe, kn)
        C["hip" + side], C["kn" + side] = hip, kn
    return C

def qx(a): return Quaternion((1, 0, 0), a)

def pose(C, armL=None, armR=None, legs=None, head=(0, 0, 0), brows=(0, 0), blink=0.0, smile=0.0, talk=0.0, thumb=(False, False), poleL=(0.2, 0.6, -1), poleR=(0.2, 0.6, -1)):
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
    C["mL"].location = (-0.065, 0, 0.022 * smile); C["mR"].location = (0.065, 0, 0.022 * smile)
    C["mc"].scale = (0.1 + 0.03 * abs(smile), 0.02, 0.035 + 0.06 * talk)
    C["thL"].hide_render = not thumb[0]; C["thR"].hide_render = not thumb[1]
    return out

def key_char(C, f):
    C["root"].keyframe_insert("location", frame=f); C["root"].keyframe_insert("rotation_euler", frame=f)
    for k in ("shL", "elL", "hdL", "shR", "elR", "hdR", "hipL", "knL", "hipR", "knR"):
        C[k].keyframe_insert("rotation_quaternion", frame=f)
    C["head"].keyframe_insert("rotation_euler", frame=f); C["head"].keyframe_insert("location", frame=f)
    C["browL"].keyframe_insert("rotation_euler", frame=f); C["browR"].keyframe_insert("rotation_euler", frame=f)
    for e in C["eyes"]: e.keyframe_insert("scale", frame=f)
    C["mL"].keyframe_insert("location", frame=f); C["mR"].keyframe_insert("location", frame=f)
    C["mc"].keyframe_insert("scale", frame=f)
    C["thL"].keyframe_insert("hide_render", frame=f); C["thR"].keyframe_insert("hide_render", frame=f)

def gait(t, speed=1.7):
    ph = t * 2 * math.pi * speed
    s = math.sin(ph)
    legs = ((-0.45 * s, 0.7 * max(0, math.sin(ph + 1.2))), (0.45 * s, 0.7 * max(0, math.sin(ph + 1.2 + math.pi))))
    swing = 0.18 * s
    return legs, swing, abs(math.cos(ph)) * 0.03

ME = make_char("me", "#3f7fc4", "#2d3550", "#3b2618")
BAR = make_char("bar", "#f4f1ea", "#2a2a2a", "#1b1b1b", apron=True)
FR = make_char("fr", "#e0a23c", "#4a5a3a", "#d94fb0", tall_hair=True)
PEDS = [make_char("pa", "#c0504d", "#2d3550", "#6b4a2b"), make_char("pb", "#5aa07a", "#3a3a3a", "#222222"),
        make_char("pc", "#8d6cc4", "#2a2f3a", "#c9a36b")]

def prop_phone(parent):
    p = empty("phone", (0, 0, 0), parent, quat=True)
    a = box((0, 0, 0), (0.13, 0.03, 0.26), phone_body, p)
    b = box((0, -0.017, 0), (0.115, 0.005, 0.235), screen, p)
    return p, [a, b]

def prop_cup(parent):
    p = empty("cup", (0, 0, 0), parent, quat=True)
    c = cyl((0, 0, 0), 0.1, 0.26, mat("kraft", "#c98b4f", 0.7), p)
    l = cyl((0, 0, 0.145), 0.105, 0.04, white, p)
    s = cyl((0, 0, 0.0), 0.103, 0.09, mat("sleeve", "#5a3b2a", 0.8), p)
    return p, [c, l, s]

phoneR, phoneR_objs = prop_phone(ME["hdR"])
cupMe, cupMe_objs = prop_cup(ME["hdR"])
cupBar, cupBar_objs = prop_cup(BAR["hdR"])
phone_light = bpy.data.lights.new("plight", 'POINT'); phone_light.energy = 0; phone_light.color = (0.75, 0.85, 1.0)
phone_light.shadow_soft_size = 0.05
pl = bpy.data.objects.new("plight", phone_light); sc.collection.objects.link(pl); pl.parent = phoneR; pl.location = (0, -0.15, 0)

def attach(prop, qw, offset_root, rot_root):
    """place prop (child of hand) so that in character space it sits at hand+offset with orientation rot_root"""
    inv = qw.inverted()
    prop.location = inv @ (Vector(offset_root)) + Vector((0, 0, -0.07))
    prop.rotation_quaternion = inv @ rot_root

def show(objs, vis, f):
    for o in objs:
        o.hide_render = not vis

def look(cam, tgt): return (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler()
def lerp(a, b, k): return a + (b - a) * max(0, min(1, k))
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def lerpv(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def blink_at(t, period=3.1, off=0.0):
    p = (t + off) % period
    return 1.0 if p < 0.09 else 0.0
def talk_at(t, a, b):
    return (0.5 + 0.5 * math.sin(t * 22)) if a <= t <= b else 0.0

bpy.ops.object.light_add(type='SUN'); sunobj = bpy.context.object; sun = sunobj.data; sun.angle = math.radians(1.0)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam

UPRIGHT = Quaternion()
SCREEN_TO_FACE = Quaternion((0, 0, 1), math.pi) @ qx(math.radians(-55))
PHONE_EAR_ROT = Quaternion((0, 0, 1), math.radians(35))

def apply_frame(f):
    t = (f - 1) / FPS
    night = t >= 19.0
    if night:
        sunobj.rotation_euler = (math.radians(80), 0, math.radians(70)); sun.energy = 4.0; sun.color = (1.0, 0.55, 0.3)
        bg.inputs[0].default_value = (0.45, 0.35, 0.55, 1); bg.inputs[1].default_value = 0.95
    else:
        sunobj.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35)); sun.energy = 5.6; sun.color = (1.0, 0.88, 0.72)
        bg.inputs[0].default_value = (0.22, 0.48, 1.0, 1); bg.inputs[1].default_value = 1.0

    # side characters default
    BAR["root"].location = (-5.75, CY, 0.16); BAR["root"].rotation_euler = (0, 0, math.radians(90))
    pose(BAR, blink=blink_at(t, 2.7, 0.8), smile=0.6)
    FR["root"].location = (4.6, 34.8, 0.16); FR["root"].rotation_euler = (0, 0, math.radians(-30))
    pose(FR, blink=blink_at(t, 3.3, 1.4), smile=0.8)
    # background pedestrians
    for i, P in enumerate(PEDS):
        sp = 1.1
        if i == 0: x, y0, dirn = 5.9, 48.0, -1
        elif i == 1: x, y0, dirn = -6.1, 40.0, 1
        else: x, y0, dirn = 6.0, 62.0, 1
        P["root"].location = (x, y0 + dirn * sp * t, 0.16); P["root"].rotation_euler = (0, 0, 0 if dirn < 0 else math.pi)
        legs, sw, bob = gait(t + i * 0.37, 1.5)
        pose(P, legs=legs, armL=(-0.45, -0.18 * math.sin(t * 9.4 + i), 0.8), armR=(0.45, 0.18 * math.sin(t * 9.4 + i), 0.8),
             blink=blink_at(t, 3.0, i))
        P["head"].location = (0, 0, 1.92 + bob)

    vis = dict(phone=False, cupme=False, cupbar=False)
    lens, bob, light_e = 28, 0.0, 0.0
    camtgt = None

    if t < 5.0:  # S1 street, mom calls
        walk_end = 2.2
        y = lerp(8.0, 4.4, min(t, walk_end) / walk_end)
        ME["root"].location = (0.9, y, 0.0); ME["root"].rotation_euler = (0, 0, 0)
        if t < walk_end:
            legs, sw, bob = gait(t)
            qw = pose(ME, legs=legs, armL=(-0.46, -0.2 * math.sin(t * 10.7), 0.8), armR=(0.46, 0.2 * math.sin(t * 10.7), 0.8),
                      blink=blink_at(t))
        else:
            k = ease((t - walk_end) / 0.55)
            tgt = lerpv((0.46, 0.0, 0.8), (0.38, -0.08, 1.84), k)
            sm = 0.9 if t > 3.0 else 0.0
            qw = pose(ME, armR=tgt, poleR=(1, 0.3, -0.6), head=(0, -0.08 * k, 0.1 * k), blink=blink_at(t, 2.9, 0.4),
                      smile=sm, talk=talk_at(t, 2.9, 3.7), brows=(0.1, -0.1))
            vis["phone"] = t > walk_end + 0.15
            attach(phoneR, qw["R"], (-0.07, -0.13, 0.03), PHONE_EAR_ROT)
        cl = (1.45 + 0.03 * math.sin(t * 1.3), lerp(1.0, 0.3, t / 5.0), 1.9 + 0.02 * math.sin(t * 1.7))
        camtgt = (0.9, y + 0.2, 1.55)
    elif t < 9.5:  # S2 cafe
        ME["root"].location = (-4.15, CY + 0.1, 0.16); ME["root"].rotation_euler = (0, 0, math.radians(-90))
        # barista hands cup over counter (5.0-6.2), me takes it (6.0)
        kb = ease((t - 5.0) / 0.7) - ease((t - 6.4) / 0.6)
        qb = pose(BAR, armR=lerpv((0.45, 0.0, 0.8), (0.25, -0.75, 1.25), kb), blink=blink_at(t, 2.7, 0.8), smile=0.6,
                  talk=talk_at(t, 5.2, 5.9))
        vis["cupbar"] = t < 6.1
        attach(cupBar, qb["R"], (-0.12, -0.05, 0.1), UPRIGHT)
        if t < 6.1:
            k = ease((t - 5.5) / 0.6)
            qw = pose(ME, armR=lerpv((0.46, 0.0, 0.8), (0.25, -0.62, 1.25), k), blink=blink_at(t))
        elif t < 7.2:
            k = ease((t - 6.2) / 0.5)
            tgt = lerpv((0.25, -0.62, 1.25), (0.16, -0.36, 1.66), k)
            sip = ease((t - 6.6) / 0.25)
            qw = pose(ME, armR=tgt, poleR=(1, 0.2, -0.8), head=(-0.12 * sip, 0, 0), blink=blink_at(t),
                      smile=-0.9 if t > 6.85 else 0, brows=(-0.3 if t > 6.85 else 0, 0.3 if t > 6.85 else 0))
            vis["cupme"] = True
            attach(cupMe, qw["R"], (0.1, -0.06, 0.04), qx(math.radians(-35) * sip))
        else:
            k = ease((t - 7.2) / 0.4)
            tgt = lerpv((0.16, -0.36, 1.66), (0.42, -0.42, 1.55), k)
            qw = pose(ME, armR=tgt, poleR=(1, 0.2, -1), blink=blink_at(t, 2.6, 0.2), smile=1.0, talk=talk_at(t, 7.25, 8.0),
                      brows=(0.15, -0.15))
            vis["cupme"] = True
            attach(cupMe, qw["R"], (0.1, -0.06, 0.06), UPRIGHT)
        cl = (lerp(-1.3, -1.6, (t - 5) / 4.5) + 0.02 * math.sin(t * 1.4), CY - 3.4, 1.75 + 0.02 * math.sin(t * 1.9))
        camtgt = (-4.8, CY + 0.2, 1.45)
    elif t < 14.0:  # S3 haircut
        ME["root"].location = (4.6, 33.1, 0.16); ME["root"].rotation_euler = (0, 0, math.radians(-150))
        FR["root"].rotation_euler = (0, 0, math.radians(lerp(-30, -10, ease((t - 9.6) / 0.6)) + 8 * math.sin(t * 2.5)))
        pose(FR, blink=blink_at(t, 3.3, 1.4), smile=1.0, talk=talk_at(t, 9.8, 10.6),
             armR=(0.35, -0.15, 2.25), poleR=(1, 0.3, 0))   # proudly touching hair
        if t < 11.2:  # stunned
            qw = pose(ME, brows=(-0.45, 0.45), blink=blink_at(t, 9, 0.5), smile=-0.3, head=(0.0, 0, 0))
        else:
            k = ease((t - 11.2) / 0.35)
            qw = pose(ME, armR=lerpv((0.46, 0.02, 0.8), (0.42, -0.42, 1.55), k), poleR=(1, 0.2, -1), smile=1.0,
                      talk=talk_at(t, 11.3, 12.4), brows=(0.1, -0.1), blink=blink_at(t), thumb=(False, k > 0.6))
        cl = (lerp(0.2, 0.6, (t - 9.5) / 4.5) + 0.02 * math.sin(t * 1.2), 34.0, 1.9 + 0.02 * math.sin(t * 1.6))
        camtgt = (4.6, 34.0, 1.75); lens = 30
    elif t < 19.0:  # S4 montage
        ME["root"].location = (0, 50, 0.0); ME["root"].rotation_euler = (0, 0, 0)
        if t < 16.5:  # texting lies, fake smile
            tap = 0.02 * math.sin(t * 30)
            qw = pose(ME, armR=(0.12, -0.42, 1.25 + tap), armL=(-0.12, -0.42, 1.22 - tap), poleR=(1, 0.3, -1), poleL=(1, 0.3, -1),
                      head=(0.35, 0, 0), smile=0.8, blink=blink_at(t))
            vis["phone"] = True
            attach(phoneR, qw["R"], (-0.1, -0.1, 0.12), SCREEN_TO_FACE)
        else:  # realises
            k = ease((t - 16.5) / 0.4)
            qw = pose(ME, armR=lerpv((0.12, -0.42, 1.25), (0.55, -0.2, 2.3), k), armL=lerpv((-0.12, -0.42, 1.22), (-0.55, -0.2, 2.3), k),
                      poleR=(1, 0.3, -0.3), poleL=(1, 0.3, -0.3), head=(lerp(0.35, -0.05, k), 0, 0), brows=(-0.45 * k, 0.45 * k),
                      smile=-0.8 * k, talk=0.6 * k, blink=blink_at(t, 9))
        cl = (0.5 + 0.03 * math.sin(t * 2.1), lerp(45.4, 47.0, (t - 14) / 5), lerp(1.7, 1.9, (t - 14) / 5))
        camtgt = (0, 50, 1.5); lens = 30
    elif t < 24.5:  # S5 bench
        ME["root"].location = (-4.95, BY, -0.27); ME["root"].rotation_euler = (0, 0, math.radians(90))
        sit = ((-math.pi / 2, math.pi / 2), (-math.pi / 2, math.pi / 2))
        qw = pose(ME, legs=sit, armR=(0.1, -0.45, 1.2), armL=(-0.1, -0.45, 1.18), poleR=(1, 0.3, -1), poleL=(1, 0.3, -1),
                  head=(0.35, 0, 0), brows=(-0.2, 0.2), blink=blink_at(t, 3.5))
        vis["phone"] = True; light_e = 6.0
        attach(phoneR, qw["R"], (-0.08, -0.1, 0.12), SCREEN_TO_FACE)
        cl = (lerp(-1.6, -2.1, (t - 19) / 5.5) + 0.02 * math.sin(t * 1.3), BY - 2.6, 1.3)
        camtgt = (-4.9, BY, 1.0); lens = 32
    else:  # S6 close-up
        ME["root"].location = (-4.95, BY, -0.27); ME["root"].rotation_euler = (0, 0, math.radians(90))
        sit = ((-math.pi / 2, math.pi / 2), (-math.pi / 2, math.pi / 2))
        k = ease((t - 25.5) / 0.8)
        qw = pose(ME, legs=sit, armR=(0.1, -0.45, 1.2), armL=(-0.1, -0.45, 1.18), poleR=(1, 0.3, -1), poleL=(1, 0.3, -1),
                  head=(lerp(0.35, 0.0, k), 0, 0), brows=(-0.5, 0.5), blink=blink_at(t, 2.2, 0.3), smile=-0.7,
                  talk=talk_at(t, 26.9, 28.3))
        vis["phone"] = True; light_e = 6.0
        attach(phoneR, qw["R"], (-0.08, -0.1, 0.12), SCREEN_TO_FACE)
        cl = (lerp(-2.45, -2.75, (t - 24.5) / 5.5), BY - 0.35 + 0.01 * math.sin(t * 1.1), 1.55 + 0.01 * math.sin(t * 1.5))
        camtgt = (-4.95, BY, 1.46); lens = 38

    ME["head"].location = (0, 0, 1.92 + bob)
    cam.location = cl; cam.rotation_euler = look(cl, camtgt)
    cam.data.lens = lens
    phone_light.energy = light_e
    show(phoneR_objs, vis["phone"], f); show(cupMe_objs, vis["cupme"], f); show(cupBar_objs, vis["cupbar"], f)

def _h(scene, *a):
    apply_frame(scene.frame_current)
bpy.app.handlers.frame_change_pre.append(_h)
apply_frame(1)
cam.data.dof.use_dof = True
cam.data.dof.focus_object = ME["head"]
cam.data.dof.aperture_fstop = 3.2

if PROJ_MODE:
    import json
    from bpy_extras.object_utils import world_to_camera_view
    sc.render.resolution_x = 450; sc.render.resolution_y = 800
    P = []
    for f in range(1, TOTAL + 1):
        sc.frame_set(f)
        v = world_to_camera_view(sc, cam, ME["head"].matrix_world.translation + Vector((0, 0, 0.5)))
        P.append([round(v.x, 4), round(1 - v.y, 4)])
    json.dump(P, open("/home/claude/blend/headproj_v2.json", "w")); print("PROJ_DONE"); raise SystemExit

sc.render.engine = 'CYCLES'
sc.cycles.samples = 16
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.render.use_persistent_data = True
sc.render.resolution_x = 720; sc.render.resolution_y = 1280
sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
sc.cycles.max_bounces = 6
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.render.image_settings.file_format = 'PNG'
if FRAMES:
    for fr in FRAMES:
        sc.frame_set(fr); sc.render.filepath = OUT + "/f_%04d.png" % fr
        bpy.ops.render.render(write_still=True)
else:
    sc.frame_start, sc.frame_end = START, END
    sc.render.filepath = OUT + "/f_"
    bpy.ops.render.render(animation=True)
