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
    bev = min(bev, globals().get('BEV_CAP', 1.0))
    return _link(_rbox_mesh(size, min(bev, 0.49 * mn), min(segs, 2)), loc, m, parent, rot)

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
