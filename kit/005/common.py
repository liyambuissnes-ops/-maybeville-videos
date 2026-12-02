import bpy, random, math, sys, bmesh
from mathutils import Vector, Quaternion, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FPS = 24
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


def prop_phone(parent):
    p = empty("phone", (0, 0, 0), parent, quat=True)
    a = box((0, 0, 0), (0.13, 0.03, 0.26), phone_body, p)
    b = box((0, -0.017, 0), (0.115, 0.005, 0.235), screen, p)
    return p, [a, b]

white = mat('white', '#f4f1ea', 0.7)
def prop_cup(parent):
    p = empty("cup", (0, 0, 0), parent, quat=True)
    c = cyl((0, 0, 0), 0.1, 0.26, mat("kraft", "#c98b4f", 0.7), p)
    l = cyl((0, 0, 0.145), 0.105, 0.04, white, p)
    s = cyl((0, 0, 0.0), 0.103, 0.09, mat("sleeve", "#5a3b2a", 0.8), p)
    return p, [c, l, s]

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
