# Video 008: "What if you saw why your dad took the LONG way home?"
# One set: inside the family car at night, locked dashboard camera looking back.
# Sections (24 fps, 120 frames each, global frames (N-1)*120+1 .. N*120):
#   s1 June 3 falls asleep, home slides past     s2 June 7 after the beach, coast road + exit sign
#   s3 June 10 vs window, fireworks, Mom's arm   s4 June 13 fake-sleeps, peeks, Dad's eyes smile
#   s5 parked, Dad lifts June 13 out             s6 June ~35 drives, her son asleep, home slides past
#   s7 hold on the son, push-in to the mirror (loops to frame 1)
# Usage:
#   python3 scene_car.py -- eyes START END     # pass 1: mirror-camera frames -> eyes/e_####.png
#   python3 scene_car.py -- main START END     # pass 2: main frames -> frames/f_####.png (global numbering)
#   python3 scene_car.py -- debug FRAME        # one internal framing frame -> out/debug_####.png
#   python3 scene_car.py -- dry START END      # no render: print hand-contact gaps for the carry shot
import bpy, random, math, sys, os, time
import bmesh
from mathutils import Vector, Quaternion, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["debug", "72"]
MODE = argv[0]
START = int(argv[1]); END = int(argv[2]) if len(argv) > 2 else START
SAMPLES = int(os.environ.get("SAMPLES","9"))
random.seed(8)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FPS = 24
sc.render.fps = FPS

# ---------------- materials (noise in colour 0.15, bump 0.06) ----------------
MATS = {}; MCOL = {}; MEMIT = {}
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def mat(name, hexcol=None, rough=0.6, emit=0.0, metal=0.0, noise=0.15, bump=0.06, nscale=30.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    col = (*srgb(hexcol), 1)
    if noise > 0 and emit == 0:
        tc = N.new("ShaderNodeTexCoord")
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = nscale; nz.inputs["Detail"].default_value = 6
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7
        mr.inputs["To Min"].default_value = 1 - noise; mr.inputs["To Max"].default_value = 1 + noise
        L.new(nz.outputs["Fac"], mr.inputs["Value"])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 1.0
        mx.inputs[6].default_value = col
        L.new(mr.outputs["Result"], mx.inputs[7])
        L.new(mx.outputs[2], b.inputs["Base Color"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = nscale * 3; nz2.inputs["Detail"].default_value = 4
        L.new(tc.outputs["Object"], nz2.inputs["Vector"])
        L.new(nz2.outputs["Fac"], bp.inputs["Height"])
        L.new(bp.outputs["Normal"], b.inputs["Normal"])
        MCOL[name] = mx.inputs[6]
    else:
        b.inputs["Base Color"].default_value = col
        MCOL[name] = b.inputs["Base Color"]
    if emit:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    MEMIT[name] = b.inputs["Emission Strength"]
    MATS[name] = m
    return m

def set_col(name, hexcol): MCOL[name].default_value = (*srgb(hexcol), 1)
def hexlerp(a, b, k):
    a = a.lstrip("#"); b = b.lstrip("#")
    return "#" + "".join("%02x" % round(int(a[i:i+2], 16) + (int(b[i:i+2], 16) - int(a[i:i+2], 16)) * k) for i in (0, 2, 4))

# ---------------- geometry helpers (from kit/002/scene_days.py) ----------------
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

def _cone_mesh():
    if "cone" in _MESH: return _MESH["cone"]
    me = bpy.data.meshes.new("cone"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.0, radius2=0.0, depth=1.0)
    bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH["cone"] = me
    return me

def cone(loc, r, d, m, parent=None, rot=(0, 0, 0)):
    return _link(_cone_mesh(), loc, m, parent, rot, (r, r, d))

def _sph_mesh():
    if "sph" in _MESH: return _MESH["sph"]
    me = bpy.data.meshes.new("sph"); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH["sph"] = me
    return me

def sph(loc, r, m, parent=None, sz=(1, 1, 1)):
    return _link(_sph_mesh(), loc, m, parent, (0, 0, 0), (r * sz[0], r * sz[1], r * sz[2]))

def empty(name, loc=(0, 0, 0), parent=None, quat=False):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e)
    e.location = loc
    if parent: e.parent = parent
    if quat: e.rotation_mode = 'QUATERNION'
    return e

def strap(a, b, w, t, m, parent):
    """thin box from point a to point b (parent-local)"""
    a, b = Vector(a), Vector(b); d = b - a
    o = box(((a + b) / 2), (w, t, d.length), m, parent, bev=0.0)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o

def look(cam, tgt): return (Vector(tgt) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler()
def lerp(a, b, k): return a + (b - a) * max(0, min(1, k))
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def lerpv(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def win(t, a, b, fade):
    """0..1 window with eased edges"""
    return ease((t - a) / fade) * (1 - ease((t - b) / fade))

def tree_of(o): return [o] + list(o.children_recursive)

# ======================= characters: 002 make_char on a slimmer body =======================
skin = mat("skin", "#e7b48f", 0.6, noise=0.06); black = mat("eye", "#111111", 0.45, noise=0); mouthm = mat("mouth", "#7a3530", 0.6)
sclera = mat("sclera", "#ffffff", 0.45, noise=0); hl = mat("hl", "#ffffff", 0.45, 2.0)
shoe = mat("shoe", "#2a1f1a", 0.6); sole = mat("sole", "#d9d2c4", 0.65); belt = mat("belt", "#4a3426", 0.6)
cheek = mat("cheek", "#f08f86", 0.7, noise=0.05)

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

UZ = 0.95          # hip pivot height of the upper body (root-local)
HS_ADULT = 0.42    # head cube size (002 was 0.52 on a 0.62-wide torso)
def make_char(name, shirt, pants, hair, style="short", HS=HS_ADULT, stubble=False, lids=False, shirt_rough=0.7):
    """002 face/head (rounded-square head, neck, big square eyes + highlights, pink cheeks, hair swoop)
    on a slimmer body: torso 0.46 wide, shoulders at +-0.3, thin limbs, shoes with soles.
    The upper body hangs off an 'upper' pivot at the hips so it can lean."""
    C = {"name": name}
    root = empty(name); C["root"] = root
    up = empty(name + "upper", (0, 0, UZ), root); up.rotation_mode = 'XYZ'; C["upper"] = up
    sm, pm, hm = mat(name + "s", shirt, shirt_rough), mat(name + "p", pants, 0.65), mat(name + "h", hair, 0.6)
    ch = empty(name + "chest", (0, 0, 1.25 - UZ), up); C["chest"] = ch
    box((0, 0, 0), (0.46, 0.28, 0.62), sm, ch, bev=0.1, segs=3)
    box((0, 0, 0.94), (0.47, 0.29, 0.06), belt, root, bev=0.02)
    box((0, 0, 0.98), (0.44, 0.27, 0.12), pm, root, bev=0.04)
    cyl((0, 0, 1.6 - UZ), 0.075, 0.14, skin, up)
    k = HS / 0.52
    hp = empty(name + "head", (0, 0, 1.62 - UZ), up); C["head"] = hp          # pivot at the neck
    hg = empty(name + "hg", (0, 0, HS / 2 + 0.02), hp); hg.scale = (k, k, k)  # 002 head in 002 units
    C["hg"] = hg
    box((0, 0, 0), (0.52, 0.5, 0.52), skin, hg, bev=0.15, segs=4)
    for ex in (-0.265, 0.265): sph((ex, 0.02, -0.0), 0.05, skin, hg, (0.6, 1, 1.2))
    box((0, 0.03, 0.27), (0.56, 0.54, 0.16), hm, hg, bev=0.07, segs=3)
    box((0, -0.245, 0.2), (0.5, 0.07, 0.1), hm, hg, bev=0.03)          # swoop / fringe
    box((-0.27, 0.06, 0.12), (0.05, 0.36, 0.2), hm, hg, bev=0.02)
    box((0.27, 0.06, 0.12), (0.05, 0.36, 0.2), hm, hg, bev=0.02)
    box((0, 0.26, 0.05), (0.54, 0.06, 0.38), hm, hg, bev=0.03)
    if style == "pigtails":      # two high bunches with pink ties, clear of the car-seat wings
        tie = mat("tie", "#e2557a", 0.55)
        for sx in (-1, 1):
            cyl((sx * 0.25, 0.05, 0.33), 0.05, 0.05, tie, hg, rot=(0, sx * 0.7, 0))
            sph((sx * 0.33, 0.05, 0.4), 0.1, hm, hg, (1, 0.9, 1.15))
            sph((sx * 0.4, 0.06, 0.5), 0.075, hm, hg, (1, 0.9, 1.2))
    elif style == "long":        # hair down to the shoulders
        box((-0.28, 0.08, -0.12), (0.06, 0.38, 0.5), hm, hg, bev=0.025)
        box((0.28, 0.08, -0.12), (0.06, 0.38, 0.5), hm, hg, bev=0.025)
        box((0, 0.27, -0.12), (0.56, 0.07, 0.56), hm, hg, bev=0.03)
    elif style == "curly":       # dark curls on top
        for (cx, cy, cz) in ((-0.18, -0.12, 0.36), (0, -0.16, 0.38), (0.18, -0.12, 0.36), (-0.22, 0.08, 0.36),
                             (0.0, 0.05, 0.42), (0.22, 0.08, 0.36), (-0.1, 0.22, 0.34), (0.12, 0.22, 0.34),
                             (-0.28, -0.05, 0.22), (0.28, -0.05, 0.22), (-0.27, 0.18, 0.2), (0.27, 0.18, 0.2)):
            sph((cx, cy, cz), 0.1, hm, hg)
    C["eyes"] = []; C["pupils"] = []
    for ex in (-0.1, 0.1):
        e = empty(name + "eye", (ex, -0.252, 0.04), hg); C["eyes"].append(e)
        box((0, 0, 0), (0.13, 0.02, 0.15), sclera, e, bev=0.008)
        pu = empty(name + "pu", (0, 0, 0), e)
        box((0.008, -0.011, -0.01), (0.075, 0.02, 0.095), black, pu, bev=0.008)
        box((0.026, -0.022, 0.022), (0.024, 0.01, 0.024), hl, pu, bev=0.0)
        C["pupils"].append(pu)
    for ex in (-0.17, 0.17): sph((ex, -0.245, -0.08), 0.04, cheek, hg, (1, 0.2, 0.6))
    C["browL"] = empty(name + "bl", (-0.1, -0.262, 0.165), hg); box((0, 0, 0), (0.12, 0.02, 0.035), mat(name + "brow", hair, 0.6), C["browL"], bev=0.008)
    C["browR"] = empty(name + "br", (0.1, -0.262, 0.165), hg); box((0, 0, 0), (0.12, 0.02, 0.035), mat(name + "brow", hair, 0.6), C["browR"], bev=0.008)
    C["mouth"] = empty(name + "m", (0, -0.258, -0.14), hg)
    C["mc"] = box((0, 0, 0), (1, 1, 1), mouthm, C["mouth"], bev=0.3, segs=3)
    C["mL"] = box((-0.06, 0, 0), (0.04, 0.02, 0.028), mouthm, C["mouth"], bev=0.009)
    C["mR"] = box((0.06, 0, 0), (0.04, 0.02, 0.028), mouthm, C["mouth"], bev=0.009)
    sph((0, -0.262, -0.03), 0.04, mat("nose", "#d9a07c", 0.6), hg, (1, 0.8, 1))
    if stubble:
        box((0, -0.252, -0.2), (0.2, 0.012, 0.07), mat("stubble", "#a98468", 0.7), hg, bev=0.0)
        for sx in (-1, 1): box((sx * 0.17, -0.236, -0.17), (0.08, 0.012, 0.1), mat("stubble"), hg, bev=0.0)
    C["lids"] = []
    if lids:   # lower lids that lift when the eyes soften / smile
        for ex in (-0.1, 0.1):
            C["lids"].append(box((ex, -0.276, -0.075), (0.15, 0.02, 0.06), skin, hg, bev=0.008))
    for side, sx in (("L", -0.3), ("R", 0.3)):
        sh = empty(name + "sh" + side, (sx, 0, 1.47 - UZ), up, quat=True)
        sph((0, 0, -0.02), 0.08, sm, sh)
        box((0, 0, -0.17), (0.13, 0.15, 0.36), sm, sh, bev=0.05, segs=3)
        el = empty(name + "el" + side, (0, 0, -0.34), sh, quat=True)
        box((0, 0, -0.15), (0.115, 0.135, 0.32), sm, el, bev=0.045, segs=3)
        box((0, 0, -0.3), (0.125, 0.145, 0.05), mat(name + "cuff", shirt, 0.7), el, bev=0.015)
        hd = empty(name + "hd" + side, (0, 0, -0.32), el, quat=True)
        sph((0, 0, -0.06), 0.065, skin, hd, (0.95, 1.05, 1.0))
        th = sph((0, -0.055, -0.1), 0.028, skin, hd, (1, 1, 1.5))
        C["sh" + side], C["el" + side], C["hd" + side], C["th" + side] = sh, el, hd, th
    for side, sx in (("L", -0.12), ("R", 0.12)):
        hip = empty(name + "hip" + side, (sx, 0, 0.9), root, quat=True)
        box((0, 0, -0.22), (0.19, 0.22, 0.46), pm, hip, bev=0.07, segs=3)
        kn = empty(name + "kn" + side, (0, 0, -0.45), hip, quat=True)
        box((0, 0, -0.2), (0.17, 0.2, 0.42), pm, kn, bev=0.065, segs=3)
        box((0, -0.05, -0.405), (0.19, 0.32, 0.09), shoe, kn, bev=0.04, segs=3)
        box((0, -0.05, -0.465), (0.2, 0.33, 0.035), sole, kn, bev=0.012)
        C["hip" + side], C["kn" + side] = hip, kn
    C["objs"] = tree_of(root)
    return C

def qx(a): return Quaternion((1, 0, 0), a)

def pose(C, armL=None, armR=None, legs=None, head=(0, 0, 0), brows=(0, 0), blink=0.0, smile=0.0, talk=0.0,
         poleL=(0.2, 0.6, -1), poleR=(0.2, 0.6, -1), gaze=(0, 0), lid=0.0, breath=0.0, space="root", lean=0.0):
    """arm targets are in root space (default) or upper space; blink may be a (left, right) pair"""
    C["upper"].rotation_euler = (lean, 0, 0)
    out = {}
    for side, tgt, pole in (("L", armL, poleL), ("R", armR, poleR)):
        S = C["sh" + side].location
        if tgt is None: tgt = (S.x * 1.08, 0.02, S.z - 0.72)
        elif space == "root": tgt = (tgt[0], tgt[1], tgt[2] - UZ)
        p = Vector(pole); p.x = abs(p.x) * (1 if side == "R" else -1)
        q1, q2, qw = two_bone(S, tgt, 0.34, 0.33, p)
        C["sh" + side].rotation_quaternion = q1; C["el" + side].rotation_quaternion = q2
        C["hd" + side].rotation_quaternion = Quaternion()
        out[side] = qw
    if legs is None: legs = ((0, 0), (0, 0))
    for side, (a, b) in zip(("L", "R"), legs):
        C["hip" + side].rotation_quaternion = qx(a); C["kn" + side].rotation_quaternion = qx(b)
    C["head"].rotation_euler = head
    C["browL"].rotation_euler = (0, brows[0], 0); C["browR"].rotation_euler = (0, brows[1], 0)
    bl = blink if isinstance(blink, (tuple, list)) else (blink, blink)
    for e, b in zip(C["eyes"], bl): e.scale = (1, 1, max(0.08, 1 - b))
    for pu in C["pupils"]: pu.location = (gaze[0], 0, gaze[1])
    for i, ld in enumerate(C["lids"]): ld.location.z = -0.075 + 0.03 * lid
    C["mL"].location = (-0.06, 0, 0.02 * smile); C["mR"].location = (0.06, 0, 0.02 * smile)
    C["mc"].scale = (0.1 + 0.03 * abs(smile), 0.02, 0.03 + 0.06 * talk)
    C["chest"].scale = (1 + 0.012 * breath, 1 + 0.05 * breath, 1 + 0.015 * breath)
    for s in ("L", "R"): C["sh" + s].location.z = 1.47 - UZ + 0.012 * breath
    C["thL"].hide_render = True; C["thR"].hide_render = True
    return out

SIT = ((-math.pi / 2, math.pi / 2), (-math.pi / 2, math.pi / 2))

# ============================ the car (all parented to CAR) ============================
CAR = empty("CAR")
CAR.rotation_mode = 'XYZ'
fabric = mat("fabric", "#4a4f5a", 0.66, nscale=60)
fabric2 = mat("fabric2", "#3a3e47", 0.68, nscale=60)
stitch = mat("stitch", "#8a8f99", 0.6, noise=0.05)
plastic = mat("plastic", "#30343b", 0.55)
liner = mat("liner", "#6d6a66", 0.7, noise=0.08, nscale=40)
trim = mat("trim", "#1b1d22", 0.5)
chrome = mat("chrome", "#c8ccd2", 0.3, metal=1.0, noise=0.03)
beltm = mat("seatbelt", "#1d1f24", 0.6, nscale=120)
carpet = mat("carpet", "#222327", 0.7, nscale=90)

W = 0.68   # inner half-width
FLOOR = 0.15; ROOF = 1.64
box((0, 1.2, FLOOR - 0.03), (2 * W, 3.0, 0.06), carpet, CAR, bev=0.0)
box((0, 1.25, ROOF + 0.03), (2 * W + 0.1, 2.9, 0.06), liner, CAR, bev=0.0)
# rear right door (opens in s5): hinge at its front edge
DOOR = empty("door", (W, 1.3, 0), CAR); DOOR.rotation_mode = 'XYZ'
for sx in (-1, 1):
    if sx < 0:
        box((sx * (W + 0.03), 1.1, 0.55), (0.06, 2.9, 0.8), trim, CAR, bev=0.0)                # lower door panels
        box((sx * (W + 0.0), 1.1, 0.93), (0.06, 2.9, 0.06), plastic, CAR, bev=0.01)             # window sill
        box((sx * (W - 0.01), 1.1, 0.62), (0.04, 2.9, 0.03), stitch, CAR, bev=0.0)              # door trim seam
        box((sx * (W - 0.02), 1.82, 0.78), (0.06, 0.55, 0.06), plastic, CAR, bev=0.01)          # armrest
        box((sx * (W - 0.035), 1.95, 0.86), (0.02, 0.1, 0.035), chrome, CAR, bev=0.006)         # door handle
        box((sx * (W - 0.02), 1.95, 0.86), (0.015, 0.14, 0.06), trim, CAR, bev=0.006)
    else:
        box((W + 0.03, 0.47, 0.55), (0.06, 1.64, 0.8), trim, CAR, bev=0.0)                     # front door
        box((W, 0.47, 0.93), (0.06, 1.64, 0.06), plastic, CAR, bev=0.01)
        box((W - 0.01, 0.47, 0.62), (0.04, 1.64, 0.03), stitch, CAR, bev=0.0)
        DL = 1.12   # rear door, built in hinge space (y from 0 to DL)
        box((0.03, DL / 2, 0.55), (0.06, DL, 0.8), trim, DOOR, bev=0.0)
        box((0.0, DL / 2, 0.93), (0.06, DL, 0.06), plastic, DOOR, bev=0.01)
        box((-0.01, DL / 2, 0.62), (0.04, DL, 0.03), stitch, DOOR, bev=0.0)
        box((-0.02, 0.52, 0.78), (0.06, 0.55, 0.06), plastic, DOOR, bev=0.01)
        box((-0.035, 0.65, 0.86), (0.02, 0.1, 0.035), chrome, DOOR, bev=0.006)
        box((-0.02, 0.65, 0.86), (0.015, 0.14, 0.06), trim, DOOR, bev=0.006)
        box((0.0, DL - 0.02, 1.25), (0.04, 0.03, 0.6), plastic, DOOR, bev=0.0)    # window frame (glass rolled down)
    box((sx * (W + 0.02), 1.24, 1.28), (0.08, 0.16, 0.7), liner, CAR, bev=0.01)             # B pillar
    box((sx * (W + 0.0), 2.48, 1.28), (0.1, 0.14, 0.72), liner, CAR, bev=0.01)              # C pillar (slim)
    box((sx * (W + 0.02), 1.1, ROOF - 0.02), (0.08, 2.9, 0.06), liner, CAR, bev=0.01)       # roof rail
    box((sx * (W + 0.02), 0.05, 1.28), (0.08, 0.1, 0.7), liner, CAR, bev=0.01)              # A pillar
    box((sx * (W - 0.03), 1.8, ROOF - 0.08), (0.03, 0.22, 0.03), plastic, CAR, bev=0.008)  # grab handle
# rear window frame
box((0, 2.55, 0.6), (2 * W + 0.1, 0.06, 1.0), trim, CAR, bev=0.0)
box((0, 2.42, 1.16), (2 * W, 0.3, 0.04), plastic, CAR, bev=0.01)
box((0, 2.6, ROOF - 0.03), (2 * W + 0.1, 0.12, 0.1), liner, CAR, bev=0.01)
for sx in (-1, 1): box((sx * (W - 0.02), 2.58, 1.4), (0.1, 0.06, 0.5), liner, CAR, bev=0.01)
box((0.3, 2.45, 1.19), (0.18, 0.08, 0.02), mat("brake", "#4a0d0d", 0.5, 0.6), CAR, bev=0.0)

# ---- rear bench ----
box((0, 1.95, 0.32), (2 * W - 0.02, 0.55, 0.36), fabric, CAR, bev=0.04)
box((0, 1.92, 0.47), (2 * W - 0.06, 0.6, 0.08), fabric2, CAR, bev=0.03)
box((0, 2.24, 0.82), (2 * W - 0.04, 0.14, 0.68), fabric, CAR, rot=(math.radians(-8), 0, 0), bev=0.04)
for sx in (-0.45, 0.0, 0.45):
    box((sx + 0.22, 2.165, 0.82), (0.012, 0.01, 0.6), stitch, CAR, rot=(math.radians(-8), 0, 0), bev=0.0)
    box((sx + 0.22, 1.66, 0.48), (0.012, 0.02, 0.06), stitch, CAR, bev=0.0)
box((0, 2.168, 0.62), (2 * W - 0.1, 0.01, 0.012), stitch, CAR, rot=(math.radians(-8), 0, 0), bev=0.0)
box((0, 1.632, 0.5), (2 * W - 0.1, 0.012, 0.012), stitch, CAR, bev=0.0)
for sx in (-0.42, 0.0):
    box((sx, 2.28, 1.28), (0.26 if sx else 0.22, 0.1, 0.17), fabric, CAR, bev=0.04)
    box((sx, 2.235, 1.28), (0.2 if sx else 0.16, 0.01, 0.008), stitch, CAR, bev=0.0)
    for px in (-0.06, 0.06): cyl((sx + px, 2.28, 1.17), 0.008, 0.08, chrome, CAR)
strap((-W + 0.05, 2.22, 1.32), (-0.18, 1.76, 0.52), 0.05, 0.01, beltm, CAR)
strap((-W + 0.05, 1.8, 0.52), (-0.18, 1.76, 0.52), 0.05, 0.01, beltm, CAR)
box((-W + 0.05, 2.22, 1.34), (0.04, 0.04, 0.06), plastic, CAR, bev=0.01)
box((-0.12, 1.74, 0.53), (0.04, 0.06, 0.06), chrome, CAR, bev=0.01)
box((0.05, 1.74, 0.53), (0.04, 0.06, 0.08), mat("buckle", "#b0322c", 0.5), CAR, bev=0.01)

# ---- front seats ----
def front_seat(x, headrest=True, back_h=0.74):
    g = empty("seat", (x, 0, 0), CAR)
    bz = 0.43 + back_h / 2
    box((0, 0.95, 0.34), (0.46, 0.5, 0.18), fabric, g, bev=0.04)
    box((0, 1.12, bz), (0.46, 0.13, back_h), fabric, g, rot=(math.radians(-10), 0, 0), bev=0.05)
    for bx in (-0.19, 0.19):
        box((bx, 1.065, bz), (0.07, 0.04, back_h - 0.08), fabric2, g, rot=(math.radians(-10), 0, 0), bev=0.02)
    for sx in (-0.15, 0.15):
        box((sx, 1.185, bz), (0.01, 0.012, back_h - 0.1), stitch, g, rot=(math.radians(-10), 0, 0), bev=0.0)
    box((0, 1.19, 0.6), (0.3, 0.012, 0.01), stitch, g, rot=(math.radians(-10), 0, 0), bev=0.0)
    box((0, 1.19, 0.62), (0.3, 0.03, 0.22), plastic, g, rot=(math.radians(-10), 0, 0), bev=0.01)
    if not headrest: return g
    box((0, 1.2, 1.33), (0.27, 0.1, 0.19), fabric, g, bev=0.04)
    box((0, 1.152, 1.33), (0.2, 0.01, 0.008), stitch, g, bev=0.0)
    box((0, 1.252, 1.33), (0.2, 0.01, 0.008), stitch, g, bev=0.0)
    for px in (-0.07, 0.07): cyl((px, 1.2, 1.2), 0.008, 0.08, chrome, g)
    return g
DX = -0.48; PX = 0.5
front_seat(DX); front_seat(PX, headrest=False, back_h=0.6)
strap((W - 0.05, 1.2, 1.36), (W - 0.08, 1.18, 0.55), 0.05, 0.01, beltm, CAR)
box((W - 0.05, 1.2, 1.38), (0.04, 0.05, 0.07), plastic, CAR, bev=0.01)
# centre console (long) with an audio panel at its rear end + floor toy
box((0.02, 1.0, 0.33), (0.2, 0.16, 0.6), plastic, CAR, bev=0.03)                 # short centre stack
box((0.02, 0.97, 0.64), (0.22, 0.2, 0.05), fabric2, CAR, bev=0.015)
box((-0.03, 0.97, 0.672), (0.08, 0.05, 0.006), mat("radiodisp", "#ffb347", 0.4, 2.5), CAR, bev=0.0)
KNOB = empty("knob", (0.05, 0.97, 0.675), CAR); KNOB.rotation_mode = 'XYZ'
cyl((0, 0, 0), 0.02, 0.025, chrome, KNOB, v=16)
box((0, -0.012, 0.013), (0.004, 0.012, 0.002), mat("knobmark", "#ffb347", 0.4, 3.0), KNOB, bev=0.0)
toy = empty("toy", (-0.3, 1.5, FLOOR), CAR); toy.rotation_euler = (0, 0, 0.5); toy.scale = (1.4, 1.4, 1.4)
tm = mat("toyred", "#d8433b", 0.5); tw = mat("toywhl", "#1a1a1a", 0.6)
box((0, 0, 0.05), (0.16, 0.08, 0.05), tm, toy, bev=0.015)
box((0.01, 0, 0.09), (0.08, 0.07, 0.04), mat("toywin", "#9fd3e6", 0.45), toy, bev=0.012)
for wx in (-0.05, 0.05):
    for wy in (-0.042, 0.042): cyl((wx, wy, 0.025), 0.022, 0.016, tw, toy, rot=(math.pi / 2, 0, 0))

# ---- child car seat (rear right) : s1, s6, s7 ----
CSEAT = empty("carseat", (0, 0, 0), CAR)
JX, JY = 0.2, 1.95
cs = mat("carseat", "#5b2f3e", 0.6, nscale=50); cspad = mat("carseatpad", "#7a4757", 0.66, nscale=70)
box((JX, 1.97, 0.565), (0.42, 0.5, 0.13), cs, CSEAT, bev=0.04)
box((JX, 1.97, 0.635), (0.36, 0.44, 0.03), cspad, CSEAT, bev=0.01)
box((JX, 2.1, 0.95), (0.42, 0.08, 0.72), cs, CSEAT, rot=(math.radians(-6), 0, 0), bev=0.04)
box((JX, 2.055, 0.93), (0.32, 0.03, 0.6), cspad, CSEAT, rot=(math.radians(-6), 0, 0), bev=0.012)
for sx in (-1, 1):
    box((JX + sx * 0.195, 1.98, 0.74), (0.04, 0.4, 0.22), cs, CSEAT, bev=0.015)
KS = 0.4; HSK = 0.45; KROOTZ = 0.30
TILT = 0.22
pivz = KROOTZ + 1.62 * KS
for sx in (-1, 1):   # head wings (short, so the pigtails clear them), splayed so the right one meets her tilted head
    ox = (0.295 * HSK / 0.52 + 0.04) * KS; oz = (HSK / 2 + 0.02) * KS - 0.05
    a = TILT * sx
    wx = sx * (ox * math.cos(TILT) + oz * math.sin(TILT))
    wz = -ox * math.sin(TILT) + oz * math.cos(TILT)
    box((JX + wx, 2.0, pivz + wz), (0.03, 0.18, 0.2), cs, CSEAT, rot=(0, a, 0), bev=0.012)
    box((JX + wx - sx * 0.016, 2.0, pivz + wz), (0.006, 0.14, 0.15), cspad, CSEAT, rot=(0, a, 0), bev=0.0)
box((JX, 2.1, pivz + 0.27 * KS + 0.17), (0.4, 0.08, 0.06), cs, CSEAT, bev=0.02)
box((JX, 2.03, 1.2), (0.12, 0.01, 0.03), mat("label", "#d8c7a0", 0.6), CSEAT, rot=(math.radians(-6), 0, 0), bev=0.0)
# booster cushion for June 7 (s2)
BOOST = empty("booster", (0, 0, 0), CAR)
box((0.36, 1.98, 0.57), (0.38, 0.42, 0.1), cs, BOOST, bev=0.03)
for sx in (-1, 1): box((0.36 + sx * 0.18, 1.98, 0.63), (0.04, 0.36, 0.08), cs, BOOST, bev=0.015)

# ---- dashboard + wheel (out of frame, they shade the scene) ----
box((0, -0.25, 0.8), (2 * W, 0.5, 0.25), plastic, CAR, bev=0.03)
bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.022, location=(DX, 0.33, 1.02),
                                 rotation=(math.radians(70), 0, 0))
wheel = bpy.context.object; wheel.data.materials.append(plastic); wheel.parent = CAR
cyl((DX, 0.25, 0.97), 0.04, 0.2, plastic, CAR, rot=(math.radians(70), 0, 0))

# ---- camera + rear-view mirror ----
CAMP = Vector((-0.1, 0.15, 1.2))
CAM_YAW, CAM_PITCH = math.radians(15), math.radians(-5)
CAM_DIR = Vector((math.sin(CAM_YAW), math.cos(CAM_YAW), math.tan(CAM_PITCH)))
MIR = Vector((CAMP.x + 0.47 * math.tan(CAM_YAW), 0.62, 1.33))
mir_rot = look(MIR, MIR + (MIR - CAMP))
mirror_root = empty("mirror", MIR, CAR); mirror_root.rotation_euler = mir_rot
mirror_root.scale = (0.72, 0.72, 0.72)
MIRROR_OBJS = []
MIRROR_OBJS.append(box((0, 0, 0), (0.25, 0.085, 0.035), mat("mirhousing", "#1c1e22", 0.5), mirror_root, bev=0.012))
MIRROR_OBJS.append(box((0, 0, 0.012), (0.232, 0.07, 0.02), mat("mirmetal", "#b9c0c8", 0.03, metal=1.0, noise=0), mirror_root, bev=0.004))
stem = cyl((MIR.x, MIR.y, (MIR.z + ROOF) / 2 + 0.01), 0.01, ROOF - MIR.z, plastic, CAR); MIRROR_OBJS.append(stem)
MIRROR_OBJS.append(box((MIR.x, MIR.y, ROOF - 0.01), (0.07, 0.05, 0.03), plastic, CAR, bev=0.008))
me = bpy.data.meshes.new("glass")
gw, gh = 0.112, 0.033
me.from_pydata([(-gw, -gh, 0), (gw, -gh, 0), (gw, gh, 0), (-gw, gh, 0)], [], [(0, 1, 2, 3)])
uvl = me.uv_layers.new(name="UVMap")
for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uvl.data[i].uv = uv
glass = bpy.data.objects.new("glass", me); sc.collection.objects.link(glass); glass.parent = mirror_root
glass.location = (0, 0, 0.0231)
gm = bpy.data.materials.new("mirglass"); gm.use_nodes = True
N = gm.node_tree.nodes; Lk = gm.node_tree.links
for n in list(N): N.remove(n)
outn = N.new("ShaderNodeOutputMaterial")
imgn = N.new("ShaderNodeTexImage"); imgn.extension = 'EXTEND'
em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.9
gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.03; gl.inputs["Color"].default_value = (0.6, 0.62, 0.66, 1)
ad = N.new("ShaderNodeMixShader"); ad.inputs[0].default_value = 0.22
Lk.new(imgn.outputs["Color"], em.inputs["Color"])
Lk.new(em.outputs[0], ad.inputs[1]); Lk.new(gl.outputs[0], ad.inputs[2])
em2 = N.new("ShaderNodeEmission"); em2.inputs["Strength"].default_value = 1.0; em2.inputs["Color"].default_value = (0.05, 0.065, 0.1, 1)
adn = N.new("ShaderNodeAddShader")
Lk.new(ad.outputs[0], adn.inputs[0]); Lk.new(em2.outputs[0], adn.inputs[1])
Lk.new(adn.outputs[0], outn.inputs["Surface"])
me.materials.append(gm)
MIRROR_OBJS.append(glass)
# tree air freshener hanging from the mirror (half the old size)
fresh = empty("fresh", (MIR.x - 0.06, MIR.y, MIR.z - 0.015), CAR); fresh.scale = (0.4, 0.4, 0.4)
fresh.rotation_mode = 'XYZ'
strap((0, 0, 0), (0, 0, -0.07), 0.006, 0.006, mat("string", "#e8e0c8", 0.6), fresh)
ftm = mat("freshtree", "#2f9a4e", 0.6, nscale=80)
box((0, 0, -0.085), (0.04, 0.008, 0.035), ftm, fresh, bev=0.0)
box((0, 0, -0.115), (0.06, 0.008, 0.035), ftm, fresh, bev=0.0)
box((0, 0, -0.145), (0.08, 0.008, 0.035), ftm, fresh, bev=0.0)
box((0, 0, -0.172), (0.016, 0.008, 0.025), mat("freshtrunk", "#8a5a33", 0.6), fresh, bev=0.0)

# ---------------- characters ----------------
DS = 0.82; DROOTZ = -0.198
DAD = make_char("dad", "#22304f", "#2f3438", "#2a1d16", HS=HS_ADULT, stubble=True, lids=True)
DAD["root"].parent = CAR; DAD["root"].location = (DX, 0.85, DROOTZ); DAD["root"].scale = (DS, DS, DS)
DAD["root"].rotation_mode = 'XYZ'
jk = mat("dads")
box((0, -0.12, 0.33), (0.36, 0.06, 0.06), jk, DAD["chest"], bev=0.02)
box((0, -0.143, 0.0), (0.02, 0.01, 0.6), mat("zip", "#9aa0a8", 0.4, metal=0.6), DAD["chest"], bev=0.0)
strap((-0.25, 0.0, 0.3), (0.2, -0.15, -0.3), 0.06, 0.012, beltm, DAD["chest"])
for sx in (-1, 1):  # temples that grey over the years
    box((sx * 0.272, -0.08, 0.05), (0.03, 0.14, 0.12), mat("dadgrey", "#2a1d16", 0.6), DAD["hg"], bev=0.01)
DAD["objs"] = tree_of(DAD["root"])

def seated_child(name, shirt, pants, hair, style, ks, hs):
    C = make_char(name, shirt, pants, hair, style=style, HS=hs)
    C["root"].parent = CAR; C["root"].scale = (ks, ks, ks); C["root"].rotation_mode = 'XYZ'
    C["ks"] = ks
    return C

def lap_belt(C, m=beltm):
    objs = [strap((0.21, -0.15, 0.3), (-0.2, -0.155, -0.31), 0.075, 0.02, m, C["chest"]),   # shoulder strap on her chest
            box((0, -0.15, 0.95), (0.46, 0.02, 0.07), m, C["root"], bev=0.0)]                # lap strap
    C["objs"] = tree_of(C["root"])
    return objs

# June 3 (s1): yellow pyjamas, pigtails, harness, bunny
J3 = seated_child("june3", "#f3c93f", "#f1d777", "#5a3a22", "pigtails", KS, HSK)
J3["root"].location = (JX, JY, KROOTZ)
dot = mat("pjdot", "#ffffff", 0.6, noise=0.04)
for (px, pz) in ((-0.1, 0.12), (0.12, -0.05), (-0.05, -0.2), (0.14, 0.2)):
    sph((px, -0.142, pz), 0.025, dot, J3["chest"], (1, 0.3, 1))
har = mat("harness", "#262833", 0.6, nscale=120)
for sx in (-1, 1):
    strap((sx * 0.12, 0.05, 0.33), (sx * 0.12, -0.15, 0.25), 0.075, 0.02, har, J3["chest"])
    strap((sx * 0.12, -0.155, 0.25), (sx * 0.05, -0.155, -0.24), 0.075, 0.02, har, J3["chest"])
box((0, -0.168, 0.02), (0.17, 0.02, 0.07), mat("chestclip", "#c23a37", 0.5), J3["chest"], bev=0.01)
box((0, -0.165, -0.27), (0.14, 0.03, 0.12), mat("buckle2", "#4b4d55", 0.5), J3["chest"], bev=0.015)
J3["objs"] = tree_of(J3["root"])

# plush bunny (June 3's; her son holds it in s6/s7)
bun = empty("bunny", (0, 0, 0), CAR)
bunm = mat("bunny", "#ece3df", 0.7, nscale=80); bunin = mat("bunnyin", "#f2a7b5", 0.65)
bsc = empty("bunsc", (0, 0, 0), bun); bsc.scale = (KS, KS, KS)
sph((0, 0, 0), 0.085, bunm, bsc, (1, 0.85, 1.1))
sph((0, -0.01, 0.12), 0.07, bunm, bsc)
for sx in (-1, 1):
    box((sx * 0.03, 0.0, 0.23), (0.035, 0.025, 0.13), bunm, bsc, rot=(0, sx * 0.25, 0), bev=0.012)
    box((sx * 0.03, -0.014, 0.23), (0.018, 0.006, 0.09), bunin, bsc, rot=(0, sx * 0.25, 0), bev=0.0)
    sph((sx * 0.025, -0.066, 0.13), 0.011, black, bsc)
    sph((sx * 0.06, -0.02, -0.08), 0.03, bunm, bsc)
sph((0, -0.07, 0.11), 0.012, bunin, bsc)
bun.rotation_mode = 'XYZ'

# June 7 (s2): teal t-shirt, sandy legs under shorts, towel, sun hat beside her
sandskin = mat("sandskin", "#dcb48c", 0.75, noise=0.25, nscale=140)
J7 = seated_child("june7", "#3fa7b5", "#dcb48c", "#5a3a22", "pigtails", 0.5, 0.44)
for o in tree_of(J7["root"]):
    if o.type == 'MESH' and o.material_slots and o.material_slots[0].material is MATS["june7p"]:
        o.material_slots[0].material = sandskin
shorts = mat("j7shorts", "#e86f4f", 0.65)
box((0, 0, 0.92), (0.46, 0.29, 0.16), shorts, J7["root"], bev=0.04)
for side in ("L", "R"):
    box((0, 0, -0.12), (0.21, 0.24, 0.26), shorts, J7["hip" + side], bev=0.05)
    for i in range(6):   # sand specks on the shins
        sph((random.uniform(-0.07, 0.07), -0.1, -0.12 - random.uniform(0, 0.2)), 0.012, mat("sand", "#e8d2a8", 0.8), J7["kn" + side])
towel = mat("towel", "#f2efe6", 0.85, nscale=50); stripe = mat("towelstripe", "#2f7fc1", 0.8)
box((0, -0.38, 0.97), (0.62, 0.62, 0.05), towel, J7["root"], bev=0.02)                 # over the lap
box((0, -0.69, 0.75), (0.62, 0.05, 0.45), towel, J7["root"], bev=0.02)                 # hanging over the knees
for zz in (0.62, 0.8): box((0, -0.716, zz), (0.62, 0.006, 0.05), stripe, J7["root"], bev=0.0)
box((0, -0.172, 0.12), (0.6, 0.05, 0.5), towel, J7["chest"], bev=0.02)                 # up over her tummy
box((0, -0.2, 0.3), (0.6, 0.006, 0.05), stripe, J7["chest"], bev=0.0)
lap_belt(J7)
HAT = empty("hat", (-0.02, 1.85, 0.53), CAR); HAT.rotation_euler = (0.08, -0.05, 0.4)
straw = mat("straw", "#d9b26a", 0.75, nscale=120)
cyl((0, 0, 0.01), 0.2, 0.012, straw, HAT, v=24)
cyl((0, 0, 0.055), 0.105, 0.09, straw, HAT, v=20)
cyl((0, 0, 0.04), 0.108, 0.025, mat("hatband", "#c2405a", 0.6), HAT, v=20)

# June 10 (s3): purple hoodie, jeans, long hair
J10 = seated_child("june10", "#7b5ea7", "#3b4f73", "#5a3a22", "long", 0.6, 0.43)
box((0, 0.17, 0.25), (0.36, 0.08, 0.2), MATS["june10s"], J10["chest"], bev=0.04)   # hood
lap_belt(J10)

# June 13 (s4, s5): grey hoodie, dark jeans, long hair, phone
J13 = seated_child("june13", "#8a8f99", "#2b3242", "#5a3a22", "long", 0.7, 0.42)
box((0, 0.17, 0.25), (0.36, 0.08, 0.2), MATS["june13s"], J13["chest"], bev=0.04)
box((0, -0.15, -0.12), (0.3, 0.02, 0.14), mat("pocket", "#7d828c", 0.7), J13["chest"], bev=0.01)   # hoodie pocket
J13BELT = lap_belt(J13)
J13["back"] = empty("j13back", (0, 0.215, 0.12), J13["chest"])     # under her upper back (hand contact)
J13["knee"] = empty("j13knee", (0, 0.18, -0.4), J13["hipR"])       # under her right knee (hand contact)
J13["objs"] = tree_of(J13["root"])
PHONE = empty("phone", (0, 0, 0), CAR); PHONE.rotation_mode = 'XYZ'
box((0, 0, 0), (0.075, 0.15, 0.01), mat("phonecase", "#2d2f35", 0.45), PHONE, bev=0.004)
box((0, 0, 0.0055), (0.066, 0.138, 0.002), mat("phonescreen", "#a9c8ff", 0.3, 1.2), PHONE, bev=0.0)

# June ~35 (s6, s7): the driver now, seen only in the mirror
J35 = make_char("june35", "#7a3b4f", "#2f3438", "#5a3a22", style="long", HS=0.4, lids=True)
J35["root"].parent = CAR; J35["root"].location = (DX, 0.85, DROOTZ + 0.02); J35["root"].scale = (0.8, 0.8, 0.8)
strap((-0.25, 0.0, 0.3), (0.2, -0.15, -0.3), 0.06, 0.012, beltm, J35["chest"])
J35["objs"] = tree_of(J35["root"])

# her son, ~4 (s6, s7): dark curly hair, green pyjamas, in the car seat with the bunny
SON = seated_child("son", "#3f8f5a", "#4f9e68", "#1e1612", "curly", 0.42, 0.45)
SON["root"].location = (JX, JY, KROOTZ)
for (px, pz) in ((-0.1, 0.12), (0.12, -0.05), (-0.05, -0.2), (0.14, 0.2)):
    sph((px, -0.142, pz), 0.025, mat("pjstar", "#f3e28a", 0.6, noise=0.04), SON["chest"], (1, 0.3, 1))
for sx in (-1, 1):
    strap((sx * 0.12, 0.05, 0.33), (sx * 0.12, -0.15, 0.25), 0.075, 0.02, har, SON["chest"])
    strap((sx * 0.12, -0.155, 0.25), (sx * 0.05, -0.155, -0.24), 0.075, 0.02, har, SON["chest"])
box((0, -0.168, 0.02), (0.17, 0.02, 0.07), MATS["chestclip"], SON["chest"], bev=0.01)
box((0, -0.165, -0.27), (0.14, 0.03, 0.12), MATS["buckle2"], SON["chest"], bev=0.015)
SON["objs"] = tree_of(SON["root"])

# Mom (s3): passenger seat, out of frame except her arm reaching the audio knob
MOM = make_char("mom", "#b5566b", "#2f3438", "#6b3b2a", style="long", HS=0.4)
MOM["root"].parent = CAR; MOM["root"].location = (PX, 0.85, DROOTZ); MOM["root"].scale = (0.8, 0.8, 0.8)
MOM["objs"] = tree_of(MOM["root"])

# ============================ the street (moves past) ============================
STREET = empty("STREET")
V = 5.0   # m/s; streetlights every 10 m -> a sweep every 2.0 s
asph = mat("asphalt", "#20242c", 0.62, nscale=6)
box((0, 10, -0.3), (14, 300, 0.2), asph, STREET, bev=0.0)
lane = mat("lane", "#b9b29a", 0.6)
for i in range(-18, 30): box((0, i * 8.0, -0.195), (0.12, 3.0, 0.01), lane, STREET, bev=0.0)
side = mat("sidewalk", "#4a4f58", 0.65, nscale=8)
grass = mat("grass", "#1c2e24", 0.7, nscale=6)
TOWN = empty("TOWN", (0, 0, 0), STREET)
COAST = empty("COAST", (0, 0, 0), STREET)
for sx in (-1, 1):
    box((sx * 8.0, 10, -0.15), (2.0, 300, 0.3), side, TOWN if sx < 0 else STREET, bev=0.0)
    box((sx * 7.0, 10, -0.12), (0.15, 300, 0.36), mat("curb", "#6a6f78", 0.6), STREET, bev=0.0)
    box((sx * 20.0, 10, -0.2), (22.0, 300, 0.2), grass, TOWN if sx < 0 else STREET, bev=0.0)
pole = mat("pole", "#3a3f47", 0.5)
lampg = mat("lampglow", "#ffcf8a", 0.4, 18.0)
LAMP_Y = [-3.5 + 10.0 * k for k in range(-8, 5)]
for y0 in LAMP_Y:
    cyl((7.6, y0, 2.3), 0.09, 5.0, pole, STREET, v=10)
    box((6.9, y0, 4.75), (1.5, 0.12, 0.1), pole, STREET, bev=0.0)
    box((6.2, y0, 4.68), (0.5, 0.26, 0.1), pole, STREET, bev=0.02)
    box((6.2, y0, 4.62), (0.4, 0.2, 0.03), lampg, STREET, bev=0.0)
    ld = bpy.data.lights.new("lamp", 'SPOT'); ld.energy = 5200; ld.color = (1.0, 0.72, 0.42)
    ld.shadow_soft_size = 0.35; ld.spot_size = math.radians(150); ld.spot_blend = 0.6
    lo = bpy.data.objects.new("lamp", ld); sc.collection.objects.link(lo); lo.parent = STREET
    lo.location = (6.2, y0, 4.5); lo.rotation_euler = (0, math.radians(25), 0)
# town, left side: houses with warm windows
wall_cols = ["#3c4a63", "#4d3f5c", "#3f5a5a", "#5a4a3f"]
winm = mat("winwarm", "#ffbb6b", 0.4, 3.0)
roofm = mat("roofdark", "#1d2028", 0.6)
for i, y0 in enumerate(range(-120, 140, 15)):
    wm = mat("hw%d" % (i % 4), wall_cols[i % 4], 0.62, nscale=4)
    box((-14.0, y0, 2.0), (6.0, 9.0, 4.0), wm, TOWN, bev=0.0)
    box((-14.0, y0, 4.6), (6.6, 9.6, 1.2), roofm, TOWN, bev=0.0)
    for wy in (-2.6, 2.6):
        if (i + int(wy)) % 3: box((-10.96, y0 + wy, 2.2), (0.05, 1.3, 1.1), winm, TOWN, bev=0.0)
# right side trees + hedges (kept clear of the family house)
treem = mat("tree", "#1f3b2c", 0.7, nscale=3); trunk = mat("trunk", "#3a2b22", 0.7)
HOUSE_X = 13.8
HOUSE_YW = 0.15 + 11.4 * 2.0      # world y where the house sits mid-way in the visible window slice
HOUSE_Y0 = HOUSE_YW - V * 3.0                  # ... reached at section time 3.0 s
for y0 in range(-120, 140, 11):
    if abs(y0 - HOUSE_Y0) < 8: continue
    if any(abs(y0 - ly) < 2.5 for ly in LAMP_Y): y0 += 4
    cyl((11.0, y0, 1.0), 0.18, 2.0, trunk, STREET, v=8)
    cone((11.0, y0, 3.4), 1.6, 3.4, treem, STREET)
    if abs(y0 + 5 - HOUSE_Y0) > 8: box((9.4, y0 + 5, 0.5), (0.8, 4.0, 1.0), treem, STREET, bev=0.0)
# the family house: small, lit porch facing the street
H = empty("house", (HOUSE_X, HOUSE_Y0, 0), STREET); H.scale = (1.0, 1.0, 1.0)
hwall = mat("homewall", "#c9b48a", 0.6, nscale=4)
hroof = mat("homeroof", "#5a2f2a", 0.6, nscale=5)
box((0, 0, 1.6), (5.0, 7.0, 3.2), hwall, H, bev=0.0)
box((0, 0, 3.6), (5.6, 7.6, 0.8), hroof, H, bev=0.0)
box((0, 0, 4.25), (3.2, 7.4, 0.6), hroof, H, bev=0.0)
box((-2.52, 1.0, 1.05), (0.06, 1.0, 2.0), mat("homedoor", "#3d5a7a", 0.55), H, bev=0.0)
box((-2.56, 1.33, 1.05), (0.04, 0.06, 0.06), chrome, H, bev=0.0)
for wy in (-1.8, 3.0): box((-2.52, wy, 1.7), (0.06, 1.4, 1.1), winm, H, bev=0.0)
box((-3.4, 1.0, 0.1), (1.8, 2.4, 0.2), mat("porchdeck", "#7a5c43", 0.6), H, bev=0.0)
box((-3.4, 1.0, 2.55), (1.9, 2.6, 0.12), hroof, H, bev=0.0)
for py in (-0.1, 2.1): cyl((-4.2, py, 1.3), 0.06, 2.4, mat("porchpost", "#e8e2d4", 0.6), H, v=8)
box((-2.6, 1.85, 2.3), (0.12, 0.18, 0.24), mat("porchlamp", "#ffd28f", 0.4, 30.0), H, bev=0.0)
for i in range(9): sph((-4.3, -0.2 + i * 0.3, 2.5 - 0.08 * math.sin(i / 8 * math.pi)), 0.05, mat("bulbs", "#ffcf7a", 0.4, 25.0), H)
pl = bpy.data.lights.new("porch", 'POINT'); pl.energy = 1400; pl.color = (1.0, 0.7, 0.4); pl.shadow_soft_size = 0.2
plo = bpy.data.objects.new("porch", pl); sc.collection.objects.link(plo); plo.parent = H; plo.location = (-3.4, 1.0, 2.3)
box((-5.3, -2.5, 0.75), (0.25, 0.4, 0.3), mat("mailbox", "#3a5f8a", 0.5), H, bev=0.02)
cyl((-5.3, -2.5, 0.3), 0.04, 0.6, pole, H, v=8)
box((-6.0, 1.0, -0.12), (2.4, 2.2, 0.06), mat("path", "#8a8478", 0.7), H, bev=0.0)     # path to the curb

# coast (s2): dim sea on the left with a moon glitter, guard rail, dark hill right, a lit exit sign
seam = mat("sea", "#0d1c33", 0.18, noise=0.1, nscale=2)
box((-1009, 300, -1.0), (2000, 2400, 0.1), seam, COAST, bev=0.0)
for i in range(-40, 60): cyl((-7.5, i * 4.0, 0.25), 0.05, 0.9, mat("railpost", "#7d828a", 0.5), COAST, v=6)
box((-7.45, 30, 0.6), (0.06, 400, 0.22), mat("rail", "#9aa0a8", 0.4, metal=0.5), COAST, bev=0.0)
MOONW = Vector((-26.0, 330.0, 34.0))
moon = sph(tuple(MOONW), 6.0, mat("moon", "#f4f1e0", 0.5, 6.0), None)
glit = mat("glitter", "#cfd8ff", 0.4, 1.2)
GLITTER = []
for i in range(14):
    yy = 150 + i * 12.0; xx = -0.1 + (MOONW.x + 0.1) * (yy / MOONW.y)
    GLITTER.append(box((xx, yy, -0.9), (1.2 + i * 0.3, 2.0, 0.02), glit, None, bev=0.0))
box((22, 30, 3.0), (16, 400, 9.0), mat("hill", "#1a231d", 0.8, nscale=1.5), COAST, rot=(0, math.radians(-12), 0), bev=0.0)
SIGN_Y0 = 0.15 + 8.3 * 2.0 - V * 2.5
SG = empty("sign", (8.2, SIGN_Y0, -3.14), COAST); SG.scale = (1.2, 1.2, 1.2)
for py in (-1.25, 1.25): cyl((0, py, 2.7), 0.08, 5.4, pole, SG, v=8)
sgreen = mat("signgreen", "#1f6b3e", 0.4, 0.9)
box((0, 0, 4.7), (0.12, 3.4, 1.7), sgreen, SG, bev=0.03)
signw = mat("signwhite", "#f2f2ea", 0.4, 4.0)
for fx in (-0.065, 0.065):
    box((fx, 0, 4.7), (0.01, 3.2, 1.5), mat("signedge", "#e8e8e0", 0.4, 1.5), SG, bev=0.0)
    box((fx * 1.05, 0, 4.7), (0.012, 3.06, 1.36), sgreen, SG, bev=0.0)
    for (yy, zz, ww) in ((-0.6, 5.05, 1.6), (-0.4, 4.7, 2.0), (-0.75, 4.35, 1.3)):
        box((fx * 1.1, yy, zz), (0.01, ww, 0.18), signw, SG, bev=0.0)
    box((fx * 1.1, 1.15, 4.6), (0.01, 0.16, 0.6), signw, SG, bev=0.0)              # arrow shaft
    box((fx * 1.1, 1.15, 4.95), (0.01, 0.42, 0.14), signw, SG, rot=(0.7, 0, 0), bev=0.0)
sgl = bpy.data.lights.new("signlight", 'SPOT'); sgl.energy = 600; sgl.color = (0.9, 0.95, 1.0); sgl.spot_size = 1.2
sglo = bpy.data.objects.new("signlight", sgl); sc.collection.objects.link(sglo); sglo.parent = SG
sglo.location = (0, -2.5, 3.0); sglo.rotation_euler = (math.radians(-70), 0, 0)
COAST_EXTRA = [moon] + GLITTER

# fireworks (s3): bursts far behind the car, seen through the rear window; a flash light by the right window
FW = []
fw_cols = [("#ff4d5e", 0.3), ("#ffd166", 1.4), ("#59d6c8", 2.5), ("#ff7ae0", 3.6)]
pts = []
for i in range(40):
    zz = 1 - 2 * (i + 0.5) / 40; rr = math.sqrt(1 - zz * zz); ph = i * 2.39996
    pts.append((rr * math.cos(ph), rr * math.sin(ph), zz))
for j, ((hx, tb), pos) in enumerate(zip(fw_cols, [(-6, 90, 9.0), (9, 100, 10.5), (-1, 85, 8.0), (13, 95, 9.5)])):
    e = empty("burst%d" % j, pos, None)
    fm = mat("fw%d" % j, hx, 0.5, 30.0)
    for p in pts: sph(p, 0.05, fm, e)
    sph((0, 0, 0), 0.12, fm, e)
    FW.append((e, fm.name, tb, hx))
fwl = bpy.data.lights.new("fwflash", 'AREA'); fwl.size = 2.0; fwl.energy = 0
fwlo = bpy.data.objects.new("fwflash", fwl); sc.collection.objects.link(fwlo); fwlo.parent = CAR
fwlo.location = (1.8, 3.2, 2.2); fwlo.rotation_euler = look(fwlo.location, (0.3, 1.9, 1.0))
fwlo.visible_camera = False

# slight haze outside the cabin
hz = bpy.data.materials.new("haze"); hz.use_nodes = True
N = hz.node_tree.nodes
for n in list(N): N.remove(n)
vo = N.new("ShaderNodeVolumePrincipled"); vo.inputs["Density"].default_value = 0.0035
vo.inputs["Color"].default_value = (0.35, 0.45, 0.8, 1); vo.inputs["Anisotropy"].default_value = 0.4
oo = N.new("ShaderNodeOutputMaterial"); hz.node_tree.links.new(vo.outputs[0], oo.inputs["Volume"])
for (hc, hsz) in (((0, 60, 8), (60, 110, 20)), ((18, -5, 8), (34.5, 20, 20)), ((-18, -5, 8), (34.5, 20, 20))):
    pass  # haze volume removed (render time)

# ============================ lights ============================
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.012, 0.022, 0.06, 1); bg.inputs[1].default_value = 1.0
def area(name, loc, tgt, size, energy, color, parent=CAR, shape='RECTANGLE', sy=None):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color
    d.shape = shape; d.size = size; d.size_y = sy if sy else size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.parent = parent
    o.location = loc; o.rotation_euler = look(loc, tgt)
    o.visible_camera = False; o.visible_volume_scatter = False
    return o
area("dash", (0, -0.08, 0.86), (0.1, 2.0, 1.15), 0.7, 34, (1.0, 0.58, 0.28), sy=0.16)
area("floorglow", (0, 0.1, 0.75), (0, 1.0, 0.2), 0.5, 10, (1.0, 0.62, 0.32), sy=0.15)
area("cluster", (DX, 0.12, 1.08), (DX, 0.7, 1.35), 0.3, 6, (1.0, 0.7, 0.45), sy=0.1)
for sx in (-1, 1):
    area("winfill", (sx * 1.6, 1.8, 1.4), (0, 1.9, 0.9), 1.4, 120, (0.42, 0.56, 1.0), sy=0.8)
area("rearfill", (0, 3.6, 1.6), (0, 1.6, 0.9), 1.6, 70, (0.4, 0.55, 1.0), sy=0.7)
box((0, 0.0, 0.93), (0.5, 0.02, 0.01), mat("dashstrip", "#ffa04a", 0.4, 6.0), CAR, bev=0.0)
phl = bpy.data.lights.new("phoneglow", 'AREA'); phl.size = 0.07; phl.energy = 0; phl.color = (0.7, 0.8, 1.0)
phlo = bpy.data.objects.new("phoneglow", phl); sc.collection.objects.link(phlo); phlo.parent = PHONE
phlo.location = (0, 0, 0.02); phlo.rotation_euler = (math.pi, 0, 0); phlo.visible_camera = False
dome = bpy.data.lights.new("domelight", 'AREA'); dome.size = 0.25; dome.energy = 0; dome.color = (1.0, 0.85, 0.65)
domeo = bpy.data.objects.new("domelight", dome); sc.collection.objects.link(domeo); domeo.parent = CAR
domeo.location = (0.1, 1.7, ROOF - 0.04); domeo.visible_camera = False
box((0.1, 1.7, ROOF - 0.01), (0.22, 0.12, 0.02), mat("domelens", "#e9e2d0", 0.5), CAR, bev=0.006)

# ============================ cameras ============================
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam)
cam.parent = CAR; cam.location = CAMP; cam.rotation_mode = 'QUATERNION'
CAM_Q0 = CAM_DIR.to_track_quat('-Z', 'Y')
cam.rotation_quaternion = CAM_Q0
cam_d.lens = 30; cam_d.sensor_fit = 'AUTO'; cam_d.clip_start = 0.03
eye_d = bpy.data.cameras.new("eyecam"); eyecam = bpy.data.objects.new("eyecam", eye_d); sc.collection.objects.link(eyecam)
eyecam.parent = CAR
eyecam.location = (-0.12, 0.2, 1.35)
eye_d.lens = 62; eye_d.sensor_fit = 'HORIZONTAL'; eye_d.clip_start = 0.05
def eyes_world(hs, rootloc, s):
    return Vector((rootloc[0], rootloc[1] - 0.252 * (hs / 0.52) * s, rootloc[2] + (1.62 + hs / 2 + 0.02 + 0.04 * hs / 0.52) * s))
DAD_EYES = eyes_world(0.42, (DX, 0.85, DROOTZ), DS)

# ============================ animation ============================
def blink_curve(t, a, dur):
    if t < a or t > a + dur: return 0.0
    return math.sin(math.pi * (t - a) / dur) ** 1.5

ALL_GROUPS = {
    "carseat": tree_of(CSEAT), "booster": tree_of(BOOST), "bunny": tree_of(bun), "hat": tree_of(HAT),
    "phone": tree_of(PHONE), "j3": J3["objs"], "j7": tree_of(J7["root"]), "j10": tree_of(J10["root"]),
    "j13": J13["objs"], "j35": J35["objs"], "son": SON["objs"], "mom": MOM["objs"], "dad": DAD["objs"],
    "town": tree_of(TOWN), "coast": tree_of(COAST) + COAST_EXTRA, "house": tree_of(H),
    "fw": sum((tree_of(e) for e, *_ in FW), []) + [fwlo],
}
SEC_VIS = {
    1: {"carseat", "bunny", "j3", "dad", "town", "house"},
    2: {"booster", "hat", "j7", "dad", "coast"},
    3: {"j10", "dad", "mom", "town", "fw"},
    4: {"j13", "phone", "dad", "town"},
    5: {"j13", "phone", "dad", "town", "house"},
    6: {"carseat", "bunny", "son", "j35", "town", "house"},
    7: {"carseat", "bunny", "son", "j35", "town", "house"},
}
_cur_sec = [None]
def set_section(sec):
    if _cur_sec[0] == sec: return
    on = SEC_VIS[sec]
    for g, objs in ALL_GROUPS.items():
        for o in objs: o.hide_render = g not in on
    _cur_sec[0] = sec

def seat_child(C, x, booster=0.0):
    ks = C["ks"]
    C["root"].location = (x, 2.18 - 0.14 * ks - 0.01, 0.53 + booster - 0.9 * ks)
    C["root"].rotation_euler = (0, 0, 0)

def car_motion(t, sec):
    if sec == 5:
        CAR.rotation_euler = (0, 0, 0); return 0.0
    roll = math.radians(0.3) * math.sin(2 * math.pi * t / 2.3) + math.radians(0.08) * math.sin(2 * math.pi * t / 0.9 + 1.0)
    pitch = math.radians(0.12) * math.sin(2 * math.pi * t / 1.7 + 0.4)
    CAR.rotation_euler = (pitch, roll, 0)
    return roll

def dad_drive(t, ts, look_at_kid, soft, smile=0.0, crinkle=0.0):
    gx = lerp(-0.022, 0.016, look_at_kid); gz = lerp(0.004, -0.006, look_at_kid)
    blink = max(blink_curve(ts, 0.45, 0.16), blink_curve(ts, 2.55, 0.16), blink_curve(ts, 3.75, 0.16))
    def dl(p): return ((p[0] - DX) / DS, (p[1] - 0.85) / DS, (p[2] - DROOTZ) / DS)
    DAD["root"].location = (DX, 0.85, DROOTZ); DAD["root"].rotation_euler = (0, 0, 0)
    hL = dl((DX - 0.16, 0.36, 1.1)); hR = dl((DX + 0.16, 0.36, 1.1))
    pose(DAD, armL=hL, armR=hR, legs=SIT, head=(0.02 + 0.006 * math.sin(t * 1.3), 0, 0.01 * math.sin(t * 0.7)),
         brows=(-0.08 * soft - 0.1 * crinkle, 0.08 * soft + 0.1 * crinkle), blink=max(blink, 0.4 * crinkle),
         smile=0.25 * soft + smile, gaze=(gx, gz), lid=soft + 1.4 * crinkle,
         breath=math.sin(2 * math.pi * t / 4.2), poleL=(0.6, 0.2, -1), poleR=(0.6, 0.2, -1))

def apply_frame(f):
    sec = min(7, (f - 1) // 120 + 1)
    ts = ((f - 1) % 120) / FPS
    t = (f - 1) / FPS
    set_section(sec)
    if sec == 3:
        keep = set(tree_of(MOM["shL"]))
        for o in MOM["objs"]: o.visible_camera = o in keep
    roll = car_motion(t, sec)
    fresh.rotation_euler = (0.1 * math.sin(2 * math.pi * t / 1.4 + 0.6), -0.16 * math.sin(2 * math.pi * t / 1.6) - 3 * roll, 0)
    street_t = {5: 0.0, 7: ts + 5.0}.get(sec, ts)
    STREET.location.y = V * street_t
    H.location = (HOUSE_X, HOUSE_Y0, 0)
    DOOR.rotation_euler = (0, 0, 0)
    KNOB.rotation_euler = (0, 0, 0)
    cam.location = CAMP; cam.rotation_quaternion = CAM_Q0
    age = (sec - 1) / 4 if sec <= 5 else 1.0
    dad_hair = hexlerp("#2a1d16", "#4a4642", age)
    set_col("dadh", dad_hair); set_col("dadbrow", dad_hair)
    set_col("dadgrey", hexlerp("#2a1d16", "#a39d95", age))
    br_ = math.sin(2 * math.pi * t / 4.0)
    eye_target = DAD_EYES
    phl.energy = 0.0; domeo.data.energy = 0.0
    for o in J13BELT: o.hide_render = "j13" not in SEC_VIS[sec]

    if sec == 1:      # June 3 falls asleep; the home slides past; Dad checks on her twice
        look1 = win(ts, 0.85, 1.75, 0.18); look2 = win(ts, 4.1, 5.2, 0.18)
        soft = max(win(ts, 1.15, 1.85, 0.3), ease((ts - 4.4) / 0.35))
        dad_drive(t, ts, max(look1, look2), soft)
        sleep = ease((ts - 1.3) / 0.7)
        nod = 0.03 * math.sin(2 * math.pi * ts / 2.7) * (1 - sleep)
        head = (0.04 + nod + 0.12 * sleep + 0.01 * br_ * sleep, TILT * sleep, -0.05 * (1 - sleep) + 0.06 * sleep)
        slip = ease((ts - 1.5) / 0.6)
        hR = (lerp(0.11, 0.13, slip), lerp(-0.33, -0.35, slip), lerp(1.16, 1.07, slip) + 0.006 * br_)
        hL = (lerp(-0.1, -0.06, slip), lerp(-0.31, -0.33, slip), lerp(1.12, 1.06, slip) + 0.006 * br_)
        eyes = max(blink_curve(ts, 0.2, 0.55), blink_curve(ts, 0.85, 0.6), ease((ts - 1.45) / 0.35))
        J3["root"].location = (JX, JY, KROOTZ)
        pose(J3, armL=hL, armR=hR, legs=SIT, head=head, blink=eyes, smile=0.25 * (1 - sleep),
             talk=0.25 * sleep, breath=br_, poleL=(0.5, 0.3, -1), poleR=(0.5, 0.3, -1))
        bun.location = (JX + KS * (hR[0] - lerp(0.075, 0.06, slip)), JY + KS * (hR[1] - lerp(0.07, 0.085, slip)),
                        KROOTZ + KS * (hR[2] + lerp(0.02, -0.035, slip)))
        bun.rotation_euler = (lerp(0.0, 0.35, slip), lerp(0.0, -0.25, slip), lerp(-0.1, 0.15, slip))

    elif sec == 2:    # June 7 asleep after the beach, coast road, exit sign slides past
        look1 = win(ts, 1.0, 2.0, 0.2); look2 = win(ts, 3.6, 4.6, 0.2)
        dad_drive(t, ts, max(look1, look2), max(look1, look2) * 0.8)
        seat_child(J7, 0.36, booster=0.1)
        pose(J7, armL=(-0.08, -0.4, 1.1 + 0.006 * br_), armR=(0.1, -0.42, 1.1 + 0.006 * br_), legs=SIT,
             head=(0.25 + 0.01 * br_, 0.28, 0.08), blink=1.0, talk=0.2, breath=br_, poleL=(0.5, 0.3, -1), poleR=(0.5, 0.3, -1))

    elif sec == 3:    # June 10 asleep against the window; fireworks; Mom turns the radio down
        dad_drive(t, ts, win(ts, 2.2, 3.4, 0.2), win(ts, 2.4, 3.6, 0.3))
        seat_child(J10, 0.38)
        pose(J10, armL=(-0.04, -0.36, 1.07 + 0.006 * br_), armR=(0.12, -0.38, 1.07 + 0.006 * br_), legs=SIT,
             head=(0.12 + 0.01 * br_, 0.42, 0.06), blink=1.0, talk=0.15, breath=br_, poleL=(0.5, 0.3, -1), poleR=(0.5, 0.3, -1))
        fl_e, fl_col = 0.0, (1, 1, 1)
        for e, mname, tb, hx in FW:
            k = (ts - tb) / 1.1
            vis = 0 <= k <= 1
            for o in tree_of(e): o.hide_render = not vis
            if vis:
                r = 0.5 + 6.5 * (1 - (1 - k) ** 2); e.scale = (r, r, r)
                MEMIT[mname].default_value = 40.0 * (1 - k) ** 1.5
                if (1 - k) ** 2 * 900 > fl_e: fl_e = (1 - k) ** 2 * 900; fl_col = srgb(hx)
        fwl.energy = fl_e; fwl.color = fl_col
        reach = win(ts, 1.4, 4.1, 0.6)
        def ml(p): return ((p[0] - PX) / 0.8, (p[1] - 0.85) / 0.8, (p[2] - DROOTZ) / 0.8)
        rest = ml((PX - 0.15, 0.62, 0.62)); knob = ml((KNOB.location.x, KNOB.location.y - 0.02, KNOB.location.z + 0.075))
        pose(MOM, armL=lerpv(rest, knob, reach), armR=ml((PX + 0.12, 0.62, 0.62)), legs=SIT, head=(0.1, 0, 0.3 * reach),
             poleL=(0.4, 0.4, -1), poleR=(0.4, 0.3, -1))
        turn = 0.9 * ease((ts - 2.4) / 0.9)
        MOM["hdL"].rotation_quaternion = Quaternion((0, 0, 1), -turn * reach)
        KNOB.rotation_euler = (0, 0, -turn)

    elif sec == 4:    # June 13 fakes sleep, peeks at the mirror, shuts fast; Dad's eyes smile
        seat_child(J13, 0.36)
        peek = win(ts, 1.6, 2.55, 0.12)
        snap = ease((ts - 2.55) / 0.08)
        crinkle = ease((ts - 2.7) / 0.5)
        dad_drive(t, ts, win(ts, 1.2, 2.6, 0.2), 0.0, smile=0.4 * crinkle, crinkle=crinkle)
        open_r = 0.55 * peek * (1 - snap)
        pose(J13, armL=(-0.06, -0.4, 1.1), armR=(0.08, -0.4, 1.1), legs=SIT,
             head=(0.2 + 0.008 * br_ - 0.06 * peek * (1 - snap), 0.3, 0.05), blink=(1.0, 1.0 - open_r),
             gaze=(-0.025, 0.02), smile=0.35 * crinkle, breath=br_ * 0.8,
             poleL=(0.5, 0.3, -1), poleR=(0.5, 0.3, -1))
        bpy.context.view_layer.update()
        CI = CAR.matrix_world.inverted()
        mid = CI @ ((J13["hdL"].matrix_world.translation + J13["hdR"].matrix_world.translation) / 2)
        PHONE.location = mid + Vector((0, -0.03, 0.03)); PHONE.rotation_euler = (0.45, 0, 0)
        phl.energy = 0.5

    elif sec == 5:    # parked at home: door opens, Dad leans in and lifts June out (two-arm carry)
        DOOR.rotation_euler = (0, 0, -math.radians(88) * ease(ts / 0.8))
        STREET.location.y = 0.0
        CP5 = Vector(tuple(float(v) for v in os.environ.get("CP5", "-0.5,0.7,1.5").split(",")))
        CT5 = Vector(tuple(float(v) for v in os.environ.get("CT5", "0.5,1.95,0.85").split(",")))
        cam.location = CP5; cam.rotation_quaternion = (CT5 - CP5).to_track_quat('-Z', 'Y'); cam_d.lens = float(os.environ.get("LN5", "21"))
        H.location = (HOUSE_X, HOUSE_YW - 1.0, 0)
        domeo.data.energy = 5.0 * ease(ts / 0.4)
        PHONE.location = (0.04, 1.85, 0.52); PHONE.rotation_euler = (0, 0, 0.3)
        for o in J13BELT: o.hide_render = True
        lift = ease((ts - 2.5) / 1.5); out = ease((ts - 4.0) / 1.0)
        ks = J13["ks"]
        H0 = Vector((0.36, 2.18 - 0.14 * ks - 0.01, 0.53))
        H1 = Vector((0.46, 1.86, 0.92)); H2 = Vector((0.52, 1.86, 0.95))
        hipw = H0.lerp(H1, lift).lerp(H2, out)
        tip = -math.radians(45) * lift
        R = Euler((tip, 0, 0)).to_matrix()
        J13["root"].rotation_euler = (tip, 0, 0)
        J13["root"].location = hipw - R @ Vector((0, 0, 0.9 * ks))
        lg = ((-math.pi / 2 + 0.2 * lift, math.pi / 2 + 0.3 * lift), (-math.pi / 2 + 0.2 * lift, math.pi / 2 + 0.3 * lift))
        pose(J13, armL=(-0.06 + 0.02 * lift, -0.36, 1.1), armR=(0.1, -0.36, 1.08), legs=lg,
             head=(0.15 - 0.25 * lift, 0.3 * (1 - lift), 0.25 * lift), blink=1.0, smile=0.45 * ease((ts - 3.6) / 0.6),
             breath=br_ * 0.6, poleL=(0.5, 0.3, -1), poleR=(0.5, 0.3, -1))
        come = ease((ts - 0.5) / 1.0)
        lean = math.radians(lerp(0, 30, ease((ts - 0.9) / 0.9))) - math.radians(12) * lift
        DAD["root"].rotation_euler = (0, 0, -math.pi / 2)
        DAD["root"].location = (lerp(1.9, 1.1, come) + 0.05 * out, 1.68, -0.2)
        DAD["upper"].rotation_euler = (lean, 0, 0)
        bpy.context.view_layer.update()
        inv = DAD["upper"].matrix_world.inverted()
        backp = J13["back"].matrix_world.translation.copy(); kneep = J13["knee"].matrix_world.translation.copy()
        reach = ease((ts - 1.5) / 0.9)
        restL = Vector((-0.32, -0.15, -0.55)); restR = Vector((0.32, -0.15, -0.55))
        tL = restL.lerp(inv @ backp, reach); tR = restR.lerp(inv @ kneep, reach)
        pose(DAD, armL=tuple(tL), armR=tuple(tR), legs=((0, 0), (0, 0)), head=(0.25 - 0.2 * lift, 0, 0.0),
             smile=0.35 * lift, lid=0.6 * lift, breath=br_, space="upper", lean=lean,
             poleL=(0.2, 0.4, -1), poleR=(0.2, 0.4, -1))
        if MODE == "dry":
            bpy.context.view_layer.update()
            def hc(side): return DAD["hd" + side].matrix_world @ Vector((0, 0, -0.06))
            dh = DAD["hg"].matrix_world.translation; jh = J13["hg"].matrix_world.translation
            dr = DOOR.matrix_world @ Vector((0, 1.12, 0.5)); dh0 = DOOR.matrix_world @ Vector((0, 0, 0.5)); cw = cam.matrix_world.translation
            print("DOORDBG f%d hinge %s rear %s cam %s CARloc %s" % (f, tuple(round(v,2) for v in dh0), tuple(round(v,2) for v in dr), tuple(round(v,2) for v in cw), tuple(round(v,2) for v in CAR.location)))
            print("f%d reach %.2f lift %.2f backgap %.3f kneegap %.3f heads %.3f" % (
                f, reach, lift, (hc("L") - backp).length, (hc("R") - kneep).length, (dh - jh).length))

    else:             # s6/s7: June drives; her son asleep with the bunny; s7 pushes in to the mirror
        J35["root"].location = (DX, 0.85, DROOTZ + 0.02)
        lk = max(win(ts, 1.2, 2.0, 0.2), win(ts, 3.9, 4.8, 0.2)) if sec == 6 else win(ts, 0.8, 1.8, 0.25)
        soft = lk * 0.8
        blink = max(blink_curve(ts, 0.6, 0.16), blink_curve(ts, 2.9, 0.16))
        def jl(p): return ((p[0] - DX) / 0.8, (p[1] - 0.85) / 0.8, (p[2] - DROOTZ - 0.02) / 0.8)
        pose(J35, armL=jl((DX - 0.16, 0.36, 1.1)), armR=jl((DX + 0.16, 0.36, 1.1)), legs=SIT,
             head=(0.02 + 0.006 * math.sin(t * 1.3), 0, 0.01 * math.sin(t * 0.7)), blink=blink, lid=soft,
             gaze=(lerp(-0.022, 0.016, lk), lerp(0.004, -0.006, lk)), smile=0.2 * soft, breath=math.sin(2 * math.pi * t / 4.4),
             poleL=(0.6, 0.2, -1), poleR=(0.6, 0.2, -1))
        SON["root"].location = (JX, JY, KROOTZ)
        hR = (0.12, -0.34, 1.07 + 0.006 * br_); hL = (-0.06, -0.33, 1.06 + 0.006 * br_)
        pose(SON, armL=hL, armR=hR, legs=SIT, head=(0.17 + 0.01 * br_, TILT, 0.06), blink=1.0, talk=0.22,
             breath=br_, poleL=(0.5, 0.3, -1), poleR=(0.5, 0.3, -1))
        ks2 = SON["ks"]
        bun.location = (JX + ks2 * (hR[0] - 0.06), JY + ks2 * (hR[1] - 0.085), KROOTZ + ks2 * (hR[2] - 0.035))
        bun.rotation_euler = (0.35, -0.25, 0.15)
        eye_target = eyes_world(0.4, (DX, 0.85, DROOTZ + 0.02), 0.8)
        if sec == 7:   # slow push-in onto the mirror, ending close on her eyes
            k = ease(ts / 5.0)
            nrm = (CAMP - MIR).normalized()
            endp = MIR + nrm * 0.27
            cam.location = CAMP.lerp(endp, k)
            qend = (MIR - endp).to_track_quat('-Z', 'Y')
            cam.rotation_quaternion = CAM_Q0.slerp(qend, k)
    eyecam.rotation_euler = look(eyecam.location, eye_target + Vector((0, 0, 0.005)))
    if MODE != "eyes" and f in EYE_IMGS:
        imgn.image = EYE_IMGS[f]

EYE_IMGS = {}
ONEPASS = os.environ.get('ONEPASS','1')=='1'
if MODE in ("main", "debug", "mirror"):
    ed = os.path.join(HERE, "eyes")
    for f in range(START, END + 1):
        p = os.path.join(ed, "e_%04d.png" % f)
        if os.path.exists(p): EYE_IMGS[f] = bpy.data.images.load(p)
        else: print("WARNING: missing eye frame", f)

if 484 in EYE_IMGS:
    for _f in range(481, 601): EYE_IMGS[_f] = EYE_IMGS[484]   # s5: static mirror image, no mirror pass
def _h(scene, *a): apply_frame(scene.frame_current)
bpy.app.handlers.frame_change_pre.append(_h)

# ============================ render ============================
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.volume_bounces = 0; sc.cycles.transparent_max_bounces = 4
sc.cycles.seed = 8
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.render.image_settings.file_format = 'PNG'
if MODE == "eyes":
    sc.camera = eyecam; sc.cycles.samples = 6
    sc.render.resolution_x = 676; sc.render.resolution_y = 200
    outdir = os.path.join(HERE, "eyes"); pat = "e_%04d.png"
else:
    sc.camera = cam; sc.cycles.samples = SAMPLES
    sc.render.resolution_x = 540; sc.render.resolution_y = 960; sc.render.resolution_percentage = 100
    if MODE == "mirror":
        sc.render.use_border = True; sc.render.use_crop_to_border = True
        sc.render.border_min_x = 100 / 540; sc.render.border_max_x = 440 / 540
        sc.render.border_min_y = 1 - 260 / 960; sc.render.border_max_y = 1 - 120 / 960
    outdir = os.path.join(HERE, "frames") if MODE in ("main", "dry") else (os.path.join(HERE, "mir") if MODE == "mirror" else os.path.join(HERE, "out"))
    pat = "f_%04d.png" if MODE == "main" else ("m_%04d.png" if MODE == "mirror" else "debug_%04d.png")
os.makedirs(outdir, exist_ok=True)
for fr in range(START, END + 1):
    t0 = time.time()
    sc.frame_set(fr)
    if MODE == "dry": continue
    if MODE == "main" and ONEPASS and not (481 <= fr <= 600):
        # inline mirror-eyes render (same process, tiny frame), then load into mirror glass
        for o in MIRROR_OBJS: o.hide_render = True
        sc.camera = eyecam; sc.cycles.samples = 6
        sc.render.resolution_x = 676; sc.render.resolution_y = 200
        ep = os.path.join(HERE, "eyes", "e_%04d.png" % fr); os.makedirs(os.path.dirname(ep), exist_ok=True)
        sc.render.filepath = ep
        bpy.ops.render.render(write_still=True)
        for o in MIRROR_OBJS: o.hide_render = False
        if fr in EYE_IMGS: EYE_IMGS[fr].reload()
        else: EYE_IMGS[fr] = bpy.data.images.load(ep)
        imgn.image = EYE_IMGS[fr]
        sc.camera = cam; sc.cycles.samples = SAMPLES
        sc.render.resolution_x = 540; sc.render.resolution_y = 960
    if MODE == "eyes":
        for o in MIRROR_OBJS: o.hide_render = True
    sc.render.filepath = os.path.join(outdir, pat % fr)
    bpy.ops.render.render(write_still=True)
    print("FRAME %d %.1fs" % (fr, time.time() - t0), flush=True)
