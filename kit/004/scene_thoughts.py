import bpy, random, math, sys, os, json
import bmesh
from mathutils import Vector, Quaternion, Euler

# usage: python3 scene_thoughts.py -- OUTDIR f1,f2,... 0      (test frames)
#        python3 scene_thoughts.py -- OUTDIR START END       (range)
#        python3 scene_thoughts.py -- x 1 888 proj            (export headproj.json)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/tmp/t4", "1,2", "0"]
OUT = argv[0]
FRAMES = [int(x) for x in argv[1].split(",")] if "," in argv[1] else None
START, END = int(argv[1].split(",")[0]), int(argv[2])
PROJ_MODE = "proj" in sys.argv
SAMPLES = 6
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/home/claude/-maybeville-videos/kit/004"

random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FPS = 24
TOTAL = 37 * FPS
sc.render.fps = FPS
exec(open(os.path.join(HERE, "base.py")).read())
BEV_DEFAULT = 0.02
BEV_CAP = 0.035

# ---------- textured materials (noise / wood / tiles), world-space so shared meshes match ----------
def tmat(name, a, b, kind="noise", scale=6.0, rough=0.8, rough_var=0.25, emit=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*srgb(a), 1); ramp.color_ramp.elements[1].color = (*srgb(b), 1)
    if kind == "wood":
        tx = N.new("ShaderNodeTexWave"); tx.inputs["Scale"].default_value = scale
        tx.inputs["Distortion"].default_value = 6.0; tx.inputs["Detail"].default_value = 3.0
        L.new(geo.outputs["Position"], tx.inputs["Vector"]); L.new(tx.outputs["Fac"], ramp.inputs["Fac"])
    elif kind == "tile":
        tx = N.new("ShaderNodeTexBrick"); tx.inputs["Scale"].default_value = scale
        tx.offset = 0.0; tx.inputs["Mortar Size"].default_value = 0.02
        tx.inputs["Color1"].default_value = (*srgb(a), 1); tx.inputs["Color2"].default_value = (*srgb(a), 1)
        tx.inputs["Mortar"].default_value = (*srgb(b), 1)
        L.new(geo.outputs["Position"], tx.inputs["Vector"]); L.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        tx = N.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = scale; tx.inputs["Detail"].default_value = 6.0
        L.new(geo.outputs["Position"], tx.inputs["Vector"]); L.new(tx.outputs["Fac"], ramp.inputs["Fac"])
        ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.7
    if kind != "tile": L.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough - rough_var / 2
    rr.inputs["To Max"].default_value = rough + rough_var / 2
    L.new(tx.outputs["Fac"], rr.inputs["Value"]); L.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*srgb(a), 1); bsdf.inputs["Emission Strength"].default_value = emit
    MATS[name] = m
    return m

def arealight(name, loc, tgt, energy, size, col):
    L = bpy.data.lights.new(name, 'AREA'); L.size = size; L.color = col; L.energy = energy
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = look(loc, tgt)
    return L

def pointlight(name, loc, energy, col, r=0.1):
    L = bpy.data.lights.new(name, 'POINT'); L.energy = energy; L.color = col; L.shadow_soft_size = r
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc
    return L

def text3d(body, loc, rot, size, m, align='CENTER'):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object; t.data.body = body; t.data.align_x = align; t.data.size = size; t.data.extrude = 0.003
    t.data.materials.append(m)
    return t

LIGHTS = {}
RAIN = []      # (obj, x, y, z0, speed, zlo, zhi)
PASSING = []   # bus window buildings

def rain_field(cx, cy, w, d, zlo, zhi, n, seed):
    rnd = random.Random(seed); dm = mat("drop", "#cfe3ff", 0.1, 0.6)
    for i in range(n):
        x = cx + rnd.uniform(-w / 2, w / 2); y = cy + rnd.uniform(-d / 2, d / 2)
        o = cyl((x, y, zlo), 0.006, 0.28, dm, v=6)
        RAIN.append((o, x, y, rnd.uniform(0, 1), rnd.uniform(7, 9), zlo, zhi))

# ================= BEDROOM (x 0) =================
BX, BYY = 0.0, 0.0
def build_bedroom():
    wall = tmat("bwall", "#c9d6e8", "#b4c3d8", "noise", 3.0, 0.9)
    floor = tmat("bfloor", "#9a6b45", "#7a5233", "wood", 1.6, 0.6)
    box((BX, BYY, -0.05), (6, 6, 0.1), floor, bev=0.0)
    for k in range(-6, 7): box((BX + k * 0.45, BYY, 0.001), (0.012, 6, 0.004), mat("plank", "#5e3e27", 0.7), bev=0.0)
    box((BX, BYY + 2.6, 1.6), (6, 0.2, 3.2), wall, bev=0.0)          # back wall
    box((BX - 2.6, BYY, 1.6), (0.2, 6, 3.2), wall, bev=0.0)          # left wall
    box((BX + 2.6, BYY, 1.6), (0.2, 6, 3.2), wall, bev=0.0)          # right wall
    box((BX, BYY, 3.2), (6, 6, 0.1), mat("ceil", "#e8e4dc", 0.9), bev=0.0)
    box((BX, BYY + 2.48, 0.08), (5.0, 0.06, 0.16), mat("skirt", "#f2efe8", 0.6), bev=0.005)
    # window above bed (hole faked: frame + glass + outside backdrop)
    wx = BX + 0.75
    box((wx, BYY + 2.62, 1.95), (1.5, 0.22, 1.25), mat("winout", "#7f9bb8", 0.9, 1.2), bev=0.0)
    LIGHTS["winout_m"] = MATS["winout"]
    fr = mat("winframe", "#f4f1ea", 0.5)
    for dz in (-0.66, 0.66): box((wx, BYY + 2.5, 1.95 + dz), (1.62, 0.12, 0.08), fr)
    for dx in (-0.78, 0.0, 0.78): box((wx + dx, BYY + 2.5, 1.95), (0.07, 0.12, 1.36), fr)
    box((wx, BYY + 2.45, 1.28), (1.8, 0.24, 0.06), fr)                # sill
    cur = tmat("curtain", "#e8a25a", "#d48a44", "noise", 9, 0.95)
    for dx in (-1.05, 1.05): box((wx + dx, BYY + 2.4, 1.95), (0.32, 0.08, 1.7), cur, bev=0.03)
    box((wx, BYY + 2.38, 2.85), (2.6, 0.04, 0.04), mat("rod", "#3a3a3a", 0.4))
    rain_field(wx, BYY + 2.9, 1.5, 0.3, 1.2, 2.7, 40, 3)
    # bed against back wall
    bedw = tmat("bedwood", "#b98556", "#94653c", "wood", 2.2, 0.55)
    box((BX + 0.6, BYY + 2.44, 0.75), (1.5, 0.12, 1.1), bedw, bev=0.02)    # headboard
    box((BX + 0.6, BYY + 1.32, 0.28), (1.5, 2.2, 0.3), bedw, bev=0.02)     # frame
    box((BX + 0.6, BYY + 1.32, 0.55), (1.4, 2.1, 0.24), mat("mattress", "#f3f1ec", 0.9), bev=0.04)
    box((BX + 0.6, BYY + 2.12, 0.74), (1.0, 0.42, 0.16), mat("pillow", "#ffffff", 0.9), bev=0.06, segs=3)
    duvet = tmat("duvet", "#6f8fd0", "#5a78b8", "noise", 5, 0.95)
    D = box((BX + 0.6, BYY + 0.92, 0.72), (1.48, 1.5, 0.12), duvet, bev=0.05, segs=3)
    LIGHTS["duvet"] = D
    # nightstand + lamp
    box((BX - 0.55, BYY + 2.2, 0.32), (0.55, 0.5, 0.64), bedw, bev=0.02)
    cyl((BX - 0.55, BYY + 2.2, 0.72), 0.06, 0.16, mat("lampbase", "#2f3640", 0.4))
    cyl((BX - 0.55, BYY + 2.2, 0.92), 0.16, 0.24, mat("shade", "#ffe2a8", 0.6, 0.0), v=16)
    LIGHTS["shade_m"] = MATS["shade"]
    LIGHTS["lamp"] = pointlight("lamp", (BX - 0.55, BYY + 2.0, 0.95), 0, (1.0, 0.72, 0.42), 0.12)
    # desk + chair + books + poster
    box((BX - 1.9, BYY + 0.2, 0.75), (1.1, 0.6, 0.06), bedw, bev=0.01)
    for dx in (-0.5, 0.5):
        for dy in (-0.25, 0.25): box((BX - 1.9 + dx, BYY + 0.2 + dy, 0.37), (0.05, 0.05, 0.74), bedw, bev=0.0)
    cols = ["#c0504d", "#4f8fb3", "#e8b04a", "#5aa07a", "#8d6cc4"]
    for i in range(5): box((BX - 2.3 + i * 0.07, BYY + 0.3, 0.9), (0.06, 0.22, 0.26), mat("book%d" % i, cols[i], 0.7), bev=0.005)
    box((BX - 1.6, BYY + 0.15, 0.79), (0.32, 0.24, 0.02), mat("nb", "#f4f1ea", 0.8), bev=0.0)
    box((BX - 2.48, BYY - 0.6, 1.9), (0.02, 0.7, 0.95), mat("poster", "#ff7a6a", 0.8), bev=0.0)
    box((BX - 2.47, BYY - 0.6, 1.95), (0.02, 0.45, 0.45), mat("poster2", "#ffd84a", 0.8), bev=0.0)
    box((BX - 2.48, BYY + 1.3, 2.0), (0.02, 0.5, 0.65), mat("poster3", "#5aa0c8", 0.8), bev=0.0)
    # rug
    box((BX + 0.4, BYY - 0.6, 0.006), (2.0, 1.3, 0.012), tmat("rug", "#d9c6ec", "#b8a2d0", "noise", 14, 1.0), bev=0.0)
    # door on back wall, left side; hinge at x=-2.3; hallway light behind
    hall = mat("hall", "#ffcf8a", 0.9, 0.0)
    LIGHTS["hall_m"] = hall
    box((BX - 1.75, BYY + 2.75, 1.05), (1.0, 0.1, 2.1), hall, bev=0.0)
    LIGHTS["hall"] = arealight("halllight", (BX - 1.75, BYY + 3.1, 1.9), (BX - 1.6, BYY + 1.2, 1.0), 0, 1.0, (1.0, 0.75, 0.45))
    df = mat("doorframe", "#f4f1ea", 0.6)
    box((BX - 1.75, BYY + 2.5, 2.14), (1.1, 0.14, 0.1), df); box((BX - 2.27, BYY + 2.5, 1.05), (0.07, 0.14, 2.1), df)
    box((BX - 1.23, BYY + 2.5, 1.05), (0.07, 0.14, 2.1), df)
    hinge = empty("doorhinge", (BX - 2.22, BYY + 2.5, 0.0))
    box((0.47, 0, 1.03), (0.94, 0.06, 2.05), tmat("door", "#e9e4da", "#d8d2c6", "noise", 6, 0.6), hinge, bev=0.01)
    sph((0.82, -0.06, 1.0), 0.035, mat("knob", "#c9a96b", 0.3, metal=1.0), hinge)
    LIGHTS["hinge"] = hinge
    # morning sun patch light + cool night fill
    LIGHTS["bsun"] = arealight("bsun", (BX + 0.75, BYY + 3.4, 2.3), (BX + 0.4, BYY + 0.6, 0.6), 0, 1.4, (1.0, 0.85, 0.65))
    LIGHTS["bfill"] = arealight("bfill", (BX + 0.6, BYY - 2.2, 2.9), (BX + 0.6, BYY + 1.4, 0.8), 0, 2.5, (1.0, 0.95, 0.9))
    LIGHTS["bnight"] = arealight("bnight", (BX + 0.75, BYY + 2.3, 2.0), (BX + 0.6, BYY + 1.0, 0.7), 0, 1.2, (0.45, 0.6, 1.0))
build_bedroom()

# ================= BUS (x 100) =================
UX = 100.0
def build_bus():
    floor = tmat("busfloor", "#4a4f57", "#3b3f46", "noise", 30, 0.7)
    box((UX, 0, -0.05), (3.8, 12, 0.1), floor, bev=0.0)
    box((UX, 0, 0.002), (0.6, 12, 0.004), mat("busstrip", "#e0b33a", 0.6), bev=0.0)
    wallm = mat("buswall", "#d9dde2", 0.5); lower = mat("buslow", "#5b6b7d", 0.6)
    for s in (-1, 1):
        box((UX + s * 1.9, 0, 0.45), (0.12, 12, 0.9), lower, bev=0.0)
        box((UX + s * 1.9, 0, 2.55), (0.12, 12, 0.5), wallm, bev=0.0)
        for k in range(-6, 7):
            box((UX + s * 1.88, k * 1.0, 1.6), (0.14, 0.09, 1.5), mat("pillar", "#2b2f36", 0.5), bev=0.0)
        box((UX + s * 1.95, 0, 1.6), (0.02, 12, 1.5), mat("glass", "#9fb4c8", 0.05, metal=0.0), bev=0.0).visible_camera = False
    box((UX, 0, 2.85), (3.8, 12, 0.1), mat("busceil", "#eceff2", 0.6), bev=0.0)
    lightm = mat("busled", "#fff6e0", 0.4, 6.0)
    for s in (-1, 1): box((UX + s * 0.9, 0, 2.78), (0.12, 11, 0.04), lightm, bev=0.0)
    seat = tmat("seatfab", "#2f6fb3", "#1f4f8a", "noise", 40, 0.95)
    frame = mat("seatframe", "#9aa3ab", 0.3, metal=0.8)
    yellow = mat("pole", "#f2c230", 0.3, metal=0.3)
    for row in range(-4, 5):
        y = row * 1.25
        for x in (-1.25, -0.25, 1.25):
            if row == -1 and x < 0: continue
            box((UX + x, y, 0.33), (0.86, 0.62, 0.14), seat, bev=0.04)          # cushion
            box((UX + x, y + 0.33, 0.85), (0.86, 0.12, 1.05), seat, bev=0.04)    # back
            box((UX + x, y + 0.36, 1.4), (0.8, 0.06, 0.06), frame)               # grab rail
            box((UX + x, y, 0.13), (0.1, 0.4, 0.26), frame, bev=0.0)
        cyl((UX + 0.42, y + 0.45, 1.4), 0.03, 2.8, yellow, v=10)
    box((UX + 0.6, 0, 2.3), (0.03, 11, 0.03), yellow, bev=0.0)
    # outside: wet grey city sliding past (bus drives toward -y)
    rnd = random.Random(8)
    cols = ["#6b7a8c", "#7d8a99", "#5d6a7a", "#8a8f9a", "#6f7f86"]
    for sd in (-1, 1):
        for i in range(14):
            h = rnd.uniform(3, 9); w = rnd.uniform(2.5, 5)
            o = box((UX + sd * (6.5 + rnd.uniform(0, 3)), 0, h / 2 - 1), (2.5, w, h), mat("bld%d" % (i % 5), cols[i % 5], 0.9, 0.35), bev=0.0)
            PASSING.append((o, rnd.uniform(-24, 24)))
            for k in range(int(h // 1.4)):
                if rnd.random() < 0.6:
                    c = box((o.location.x - sd * 1.27, 0, 0.6 + k * 1.4), (0.04, 0.6, 0.7), mat("bwin", "#ffd9a0", 0.5, 1.5), bev=0.0)
                    PASSING.append((c, None, o, rnd.uniform(-w / 2 + 0.4, w / 2 - 0.4)))
        box((UX + sd * 12, 0, 4), (0.2, 60, 14), mat("fogwall", "#8796a8", 0.9, 0.9), bev=0.0)
    LIGHTS["busfill"] = arealight("busfill", (UX + 0.3, -2.0, 2.7), (UX - 0.7, 0.2, 1.2), 0, 2.0, (1.0, 0.95, 0.88))
    rain_field(UX - 2.6, 0, 1.0, 10, 0.6, 3.0, 70, 5)
    # rain streaks running down the inside of both side windows
    rnd2 = random.Random(21); gm = mat("glassdrop", "#b8cfe8", 0.05, 0.7)
    for sd in (-1, 1):
        for i in range(120):
            y = rnd2.uniform(-5.5, 5.5); ln = rnd2.uniform(0.06, 0.28)
            o = cyl((UX + sd * 1.925, y, 1.6), rnd2.uniform(0.003, 0.007), ln, gm, v=6)
            RAIN.append((o, UX + sd * 1.925, y, rnd2.uniform(0, 1), rnd2.uniform(0.25, 0.7), 0.85, 2.4))
build_bus()

# ================= CLASSROOM (x 200) =================
CX = 200.0
DESKS = [(x, y) for y in (-1.3, 0.3, 1.9) for x in (-2.4, -0.8, 0.8, 2.4)]
LEAD_DESK = (0.8, 0.3)
def build_class():
    floor = tmat("clfloor", "#c8b89a", "#b3a283", "tile", 2.0, 0.6)
    box((CX, 0, -0.05), (9, 10, 0.1), floor, bev=0.0)
    wall = tmat("clwall", "#efe2c4", "#e0d0ae", "noise", 3, 0.9)
    box((CX, -4.1, 1.7), (9, 0.2, 3.4), wall, bev=0.0)
    box((CX - 4.4, 0, 1.7), (0.2, 10, 3.4), wall, bev=0.0)
    box((CX + 4.4, 0, 1.7), (0.2, 10, 3.4), wall, bev=0.0)
    box((CX, 4.4, 1.7), (9, 0.2, 3.4), wall, bev=0.0)
    box((CX, 0, 3.4), (9, 10, 0.1), mat("clceil", "#f4f1ea", 0.9), bev=0.0)
    box((CX, -3.98, 1.75), (4.6, 0.05, 1.5), tmat("board", "#2f4f3f", "#29463a", "noise", 4, 0.9), bev=0.0)
    box((CX, -3.95, 0.98), (4.7, 0.12, 0.06), mat("tray", "#9a6b45", 0.6), bev=0.0)
    chalk = mat("chalk", "#f4f1ea", 0.9, 0.3)
    text3d("HOMEWORK DUE TODAY", (CX - 0.2, -3.94, 2.1), (math.radians(90), 0, math.pi), 0.24, chalk)
    text3d("p. 47  #1-12", (CX - 0.4, -3.94, 1.6), (math.radians(90), 0, math.pi), 0.2, chalk)
    box((CX + 3.0, -3.95, 2.6), (0.5, 0.05, 0.5), mat("clockf", "#ffffff", 0.5), bev=0.0)
    # windows on right wall (daylight)
    for y in (-2.2, 0.2, 2.6):
        box((CX + 4.31, y, 1.9), (0.04, 1.8, 1.4), mat("clwin", "#cfe6ff", 0.5, 2.2), bev=0.0)
        for dz in (-0.72, 0.72): box((CX + 4.28, y, 1.9 + dz), (0.06, 1.9, 0.07), mat("wtrim", "#f4f1ea", 0.6))
    LIGHTS["clsun"] = arealight("clsun", (CX + 3.9, 0.2, 2.4), (CX + 0.0, 0.0, 0.8), 0, 4.0, (1.0, 0.93, 0.8))
    LIGHTS["clfill"] = arealight("clfill", (CX, 0.0, 3.3), (CX, 0.0, 0.0), 0, 6.0, (1.0, 0.97, 0.92))
    wood = tmat("deskwood", "#c99a63", "#a77a48", "wood", 3, 0.5)
    metal = mat("deskleg", "#4a525c", 0.4, metal=0.6)
    for (x, y) in DESKS:
        box((CX + x, y, 1.0), (1.05, 0.62, 0.05), wood, bev=0.01)
        for dx in (-0.45, 0.45): box((CX + x + dx, y, 0.5), (0.04, 0.5, 1.0), metal, bev=0.0)
        box((CX + x, y + 0.62, 0.55), (0.6, 0.5, 0.05), wood, bev=0.01)          # chair seat
        box((CX + x, y + 0.88, 0.85), (0.6, 0.04, 0.5), wood, bev=0.01)          # chair back
        for dx in (-0.26, 0.26): box((CX + x + dx, y + 0.62, 0.27), (0.03, 0.4, 0.54), metal, bev=0.0)
        box((CX + x - 0.15, y - 0.05, 1.04), (0.3, 0.22, 0.03), mat("paper", "#fbfaf6", 0.9), bev=0.0, rot=(0, 0, random.uniform(-0.3, 0.3)))
    box((CX + 2.4, -3.0, 0.5), (1.6, 0.8, 1.0), wood, bev=0.02)               # teacher desk
    box((CX + 2.0, -3.0, 1.06), (0.3, 0.22, 0.12), mat("apple", "#d33a2c", 0.5), bev=0.04)
    for i in range(6): box((CX - 4.28, -2.5 + i * 0.6, 2.1), (0.02, 0.45, 0.6), mat("art%d" % (i % 3), ["#ffd84a", "#ff8f6a", "#7fc6e8"][i % 3], 0.8), bev=0.0)
build_class()

# ================= SUPERMARKET (x 300) =================
MX = 300.0
def build_market():
    box((MX, 0, -0.05), (8, 22, 0.1), tmat("mfloor", "#e9e7e1", "#c9c6bf", "tile", 1.2, 0.25, 0.1), bev=0.0)
    box((MX, 0, 3.6), (8, 22, 0.1), mat("mceil", "#e4e6e8", 0.8), bev=0.0)
    for s in (-1, 1): box((MX + s * 3.9, 0, 1.8), (0.2, 22, 3.6), mat("mwall", "#dfe7e4", 0.8), bev=0.0)
    box((MX, -10.9, 1.8), (8, 0.2, 3.6), mat("mwall", "#dfe7e4", 0.8), bev=0.0)
    box((MX, -10.75, 2.9), (3, 0.06, 0.5), mat("signred", "#d8342c", 0.5, 2.0), bev=0.0)
    lm = mat("mled", "#ffffff", 0.4, 7.0)
    for y in range(-9, 10, 3): box((MX, y, 3.52), (0.25, 2.2, 0.05), lm, bev=0.0)
    shelf = mat("shelf", "#e9ecef", 0.4, metal=0.3)
    cols = ["#d8342c", "#f2c230", "#2f6fb3", "#4caf6a", "#f08a2a", "#8d6cc4", "#ffffff", "#e85a8a", "#3fb3c8"]
    pm = [mat("prod%d" % i, c, 0.45) for i, c in enumerate(cols)]
    rnd = random.Random(12)
    for s in (-1, 1):
        x0 = MX + s * 1.75
        box((x0 + s * 0.45, 0, 1.15), (0.08, 18, 2.3), shelf, bev=0.0)
        for lv, z in enumerate((0.12, 0.62, 1.12, 1.62, 2.12)):
            box((x0, 0, z), (0.95, 18, 0.05), shelf, bev=0.0)
            box((x0 - s * 0.47, 0, z + 0.05), (0.02, 18, 0.07), mat("pricetag", "#f7f3ea", 0.5), bev=0.0)
            y = -8.8
            while y < 8.8:
                w = rnd.choice((0.22, 0.28, 0.34)); h = rnd.choice((0.26, 0.32, 0.38))
                box((x0 - s * 0.05, y + w / 2, z + 0.025 + h / 2), (0.6, w - 0.02, h), rnd.choice(pm), bev=0.008)
                y += w
        # aisle end sign
        box((MX + s * 1.75, -9.3, 2.75), (0.9, 0.05, 0.35), mat("aislesign", "#2f6fb3", 0.5, 1.2), bev=0.0)
    LIGHTS["mfill"] = arealight("mfill", (MX, 0, 3.4), (MX, 0, 0), 0, 8.0, (1.0, 0.98, 0.95))
build_market()

# ================= characters =================
def add_hair(C, kind, hexc):
    hm = mat(C["name"] + "h", hexc, 0.7); hp = C["head"]
    if kind == "pony":
        box((0, 0.3, 0.05), (0.2, 0.14, 0.18), hm, hp, bev=0.05)
        P = empty(C["name"] + "pony", (0, 0.34, 0.06), hp); C["pony"] = P
        box((0, 0.1, -0.2), (0.17, 0.17, 0.46), hm, P, bev=0.07, segs=3)
        box((0, 0.0, 0.0), (0.18, 0.05, 0.06), mat("tie", "#ff5a7a", 0.5), P, bev=0.02)
    elif kind == "long":
        box((0, 0.24, -0.15), (0.58, 0.12, 0.7), hm, hp, bev=0.04)
        for ex in (-0.29, 0.29): box((ex, 0.05, -0.12), (0.06, 0.42, 0.62), hm, hp, bev=0.02)
    elif kind == "sides":
        for ex in (-0.285, 0.285): box((ex, 0.02, -0.05), (0.06, 0.46, 0.42), hm, hp, bev=0.02)
        box((-0.12, -0.255, 0.2), (0.3, 0.06, 0.13), hm, hp, bev=0.02, rot=(0, 0.25, 0))
    elif kind == "bun":
        sph((0, 0.12, 0.42), 0.15, hm, hp)
    elif kind == "beard":
        box((0, -0.26, -0.17), (0.4, 0.04, 0.16), hm, hp, bev=0.02)
        box((0, -0.265, -0.07), (0.24, 0.03, 0.05), hm, hp, bev=0.01)

def add_glasses(C):
    g = mat("glasses", "#1d1d22", 0.3); hp = C["head"]
    for ex in (-0.1, 0.1):
        box((ex, -0.275, 0.04), (0.17, 0.012, 0.025), g, hp, bev=0.0)
        box((ex, -0.275, -0.05), (0.17, 0.012, 0.02), g, hp, bev=0.0)
    box((0, -0.275, 0.04), (0.06, 0.012, 0.02), g, hp, bev=0.0)

def add_hood(C, hexc):
    m = mat(C["name"] + "s", hexc); r = C["root"]
    box((0, 0.2, 1.6), (0.5, 0.16, 0.2), m, r, bev=0.05)
    for dx in (-0.08, 0.08): box((dx, -0.19, 1.38), (0.02, 0.02, 0.22), mat("string", "#f4f1ea", 0.8), r, bev=0.0)
    box((0, -0.185, 1.05), (0.4, 0.02, 0.18), m, r, bev=0.01)   # kangaroo pocket

def set_shoes(C, hexc):
    m = mat(C["name"] + "shoe", hexc, 0.5)
    for side in "LR":
        for o in C["kn" + side].children:
            if o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name == "shoe":
                o.material_slots[0].material = m
                o.scale = (1.1, 1.12, 1.25)

LEAD = make_char("lead", "#f2c230", "#3a4a6a", "#4a2a18")
add_hair(LEAD, "pony", "#4a2a18"); add_hair(LEAD, "sides", "#4a2a18"); add_hood(LEAD, "#f2c230"); set_shoes(LEAD, "#f4f1ea")
LP = empty("leadpivot"); LEAD["root"].parent = LP; LEAD["root"].location = (0, 0, -0.9)
LP.rotation_mode = 'XYZ'
MOM = make_char("mom", "#7fb6a4", "#2a2f3a", "#6b3a22"); add_hair(MOM, "long", "#6b3a22")
STR = make_char("str", "#6b6f78", "#2a2a2a", "#9a9a9a"); add_hair(STR, "beard", "#9a9a9a"); set_shoes(STR, "#ff7a1a")
TEA = make_char("tea", "#c0504d", "#3a3a3a", "#2b1a10"); add_hair(TEA, "bun", "#2b1a10"); add_glasses(TEA)
for C in (MOM, STR, TEA): C["root"].scale = (1.07, 1.07, 1.07)
shirts = ["#5aa07a", "#8d6cc4", "#e8b04a", "#4f8fb3", "#e85a8a", "#3fb3c8", "#c0504d", "#7a8a5a", "#d9a07c", "#f4f1ea", "#2f6fb3"]
hairs = ["#2b1a10", "#6b4a2b", "#c9a36b", "#1b1b1b", "#8a3a1a"]
STU = []
for i in range(11):
    C = make_char("s%d" % i, shirts[i], ["#2d3550", "#3a3a3a", "#4a5a3a"][i % 3], hairs[i % 5], style="quiff" if i % 3 == 0 else "short")
    if i % 4 == 1: add_hair(C, "long", hairs[i % 5])
    STU.append(C)
SHOP = STU[9]; CLERK = STU[10]
add_hair(SHOP, "bun", hairs[4])
apron = mat("mapron", "#2f6f4f", 0.8)
box((0, -0.19, 1.05), (0.5, 0.03, 0.62), apron, CLERK["root"], bev=0.01)
ALL = {"lead": LEAD, "mom": MOM, "str": STR, "tea": TEA}
for i, C in enumerate(STU): ALL["s%d" % i] = C

# props
def prop_basket(parent):
    p = empty("basket", (0, 0, 0), parent, quat=True)
    m = mat("basketred", "#d8342c", 0.5)
    objs = [box((0, 0, -0.18), (0.42, 0.3, 0.2), m, p, bev=0.02),
            box((0, 0, 0.0), (0.03, 0.03, 0.2), m, p, bev=0.0),
            box((0.1, 0.03, -0.1), (0.12, 0.1, 0.12), MATS["prod1"], p, bev=0.01),
            box((-0.08, -0.04, -0.1), (0.1, 0.16, 0.1), MATS["prod3"], p, bev=0.01)]
    return p, objs
basket, basket_objs = prop_basket(LEAD["hdR"])
pizza = empty("pizzabox", (0, 0, 0), SHOP["hdR"], quat=True)
pizza_objs = [box((0, 0, 0), (0.5, 0.5, 0.06), mat("pizzab", "#c4302b", 0.6), pizza, bev=0.01),
              box((0, 0, 0.032), (0.32, 0.32, 0.005), mat("pizzalabel", "#ffd84a", 0.6), pizza, bev=0.0)]

# ================= world / camera =================
bpy.ops.object.light_add(type='SUN'); sunobj = bpy.context.object; sun = sunobj.data; sun.angle = math.radians(3)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam

ALLLIGHTS = [v for k, v in LIGHTS.items() if isinstance(v, bpy.types.Light)]
def lights_off():
    for L in ALLLIGHTS: L.energy = 0
    sun.energy = 0

def park(C, loc):
    C["root"].location = loc; C["root"].rotation_euler = (0, 0, 0); pose(C)

SITLEGS = ((-math.pi / 2, math.pi / 2), (-math.pi / 2, math.pi / 2))
SITLEGS_BED = ((-math.pi / 2, 0.0), (-math.pi / 2, 0.0))
LEAD_SHOES = [o for side in 'LR' for o in LEAD['kn' + side].children if o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name == 'leadshoe']
def bed_cover(z):
    D = LIGHTS['duvet']; D.location = (BX + 0.6, BYY + 0.85, z); D.scale = (1, 1.0, 2.6)
    for o in LEAD_SHOES: o.hide_render = True

def sit(C, x, y, seat, rz=0.0):
    C["root"].location = (x, y, seat - 0.77 * C["root"].scale[2]); C["root"].rotation_euler = (0, 0, rz)

def lead_at(x, y, z, rx=0.0, rz=0.0):
    LP.location = (x, y, z); LP.rotation_euler = (rx, 0, rz)

def facing(frm, to):   # root z-rotation so a character at frm faces point to (chars face -y at rz=0)
    d = Vector(to) - Vector(frm)
    return math.atan2(d.x, -d.y)

def turn_to(C, base_rz, frm, to, k):
    return lerp(base_rz, facing(frm, to), k)

def apply_frame(f):
    t = (f - 1) / FPS
    lights_off()
    for C in ALL.values():
        if C is not LEAD: park(C, (60 + random.random(), -60, 0))
    LEAD["root"].location = (0, 0, -0.9); LEAD["root"].rotation_euler = (0, 0, 0); pose(LEAD)
    LEAD["head"].location = (0, 0, 1.94)
    lead_at(60, -70, 0.9)
    LIGHTS["hinge"].rotation_euler = (0, 0, 0)
    LIGHTS["duvet"].scale = (1, 1, 1)
    for o in LEAD_SHOES: o.hide_render = False
    for k in ("winout_m", "shade_m", "hall_m"):
        b = LIGHTS[k].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = 0
    show(basket_objs, False); show(pizza_objs, False)
    lens = 35; fstop = 2.8
    bg.inputs[1].default_value = 0.4

    if t < 1.6:   # ---------- HOOK: whole class turned around staring at you ----------
        tt = t
        sec_class(t, mode="stare", k_turn=1.0)
        lx, ly = CX + LEAD_DESK[0], LEAD_DESK[1] + 0.62
        k = ease(tt / 1.6)
        cl = (CX + 0.0 + 0.1 * k, ly - lerp(1.55, 1.2, k), 1.78)
        camtgt = (lx, ly - 0.05, 1.78); lens = lerp(30, 42, k); fstop = 2.0
    elif t < 5.0:   # ---------- S1 bedroom, morning: you wake up ----------
        tt = t - 1.6
        bedroom_light("morning")
        up = ease((tt - 0.4) / 0.9)            # already sitting up in bed; eyes open, stretch, look up
        lead_at(BX + 0.6, BYY + 1.75, 0.74, rx=-0.1)
        LEAD["root"].location = (0, 0, -0.9)
        stretch = ease((tt - 1.2) / 0.5) - ease((tt - 2.6) / 0.5)
        pose(LEAD, legs=SITLEGS_BED, blink=1.0 if tt < 0.6 else blink_at(t, 2.2, 0.3),
             armL=lerpv((-0.4, -0.3, 0.75), (-0.5, 0.0, 2.25), stretch), armR=lerpv((0.4, -0.3, 0.75), (0.5, 0.0, 2.25), stretch),
             poleL=(1, 0, -1), poleR=(1, 0, -1),
             head=(lerp(0.3, -0.05, up), 0, 0.25 * ease((tt - 2.8) / 0.5)), talk=0.6 * stretch, smile=-0.1, brows=(0.15, -0.15))
        bed_cover(0.9)
        cl = (BX + lerp(2.0, 1.85, tt / 3.4), BYY + lerp(-0.2, 0.05, tt / 3.4), 1.75)
        camtgt = (BX + 0.6, BYY + 1.6, 1.55); lens = lerp(28, 31, tt / 3.4)
    elif t < 10.0:  # ---------- S2 bus: you judge his shoes ----------
        tt = t - 5.0
        bus_set(t)
        lead_at(UX - 1.25, 0.0, 0.40 + 0.13)
        LEAD["root"].location = (0, 0, -0.9)
        glance = ease((tt - 0.6) / 0.4) - ease((tt - 2.4) / 0.4)
        busted = ease((tt - 2.6) / 0.3)
        pose(LEAD, legs=SITLEGS, armL=(-0.3, -0.45, 0.68), armR=(0.3, -0.45, 0.68), poleL=(1, 0, -1), poleR=(1, 0, -1),
             head=(0.55 * glance + 0.05 * busted, 0, -0.5 * glance - 0.25 * busted), blink=blink_at(t, 2.7),
             brows=(0.3 * busted, -0.3 * busted), smile=lerp(0.3 * glance, -0.4, busted))
        sit(STR, UX - 0.25, 0.0, 0.40)
        hears = ease((tt - 1.9) / 0.35)
        down = ease((tt - 3.2) / 0.5)
        pose(STR, legs=SITLEGS, armL=(-0.3, -0.45, 0.68), armR=(0.3, -0.45, 0.68), poleL=(1, 0, -1), poleR=(1, 0, -1),
             head=(0.62 * down, 0, 0.55 * hears * (1 - down)), blink=blink_at(t, 3.3, 1.0),
             brows=(-0.25 * hears, 0.25 * hears), smile=-0.5 * hears)
        # passengers further back
        sit(STU[4], UX + 1.25, 2.5, 0.40); pose(STU[4], legs=SITLEGS, head=(0.25, 0, 0), blink=blink_at(t, 3.0, 0.4))
        sit(STU[7], UX - 0.25, 2.5, 0.40); pose(STU[7], legs=SITLEGS, head=(0, 0, 0.2), blink=blink_at(t, 2.6, 1.4))
        sway = 0.02 * math.sin(t * 1.7)
        if tt < 1.0:          # cutaway: rain streaking down the window, city lights sliding past
            cl = (UX + 0.5, -2.3, 1.6); camtgt = (UX + 1.95, -0.5, 1.5); lens = 30; fstop = 2.8
            BUS_INSERT[0] = True
        elif 1.0 <= tt < 2.3:   # insert shot: the orange shoes
            cl = (UX + 0.15, -2.1, 0.5); camtgt = (UX - 0.3, -0.45, 0.22); lens = 32; fstop = 2.8
            cam.data.dof.use_dof = True
            BUS_INSERT[0] = True
        else:
            BUS_INSERT[0] = False
        if not BUS_INSERT[0]: cl = (UX - 0.75 + sway, -1.85, lerp(0.85, 0.8, tt / 5))
        if not BUS_INSERT[0]: camtgt = (UX - 0.75, -0.1, lerp(1.2, 1.3, tt / 5)); lens = lerp(17, 18, tt / 5); fstop = 4
    elif t < 15.0:  # ---------- S3 classroom: teacher hears you ----------
        tt = t - 10.0
        sec_class(t, mode="story", tt=tt)
        lx, ly = CX + LEAD_DESK[0], LEAD_DESK[1] + 0.62
        k = ease(tt / 5)
        cl = (lx + 0.75, ly + 1.75 - 0.3 * k, 2.6)
        camtgt = (CX + lerp(0.1, 0.45, k), -2.4, 1.5); lens = lerp(26, 30, k); fstop = 4
    elif t < 20.0:  # ---------- S4 supermarket: PIZZA ----------
        tt = t - 15.0
        market_set(tt, t)
        if tt < 1.6:
            k = ease(tt / 1.6)
            y = LP.location.y
            cl = (MX + 0.4 * math.sin(tt * 0.5), y - 0.5, lerp(9.5, 7.5, k)); camtgt = (MX, y - 0.3, 0.0); lens = 22; fstop = 8
        else:
            y = LP.location.y
            cl = (MX + 0.25, y - 2.4, 1.55); camtgt = (MX - 0.1, y + 0.2, 1.65); lens = 30; fstop = 3.2
    elif t < 25.0:  # ---------- S5 bedroom night: knees up, try not to think ----------
        tt = t - 20.0
        bedroom_light("night")
        lead_night(t, 0.0)
        k = ease(tt / 5)
        cl = (BX + lerp(1.0, 0.85, k), BYY - lerp(1.4, 0.6, k), lerp(1.6, 1.45, k))
        camtgt = (BX + 0.8, BYY + 1.8, 1.5); lens = 32
    elif t < 30.0:  # ---------- S6 mom at the door, close-up ----------
        tt = t - 25.0
        bedroom_light("night")
        door = ease((tt - 0.1) / 0.9)
        LIGHTS["hinge"].rotation_euler = (0, 0, math.radians(-100 * door))
        LIGHTS["hall"].energy = 200 * door
        b = LIGHTS["hall_m"].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = 6.0 * door
        LIGHTS["hall_m"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*srgb("#ffcf8a"), 1)
        lead_night(t, ease((tt - 0.8) / 0.5))
        MOM["root"].location = (BX - 1.75, BYY + lerp(2.95, 2.0, ease((tt - 0.4) / 1.0)), 0.0)
        MOM["root"].rotation_euler = (0, 0, math.radians(20))
        pose(MOM, armL=(-0.45, -0.25, 1.05), blink=blink_at(t, 3.1), brows=(0.25, -0.25), smile=0.1,
             head=(0.1, 0, -0.25))
        if tt < 2.4:
            cl = (BX + 0.9, BYY - 2.2, 1.6); camtgt = (BX - 0.45, BYY + 2.0, 1.25); lens = 19
        else:
            k = ease((tt - 2.4) / 2.6)
            cl = (BX + 0.95, BYY + lerp(0.2, 0.45, k), 1.95); camtgt = (BX + 0.85, BYY + 1.85, 1.9); lens = lerp(32, 38, k); fstop = 2.0
    else:           # ---------- S7 mom sits with you ----------
        tt = t - 30.0
        bedroom_light("night")
        LIGHTS["hinge"].rotation_euler = (0, 0, math.radians(-100))
        LIGHTS["hall"].energy = 120
        b = LIGHTS["hall_m"].node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = 2.5
        LIGHTS["hall_m"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*srgb("#ffcf8a"), 1)
        lean = ease((tt - 1.6) / 1.0)
        lead_night(t, 1.0, lean=lean)
        sit_bed(MOM, BX + 0.25, t, tt)
        k = ease(tt / 7)
        ang = lerp(-0.35, 0.2, k)
        cx_, cy_ = BX + 0.55, BYY + 1.85
        r = lerp(2.35, 2.05, k)
        cl = (cx_ + r * math.sin(ang), cy_ - r * math.cos(ang), 1.75); camtgt = (cx_, cy_, 1.6); lens = 30; fstop = 2.4
    dz = cam_dz(t)
    cl = (cl[0], cl[1], cl[2] + dz); camtgt = (camtgt[0], camtgt[1], camtgt[2] + dz)
    cam.location = cl; cam.rotation_euler = look(cl, camtgt); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(camtgt) - Vector(cl)).length
    cam.data.dof.aperture_fstop = fstop
    for (o, x, y, ph, sp, zlo, zhi) in RAIN:
        h = zhi - zlo; o.location = (x, y, zhi - ((ph * h + sp * t) % h))

# keep heads below the caption band: lift camera + target together per shot
DZ = [(1.6, 5.0, 0.55), (5.0, 10.0, 0.5), (16.6, 20.0, 0.55), (20.0, 25.0, 0.65), (25.0, 27.4, 1.0), (30.0, 37.0, 0.65)]
BUS_INSERT = [False]
def cam_dz(t):
    if BUS_INSERT[0] and 5.0 <= t < 10.0: return 0.0
    for a, b, d in DZ:
        if a <= t < b: return d
    return 0.0

def bedroom_light(mode):
    if mode == "morning":
        sun.energy = 0
        LIGHTS["bsun"].energy = 900; LIGHTS["bfill"].energy = 160
        bg.inputs[0].default_value = (1.0, 0.85, 0.7, 1); bg.inputs[1].default_value = 0.5
        b = LIGHTS["winout_m"].node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*srgb("#ffd9a8"), 1); b.inputs["Emission Strength"].default_value = 3.0
    else:
        LIGHTS["bnight"].energy = 140; LIGHTS["lamp"].energy = 60; LIGHTS["bfill"].energy = 45
        bg.inputs[0].default_value = (0.1, 0.13, 0.3, 1); bg.inputs[1].default_value = 0.4
        b = LIGHTS["winout_m"].node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*srgb("#30406a"), 1); b.inputs["Emission Strength"].default_value = 1.2
        s = LIGHTS["shade_m"].node_tree.nodes["Principled BSDF"]
        s.inputs["Emission Color"].default_value = (*srgb("#ffd59a"), 1); s.inputs["Emission Strength"].default_value = 4.0
    LIGHTS["duvet"].location = (BX + 0.6, BYY + 0.92, 0.72)

def lead_night(t, look_door, lean=0.0):
    # sitting against the headboard, knees up, arms around the knees
    lead_at(BX + 0.85, BYY + 1.95, 0.8 + 0.13, rx=0.12, rz=0.0)
    LEAD["root"].location = (0, 0, -0.9)
    LIGHTS["duvet"].location = (BX + 0.6, BYY + 0.55, 0.66)
    for o in LEAD_SHOES: o.hide_render = True
    head = (lerp(0.35, 0.05, look_door), lean * 0.32, lerp(0.0, 0.55, look_door) * (1 - lean))
    pose(LEAD, legs=((-2.25, 2.2), (-2.25, 2.2)), armL=(-0.2, -0.62, 1.12), armR=(0.2, -0.62, 1.12),
         poleL=(1, -0.2, -1), poleR=(1, -0.2, -1), head=head, blink=blink_at(t, 3.6, 0.8) if lean < 0.5 else 1.0,
         brows=(0.3, -0.3), smile=lerp(-0.25, 0.15, lean))

def sit_bed(C, x, t, tt):
    walk = ease(tt / 1.1)
    if walk < 1.0:
        C["root"].location = (lerp(BX - 1.4, x, walk), lerp(BYY + 1.6, BYY + 1.95, walk), 0.0)
        C["root"].rotation_euler = (0, 0, lerp(math.radians(-70), 0, walk))
        lg, sw, bb = gait(t, 1.2)
        pose(C, legs=lg, blink=blink_at(t, 3.0), smile=0.2)
        return
    s = ease((tt - 1.1) / 0.5)
    C["root"].location = (x, BYY + 1.95, lerp(0.0, 0.8 - 0.77 * 1.07 + 0.02, s))
    C["root"].rotation_euler = (0, 0, 0)
    hug = ease((tt - 1.5) / 0.9)
    pose(C, legs=((-math.pi / 2 * s, math.pi / 2 * s), (-math.pi / 2 * s, math.pi / 2 * s)),
         armR=lerpv((0.46, 0.02, 0.8), (1.02, 0.26, 1.42), hug), poleR=(0.2, 1.0, 0.2),
         armL=(-0.3, -0.35, 0.95), blink=blink_at(t, 3.4, 0.2) if hug < 0.5 else 1.0 * (0.6 < (tt % 4.0) < 0.7) + 0.0,
         head=(0.12 * hug, -0.22 * hug, 0.35 * hug), smile=0.35 * hug, brows=(0.15, -0.15))

def sec_class(t, mode, tt=0.0, k_turn=1.0):
    LIGHTS["clsun"].energy = 900; LIGHTS["clfill"].energy = 260
    bg.inputs[0].default_value = (0.8, 0.9, 1.0, 1); bg.inputs[1].default_value = 0.6
    lx, ly = CX + LEAD_DESK[0], LEAD_DESK[1] + 0.62
    lead_at(lx, ly, 0.55 + 0.13)
    LEAD["root"].location = (0, 0, -0.9)
    others = [d for d in DESKS if d != LEAD_DESK]
    if mode == "stare":
        pose(LEAD, legs=SITLEGS, armL=(-0.25, -0.5, 0.95), armR=(0.25, -0.5, 0.95), poleL=(1, 0, -1), poleR=(1, 0, -1),
             brows=(0.45, -0.45), blink=0.0, smile=-0.5, talk=0.35, head=(0.05, 0, 0))
    else:
        sink = ease((tt - 2.3) / 0.6)
        LP.location.z -= 0.06 * sink
        pose(LEAD, legs=SITLEGS, armL=(-0.25, -0.5, 0.95), armR=(0.25, -0.5, 0.95), poleL=(1, 0, -1), poleR=(1, 0, -1),
             brows=(0.35 * sink, -0.35 * sink), blink=blink_at(t, 2.5), smile=-0.4 * sink, head=(0.25 * sink, 0, 0))
    for i, (x, y) in enumerate(others):
        C = STU[i]
        sx, sy = CX + x, y + 0.62
        if mode == "stare":
            k = k_turn
        else:
            k = ease((tt - 2.4 - 0.12 * (i % 4)) / 0.45) if y <= LEAD_DESK[1] + 0.01 else ease((tt - 2.6 - 0.1 * i) / 0.5) * 0.6
        rz = facing((sx, sy), (lx, ly)) if k > 0 else 0.0
        if y <= LEAD_DESK[1] + 0.01:
            rz_body = lerp(0.0, rz * 0.55, k); hz = lerp(0.0, rz * 0.45, k)
        else:
            rz_body = 0.0; hz = max(-1.2, min(1.2, lerp(0.0, rz, k)))
        sit(C, sx, sy, 0.55, rz_body)
        pose(C, legs=SITLEGS, armL=(-0.25, -0.5, 0.95), armR=(0.25, -0.5, 0.95), poleL=(1, 0, -1), poleR=(1, 0, -1),
             head=(0.05 if k > 0.5 else 0.2 * ((i * 7) % 3 == 0), 0, hz), blink=blink_at(t, 2.6 + 0.3 * (i % 4), i * 0.37),
             brows=(-0.2 * k, 0.2 * k) if i % 2 else (0.2 * k, -0.2 * k), smile=0.35 * k if i % 3 == 0 else -0.1 * k)
    # teacher
    tx, ty = CX + 0.1, -3.1
    if mode == "stare":
        TEA["root"].location = (tx, ty, 0); TEA["root"].rotation_euler = (0, 0, facing((tx, ty), (lx, ly)))
        pose(TEA, brows=(-0.3, 0.3), blink=0.0, head=(0.08, 0, 0), armR=(0.3, -0.5, 1.1), poleR=(1, 0, -1))
    else:
        turn = ease((tt - 1.4) / 0.6)
        TEA["root"].location = (tx, ty, 0)
        TEA["root"].rotation_euler = (0, 0, lerp(math.pi, facing((tx, ty), (lx, ly)), turn))
        write = (1 - turn) * 0.05 * math.sin(tt * 18)
        hand = ease((tt - 2.9) / 0.5)
        armR = lerpv((0.25 + write, -0.55, 1.75), (0.3, -0.62, 1.3), turn) if hand < 0.01 else lerpv((0.3, -0.62, 1.3), (0.22, -0.7, 1.3), hand)
        pose(TEA, armR=armR, poleR=(1, 0, -1), blink=blink_at(t, 3.0, 0.5), brows=(-0.3 * turn, 0.3 * turn),
             smile=-0.2 * turn, head=(0.05, 0, 0), talk=talk_at(tt, 3.3, 4.2))

def bus_set(t):
    sun.energy = 0
    LIGHTS["busfill"].energy = 220
    bg.inputs[0].default_value = (0.55, 0.62, 0.72, 1); bg.inputs[1].default_value = 0.8
    for item in PASSING:
        if item[1] is not None:
            o, y0 = item
            y = ((y0 + 9.0 * t) + 24) % 48 - 24
            o.location.y = y
    for item in PASSING:
        if item[1] is None:
            c, _, parent, dy = item
            c.location.y = parent.location.y + dy

def market_set(tt, t):
    LIGHTS["mfill"].energy = 650
    bg.inputs[0].default_value = (0.9, 0.92, 0.95, 1); bg.inputs[1].default_value = 0.5
    stop = ease((tt - 2.6) / 0.6)
    y = lerp(2.0, -0.2, ease(min(tt, 3.2) / 3.2))
    lead_at(MX - 0.2, y, 0.9)
    LEAD["root"].location = (0, 0, -0.9)
    lg, sw, bb = gait(t, 1.3)
    walking = tt < 3.0
    if not walking: lg = ((0, 0), (0, 0))
    qw = pose(LEAD, legs=lg, armL=(-0.46, -0.14 * math.sin(t * 8.2) * walking, 0.8), armR=(0.42, -0.08, 0.92),
              blink=blink_at(t, 2.4, 0.2), head=(lerp(0.0, -0.08, stop), 0, 0.12 * math.sin(tt * 1.3) * (1 - stop)),
              brows=(-0.3 * stop, 0.3 * stop) if tt > 3.0 else (0.1, -0.1), smile=0.5 * stop if tt > 3.0 else 0.0)
    LEAD["head"].location = (0, 0, 1.94 + (bb if walking else 0))
    show(basket_objs, True); attach(basket, qw["R"], (0.0, 0.0, -0.05), Quaternion())
    # shopper at the freezer side turns around holding a pizza
    hear = ease((tt - 3.3) / 0.4)
    sx, sy = MX + 0.8, y + 1.9
    SHOP["root"].location = (sx, sy, 0); SHOP["root"].rotation_euler = (0, 0, lerp(math.radians(90), facing((sx, sy), (MX - 0.2, y)), hear))
    q = pose(SHOP, armR=lerpv((0.3, -0.45, 1.2), (0.3, -0.65, 1.25), hear), poleR=(1, 0, -1), blink=blink_at(t, 2.9, 0.4),
             brows=(-0.2 * hear, 0.2 * hear), smile=0.6 * hear, head=(0.05, 0, 0))
    show(pizza_objs, True); attach(pizza, q["R"], (0.0, -0.2, 0.05), Quaternion((0, 0, 1), 0) @ Quaternion((1, 0, 0), math.pi / 2))
    # clerk stocking shelf further back, turns head
    cx_, cy_ = MX - 0.95, y + 3.6
    CLERK["root"].location = (cx_, cy_, 0); CLERK["root"].rotation_euler = (0, 0, math.radians(-90))
    hear2 = ease((tt - 3.6) / 0.4)
    pose(CLERK, armL=(-0.35, -0.5, 1.4), poleL=(1, 0, -1), head=(0, 0, lerp(0, -1.0, hear2)), blink=blink_at(t, 3.2, 1.1),
         brows=(0.2 * hear2, -0.2 * hear2), smile=0.4 * hear2)

def _h(scene, *a):
    apply_frame(scene.frame_current)
bpy.app.handlers.frame_change_pre.append(_h)
apply_frame(1)
cam.data.dof.use_dof = True
sc.render.resolution_x = 540; sc.render.resolution_y = 960

if PROJ_MODE:
    from bpy_extras.object_utils import world_to_camera_view
    pj = os.path.join(HERE, "headproj.json")
    P = json.load(open(pj)) if os.path.exists(pj) else [None] * TOTAL
    if len(P) < TOTAL: P += [None] * (TOTAL - len(P))
    for f in range(START, END + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        row = {}
        for k in ("lead", "mom", "str", "tea"):
            w = ALL[k]["head"].matrix_world @ Vector((0, 0, 0.5))
            v = world_to_camera_view(sc, cam, w)
            row[k] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 3)]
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
