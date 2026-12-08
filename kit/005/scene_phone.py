# Video 005: "What if every phone check aged you 1 year?"  Blender (bpy), MIX look.
# Usage: python3 scene_phone.py -- OUTDIR f1,f2,...  0      (test frames)
#        python3 scene_phone.py -- OUTDIR START END          (frame range, 1-based)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "common.py")).read())

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/home/claude/v5/t", "1", "0"]
OUT = argv[0]
FRAMES = [int(x) for x in argv[1].split(",")] if "," in argv[1] or argv[2] == "0" else None
START, END = int(argv[1].split(",")[0]), int(argv[2])
RES = (270, 480) if os.environ.get('Q') else (450, 800)
TOTAL = 35 * FPS
random.seed(5)

def glass(name, col, alpha, rough=0.1):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(col), 1); b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value = rough
    MATS[name] = m; return m

def flat(name, hexcol, rough=0.85):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexcol), 1); b.inputs["Roughness"].default_value = rough
    MATS[name] = m; return m

def emat(name, col, strength):
    return mat(name, col, 0.5, strength)

def set_emit(m, v):
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v

def set_basecol(m, hexcol):
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeMix":
            n.inputs[6].default_value = (*srgb(hexcol), 1)

def lerp_hex(a, b, k):
    k = max(0, min(1, k))
    ca = [int(a[i:i+2], 16) for i in (1, 3, 5)]; cb = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * k) for x, y in zip(ca, cb))

def mlights(name, loc, energy, color=(1, 1, 1), size=1.0, kind='POINT'):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'POINT': l.shadow_soft_size = size
    else: l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    return o, l

lampm = mat('lamp', '#2f3640', 0.5); leaf = mat('leaf', '#7fae4f', 0.9)
# ---------------------------------------------------------------- BUS (origin) ------
BUS = (0.0, 0.0)
floor_m = flat("busfloor", "#4a4d55", 0.8); wall_m = flat("buswall", "#d9d4c4", 0.8)
seat_m = mat("seatvinyl", "#2f7f8f", 0.6); seat2_m = mat("seatvinyl2", "#d98b2a", 0.6)
rail_m = mat("rail", "#c9ced4", 0.3); ceil_m = flat("ceil", "#eceae2", 0.8)
panel_m = emat("busled", "#ffffff", 2.2); win_m = glass("buswin", "#9fb4c4", 0.28)
box((0, 0.5, -0.05), (2.5, 8.0, 0.1), floor_m)
for s in (-1, 1):
    box((s * 1.25, 0.5, 0.55), (0.1, 8.0, 1.1), wall_m)                     # lower wall
    box((s * 1.25, 0.5, 2.05), (0.1, 8.0, 0.3), wall_m)                     # upper wall
    box((s * 1.24, 0.5, 1.5), (0.04, 8.0, 0.9), win_m)                      # window glass
    for yy in range(-3, 5):                                                 # window frames
        box((s * 1.23, yy + 0.5, 1.5), (0.08, 0.07, 0.95), rail_m)
box((0, 0.5, 2.25), (2.6, 8.0, 0.1), ceil_m)
box((0, 4.55, 1.2), (2.5, 0.1, 2.4), wall_m)                                # front wall
box((0, -3.55, 1.2), (2.5, 0.1, 2.4), wall_m)                               # back wall
box((-0.5, -3.5, 1.4), (0.8, 0.04, 0.9), win_m)                              # rear window
box((0, 0.5, 2.0), (0.05, 8.0, 0.05), rail_m)                               # ceiling rail
for yy in (-2.5, -0.5, 1.5, 3.5):
    box((0, yy, 2.18), (0.55, 0.9, 0.04), panel_m)
SEATS = []
for s in (-1, 1):
    for yy in (-2.4, -1.1, 0.2, 1.5, 2.8):
        if s == -1 and yy == 1.5: continue
        sm = seat_m if (yy < 0) else seat2_m
        box((s * 0.85, yy, 0.45), (0.8, 0.78, 0.1), sm)
        box((s * 0.85, yy - 0.37, 0.88), (0.8, 0.1, 0.82), sm)
        box((s * 0.85, yy, 0.2), (0.7, 0.6, 0.4), mat("seatbase", "#3b3d44", 0.7))
        box((s * 0.45, yy, 0.62), (0.04, 0.7, 0.5), rail_m)                  # aisle grab bar
        SEATS.append((s * 0.85, yy))
box((0, 4.5, 0.15), (0.3, 0.05, 0.3), mat("busstop", "#c0392b", 0.5))
# backdrop outside windows: cold grey-blue haze plane + rain streaks
back_m = emat("backdrop", "#8fa3b8", 0.9)
box((-4.0, 0.5, 2.0), (0.2, 14, 7), back_m); box((4.0, 0.5, 2.0), (0.2, 14, 7), back_m)
RAIN_BUS = []
streak_m = emat("streak", "#e9f2ff", 2.0)
for i in range(46):
    s = -1 if i % 2 == 0 else 1
    y0 = random.uniform(-3.2, 4.2); z0 = random.uniform(1.05, 1.95); sp = random.uniform(0.35, 0.9)
    o = box((s * 1.20, y0, z0), (0.012, 0.012, random.uniform(0.12, 0.3)), streak_m)
    RAIN_BUS.append((o, s * 1.20, y0, z0, sp))

SETOBJ = {}
SETOBJ['bus'] = set(sc.collection.objects)
# -------------------------------------------------------------- LAUNDROMAT (x=60) ---
LX = 60.0
lf = flat("lauf", "#cfd3cf", 0.5); lw = flat("lauw", "#a9c4b8", 0.8); dry = mat("dryer", "#e8e8ea", 0.35)
dgl = glass("dryglass", "#a8c5dc", 0.25, 0.05); dark = mat("drydark", "#14151a", 0.6)
tube_m = emat("tube", "#f4fff4", 3.0)
box((LX, 0, -0.05), (8, 8, 0.1), lf)
for ix in range(-4, 4):
    for iy in range(-4, 4):
        if (ix + iy) % 2 == 0: box((LX + ix + 0.5, iy + 0.5, 0.002), (1, 1, 0.01), mat("tile", "#9aa39c", 0.5))
box((LX, 1.2, 1.5), (8, 0.1, 3.0), lw)                                       # back wall
box((LX - 4, -1.2, 1.5), (0.1, 9, 3.0), lw); box((LX + 4, -1.2, 1.5), (0.1, 9, 3.0), lw)
box((LX, -1.2, 3.05), (8, 9, 0.1), ceil_m)
box((LX, -5.7, 1.5), (8, 0.1, 3.0), lw)
DRY = []
for i in range(6):
    dx = LX - 2.5 + i; DZ = 0.75
    box((dx, 0.55, 0.37), (0.92, 0.7, 0.75), mat("dped", "#9aa0a8", 0.5))
    box((dx, 0.78, DZ + 0.5), (0.92, 0.24, 1.0), mat('dback', '#3a3d44', 0.6)); box((dx, 0.55, DZ + 1.02), (0.92, 0.7, 0.06), dry)
    for sxx in (-0.45, 0.45): box((dx + sxx, 0.55, DZ + 0.5), (0.04, 0.7, 1.0), dry)
    box((dx, 0.18, DZ + 1.12), (0.7, 0.05, 0.14), mat("dpanel", "#2a3a52", 0.4))
    box((dx - 0.31, 0.19, DZ + 0.5), (0.3, 0.04, 1.0), dry); box((dx + 0.31, 0.19, DZ + 0.5), (0.3, 0.04, 1.0), dry)
    box((dx, 0.19, DZ + 0.18), (0.34, 0.04, 0.36), dry); box((dx, 0.19, DZ + 0.89), (0.34, 0.04, 0.22), dry)
    box((dx, 0.17, DZ + 0.55), (0.36, 0.03, 0.36), glass("dglass" + str(i), "#b6d0e4", 0.22, 0.04))
    drum = box((dx, 0.62, DZ + 0.55), (0.36, 0.36, 0.36), dark)
    cloth = box((dx, 0.4, DZ + 0.55), (0.16, 0.14, 0.16), mat("cloth" + str(i), random.choice(["#d9534f", "#5b8dd9", "#f0c040", "#6fbf73"]), 0.8))
    DRY.append((dx, cloth)); DRUMS = globals().get('DRUMS', []) + [drum]
for dx in (LX - 3.0, LX + 3.0):
    box((dx, -3.0, 0.45), (0.6, 2.6, 0.1), mat("lbench", "#7b5a3c", 0.7))
box((LX - 3.9, -3, 1.6), (0.05, 2.0, 0.9), mat("poster", "#e5a53b", 0.7))
TUBES = []
for iy in (-2.8, -0.6):
    for ix in (-1.8, 1.8):
        TUBES.append(box((LX + ix, iy, 2.98), (1.3, 0.18, 0.05), tube_m))
mlights("laulight", (LX, -1.2, 2.7), 700, (0.88, 1.0, 0.9), 0.6)
mlights("laufill", (LX, -4.2, 1.6), 140, (0.9, 1.0, 0.95), 0.8)
REFDRY = DRY[2]   # dryer used for the reflection shot

SETOBJ['laundry'] = set(sc.collection.objects) - SETOBJ['bus']
# --------------------------------------------------------------- PLATFORM (x=120) ---
PLX = 120.0
pf = flat("platform", "#8e9094", 0.9); yl = mat("yellowline", "#f2c230", 0.6)
rail2 = mat("trackrail", "#555a60", 0.4); ballast = flat("ballast", "#62605c", 0.95)
box((PLX - 0.8, 0, -0.1), (5.0, 60, 0.6), pf); box((PLX - 0.8 + 2.4, 0, 0.2), (0.25, 60, 0.02), yl)
box((PLX + 3.0, 0, -0.3), (5.0, 60, 0.2), ballast)
for r in (PLX + 2.2, PLX + 3.7): box((r, 0, -0.18), (0.12, 60, 0.12), rail2)
for yy in range(-28, 29, 2): box((PLX + 3.0, yy, -0.2), (2.2, 0.25, 0.08), mat("sleeper", "#4a3b2d", 0.9))
box((PLX - 3.3, 0, 1.2), (0.2, 60, 2.6), flat("pwall", "#5f6f7a", 0.9))          # back wall
for yy in (-12, -4, 4, 12):                                                      # lamps
    box((PLX - 2.7, yy, 2.6), (0.1, 0.1, 2.4), lampm); box((PLX - 2.4, yy, 3.8), (0.5, 0.4, 0.12), lampm)
    box((PLX - 2.4, yy, 3.7), (0.35, 0.3, 0.06), emat("pl", "#fff1c9", 6.0))
    mlights("plamp", (PLX - 2.4, yy, 3.5), 140, (1.0, 0.85, 0.6), 0.4)
box((PLX - 2.9, -1.5, 0.75), (0.3, 2.2, 0.08), mat("pbench", "#7b5a3c", 0.7))
box((PLX - 3.1, -1.5, 1.1), (0.08, 2.2, 0.55), mat("pbench", "#7b5a3c", 0.7))
box((PLX - 2.6, 7, 1.9), (0.1, 1.8, 1.1), mat("sign", "#1f3b57", 0.6))
TRAIN = []
tcol = mat("train", "#c9ced6", 0.4); tstripe = mat("tstripe", "#d1493f", 0.5)
twin = emat("twin", "#ffeab5", 2.2); tdoor = mat("tdoor", "#8a929c", 0.5)
for c in range(4):
    cy = -9.0 + c * 8.4
    body = empty("car" + str(c), (PLX + 5.2, cy, 0))
    box((0, 0, 1.7), (2.8, 8.0, 3.0), tcol, body)
    box((-1.42, 0, 1.1), (0.05, 8.0, 0.35), tstripe, body)
    for k in range(5):
        box((-1.42, -3.1 + k * 1.55, 2.3), (0.05, 1.0, 0.8), twin, body)
    for k in (-1, 1):
        box((-1.43, k * 2.4, 1.5), (0.06, 1.0, 2.1), tdoor, body)
    TRAIN.append(body)
RAINP = []
fogm = glass("fogplane", "#d3d9e0", 0.30, 1.0)
for fy in (5.0, 11.0, 18.0, 27.0):
    box((PLX, fy, 4.0), (16, 0.05, 10), fogm)

SETOBJ['platform'] = set(sc.collection.objects) - SETOBJ['bus'] - SETOBJ['laundry']
BEFORE_PORCH = set(sc.collection.objects)
# ------------------------------------------------------------------ PORCH (x=180) --
PX = 180.0
hw = flat("housewall", "#7d8f9b", 0.85); wood2 = mat("pwood", "#7a5232", 0.75); roof_m = mat("proof", "#3b3236", 0.8)
dmat = mat("pdoor", "#a63d33", 0.6); trim2 = mat("ptrim", "#e8e1d2", 0.7)
lampg = emat("porchlamp", "#ffd37a", 14.0)
box((PX - 2.45, 0.15, 2.0), (3.1, 0.3, 4.0), hw); box((PX + 2.15, 0.15, 2.0), (3.7, 0.3, 4.0), hw)
box((PX - 0.3, 0.15, 3.2), (1.2, 0.3, 1.6), hw)
box((PX, -1.3, 0.15), (5.2, 2.6, 0.3), wood2)                                     # porch floor
for k in range(3): box((PX, -2.9 - k * 0.45, 0.3 - (k + 1) * 0.1), (2.0, 0.45, 0.1), wood2)
box((PX - 0.3, -1.2, 3.9), (5.4, 3.4, 0.2), roof_m)                              # porch roof
for sx in (-2.5, 2.1):
    box((PX + sx, -2.6, 2.0), (0.2, 0.2, 3.7), trim2)
    box((PX + sx, -2.6, 0.55), (0.3, 0.3, 0.5), trim2)
for k in range(8):                                                                # railing balusters
    for sx in (-2.0, 1.6):
        pass
box((PX - 2.45, -1.5, 0.95), (0.1, 2.3, 0.1), trim2); box((PX + 2.05, -1.5, 0.95), (0.1, 2.3, 0.1), trim2)
for k in range(6):
    box((PX - 2.45, -2.4 + k * 0.45, 0.6), (0.06, 0.06, 0.7), trim2); box((PX + 2.05, -2.4 + k * 0.45, 0.6), (0.06, 0.06, 0.7), trim2)
box((PX - 0.95, 0.05, 1.35), (0.1, 0.12, 2.2), trim2); box((PX + 0.35, 0.05, 1.35), (0.1, 0.12, 2.2), trim2); box((PX - 0.3, 0.05, 2.5), (1.4, 0.12, 0.1), trim2)
hinge = empty("hinge", (PX - 0.9, -0.05, 0.3))
box((0.6, 0, 1.0), (1.0, 0.1, 2.1), dmat, hinge)
box((0.95, -0.08, 1.0), (0.1, 0.06, 0.1), mat("knob", "#e8c15a", 0.3), hinge)
box((PX - 0.3, 0.1, 0.32), (1.0, 0.08, 0.06), mat("mat", "#4a3c30", 0.9))
box((PX + 0.9, -0.05, 2.3), (0.3, 0.12, 0.34), lampg)                            # porch lamp
lamp_obj, lamp_l = mlights("porchlight", (PX + 0.9, -0.6, 2.2), 420, (1.0, 0.72, 0.38), 0.3)
mlights("porchfill", (PX - 1.0, -3.0, 1.8), 90, (0.55, 0.65, 0.9), 0.8)
box((PX + 1.7, -1.9, 0.5), (0.4, 0.4, 0.4), mat("pot2", "#8a5a3b", 0.7)); ico((PX + 1.7, -1.9, 0.9), 0.35, leaf)
# hallway behind the door
box((PX - 0.3, 1.6, 0.0), (3.0, 3.0, 0.1), flat("hallfloor", "#8b6a4a", 0.7))
box((PX - 0.3, 3.1, 1.3), (3.0, 0.1, 2.6), flat("hallwall", "#e5d3a6", 0.8))
box((PX + 1.2, 1.6, 1.3), (0.1, 3.0, 2.6), flat("hallwall2", "#e5d3a6", 0.8))
box((PX - 1.8, 1.6, 1.3), (0.1, 3.0, 2.6), flat("hallwall3", "#e5d3a6", 0.8))
box((PX - 0.3, 1.6, 2.65), (3.0, 3.0, 0.1), ceil_m)
mlights("hallight", (PX - 0.3, 1.5, 2.4), 260, (1.0, 0.82, 0.55), 0.5)
# wall phone with a cut cord (on the right hall wall, facing -x)
wp = (PX + 1.14, 1.9, 1.5)
box(wp, (0.1, 0.34, 0.48), mat("wphone", "#c9a96a", 0.5))
box((wp[0] - 0.08, wp[1], wp[2] + 0.04), (0.08, 0.2, 0.22), mat("wpdial", "#2a2a2a", 0.5))
hs = box((wp[0] - 0.1, wp[1] - 0.2, wp[2] + 0.1), (0.1, 0.1, 0.34), mat("wphand", "#c9a96a", 0.5), rot=(0, 0, 0))
box((wp[0] - 0.11, wp[1] - 0.2, wp[2] - 0.12), (0.025, 0.025, 0.2), mat("cord", "#2a2a2a", 0.8))    # severed cord dangling
box((wp[0] - 0.11, wp[1] + 0.05, wp[2] - 0.38), (0.025, 0.025, 0.3), mat("cord", "#2a2a2a", 0.8))
RAIN_PORCH = []
for i in range(40):
    x0 = PX + random.uniform(-3.5, 3.5); y0 = random.uniform(-5.5, -1.2); z0 = random.uniform(0, 4.5); sp = random.uniform(2.6, 3.6)
    o = box((x0, y0, z0), (0.008, 0.008, 0.18), emat("prain", "#c7d8f5", 0.9))
    RAIN_PORCH.append((o, x0, y0, z0, sp))
ground = box((PX, -8, -0.25), (30, 14, 0.4), flat("pground", "#2b3038", 0.9))

SETOBJ['porch'] = set(sc.collection.objects) - BEFORE_PORCH
# ---------------------------------------------------------------- characters ------
def wrinkle_set(C, hp):
    ws = []
    wm = mat("wrinkle", "#a2694a", 0.8)
    def w(loc, size, level):
        o = box(loc, size, wm, hp); o.hide_render = True; ws.append((o, level))
    w((0, -0.262, 0.15), (0.32, 0.01, 0.014), 1); w((0, -0.262, 0.2), (0.26, 0.01, 0.014), 2)
    w((-0.14, -0.262, -0.07), (0.02, 0.01, 0.12), 2); w((0.14, -0.262, -0.07), (0.02, 0.01, 0.12), 2)
    w((-0.12, -0.262, -0.02), (0.1, 0.01, 0.014), 3); w((0.12, -0.262, -0.02), (0.1, 0.01, 0.014), 3)
    w((-0.11, -0.262, -0.1), (0.05, 0.01, 0.02), 4); w((0.11, -0.262, -0.1), (0.05, 0.01, 0.02), 4)
    return ws

def make_juno():
    C = make_char("juno", "#f08a24", "#2d3550", "#1c1410")
    hp = C["head"]; hm = mat("junoh", "#1c1410")
    for sx in (-1, 1):
        box((sx * 0.3, 0.05, -0.2), (0.1, 0.18, 0.75), hm, hp)                   # braids
    box((0, 0.24, -0.45), (0.6, 0.35, 0.34), mat("junos", "#f08a24"), C["root"]).location = (0, 0.22, 1.55)  # hood
    C["streak"] = box((0.12, -0.272, 0.25), (0.07, 0.02, 0.09), mat("gray", "#d9d9d9", 0.6), hp); C["streak"].hide_render = True
    C["wr"] = wrinkle_set(C, hp)
    C["hm"] = hm
    return C

def apply_age(C, age):
    g = (age - 20) / 55.0
    set_basecol(C["hm"], lerp_hex("#1c1410", "#d6d6d6", g))
    C["streak"].hide_render = not (16.5 <= age < 40)
    lvl = 0 if age < 28 else 1 if age < 38 else 2 if age < 50 else 3 if age < 66 else 4
    for o, need in C["wr"]: o.hide_render = lvl < need
    C["root"].scale = (1, 1, 1 if age < 55 else 0.96 if age < 70 else 0.92)

JUNO = make_juno()
GRAN = make_char("gran", "#a05a85", "#4a4440", "#3a2f2c", tall_hair=False)
box((0, 0.02, 0.38), (0.34, 0.3, 0.28), mat("granh", "#3a2f2c"), GRAN["head"])       # bun
GRAN["wr"] = wrinkle_set(GRAN, GRAN["head"])
for o, need in GRAN["wr"]: o.hide_render = need > 1
box((0.1, -0.272, 0.25), (0.06, 0.02, 0.09), mat("gray", "#d9d9d9", 0.6), GRAN["head"])
REFL = make_char("refl", "#f08a24", "#2d3550", "#6e665e")
REFL["wr"] = wrinkle_set(REFL, REFL["head"])
for o, need in REFL["wr"]: o.hide_render = need > 2
for sx in (-1, 1): box((sx * 0.3, 0.05, -0.2), (0.1, 0.18, 0.75), mat("reflh", "#6e665e"), REFL["head"])
KIDS = [make_char("k1", "#5b8dd9", "#2a2a35", "#2a1c14"), make_char("k2", "#d9534f", "#3a3a3a", "#c9a36b"),
        make_char("k3", "#6fbf73", "#2d3550", "#111111"), make_char("k4", "#8d6cc4", "#2a2f3a", "#b0562e")]
STRAN = [make_char("s1", "#3a4a63", "#222222", "#222222"), make_char("s2", "#7a7a46", "#3a3a3a", "#8a5a3b")]

phoneJ, phoneJ_objs = prop_phone(JUNO["hdR"])
phone_light = bpy.data.lights.new("plight", 'POINT'); phone_light.energy = 0; phone_light.color = (0.75, 0.85, 1.0)
phone_light.shadow_soft_size = 0.05
pl = bpy.data.objects.new("plight", phone_light); sc.collection.objects.link(pl); pl.parent = phoneJ; pl.location = (0, -0.15, 0)
UPRIGHT = Quaternion()
SCREEN_TO_FACE = Quaternion((0, 0, 1), math.pi) @ qx(math.radians(-55))
SIT = ((-math.pi / 2, math.pi / 2), (-math.pi / 2, math.pi / 2))

# --------------------------------------------------------------------- world/camera -
sunobj = None
bpy.ops.object.light_add(type='SUN'); sunobj = bpy.context.object; sun = sunobj.data; sun.angle = math.radians(1.0)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam

def set_world(col, strength, sun_e, sun_col=(0.8, 0.88, 1.0)):
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength
    sun.energy = sun_e; sun.color = sun_col
    sunobj.rotation_euler = (math.radians(55), 0, math.radians(-30))

# fog volume for the platform
fog_on = [False]
def set_fog(on, dens=0.035):
    return
    nt = world.node_tree; out = nt.nodes["World Output"]
    for l in list(out.inputs["Volume"].links): nt.links.remove(l)
    if on:
        vs = nt.nodes.get("fogvol") or nt.nodes.new("ShaderNodeVolumeScatter"); vs.name = "fogvol"
        vs.inputs["Density"].default_value = dens; vs.inputs["Color"].default_value = (0.78, 0.82, 0.88, 1)
        nt.links.new(vs.outputs[0], out.inputs["Volume"])

def age_at(t):
    """Juno's age (float) over the 35 s story."""
    if t < 1.0: return 81.0
    if t < 5.0: return 16.0 if t < 3.1 else 17.0
    if t < 10.0: return lerp(17, 24, ease((t - 5.0) / 4.4)) if t < 9.4 else 24.0
    if t < 15.0: return lerp(24, 39, ease((t - 10.0) / 4.4)) if t < 14.4 else 39.0
    if t < 20.0: return 39.0
    if t < 25.0: return lerp(39, 72, ease((t - 20.0) / 4.5)) if t < 24.5 else 72.0
    return 81.0

def sit_on(C, x, y, yaw, z=0.5):
    C["root"].location = (x, y, z - 0.27); C["root"].rotation_euler = (0, 0, yaw)

def idle(C, t, off=0.0, **kw):
    return pose(C, blink=blink_at(t, 3.1, off), **kw)

def apply_frame(f):
    t = (f - 1) / FPS
    age = age_at(t); apply_age(JUNO, age)
    hunch = 0.0 if age < 55 else 0.18 if age < 75 else 0.28
    vis_phone = False; light_e = 0.0
    cl = (0, 0, 1.6); camtgt = (0, 1, 1.5); lens = 30
    # world & ambient by section
    if t < 1.0 or t >= 25.0:
        set_world((0.03, 0.05, 0.12), 0.7, 0.0); set_fog(False)
    elif t < 10.0:
        set_world((0.45, 0.52, 0.62), 0.9, 0.5, (0.8, 0.88, 1.0)); set_fog(False)
    elif t < 20.0:
        set_world((0.4, 0.45, 0.5), 0.6, 0.0); set_fog(False)
    else:
        set_world((0.62, 0.68, 0.76), 1.6, 4.5, (0.9, 0.93, 1.0)); set_fog(True, 0.008)

    # park everything out of the way first (shared characters live in one set at a time)
    far = (0, 0, -50)
    for C in [GRAN, REFL] + KIDS + STRAN: C["root"].location = far
    JUNO["root"].scale = JUNO["root"].scale
    lamp_l.energy = 420 * (0.9 + 0.1 * math.sin(t * 7.0)) if (t < 1.0 or t >= 25.0) else 0.0
    set_emit(panel_m, 2.2 * (1.0 if int(t * 9) % 23 else 0.45))
    fl = 1.0
    if 10 <= t < 20: fl = 0.35 if (int(t * 11) % 17 == 0 or int(t * 7) % 29 == 3) else 1.0
    set_emit(tube_m, 3.0 * fl)

    if t < 1.0:  # S0 hook: 81-year-old Juno at the porch door, three-quarter face
        JUNO["root"].location = (PX - 0.3, -0.95, 0.3); JUNO["root"].rotation_euler = (0, 0, math.pi)
        pose(JUNO, head=(0.12, 0, -0.55), brows=(-0.35, 0.35), smile=-0.7, blink=blink_at(t, 9, 0.3),
             armR=(0.46, 0.02, 0.8))
        k = t / 1.0
        cl = (PX + 2.0 - 0.3 * k, -0.95, 2.05); camtgt = (PX - 0.3, -0.95, 2.0); lens = 48
        hinge.rotation_euler = (0, 0, 0)
    elif t < 10.0:  # BUS
        sit_on(JUNO, -0.85, 0.2 - 0.1, math.pi)
        tt = t - 1.0
        # each phone check: a small lift of the phone, a buzz tremor
        tap = 0.015 * math.sin(t * 34) if t > 2.0 else 0.0
        qw = pose(JUNO, legs=SIT, armR=(-0.2, -0.62, 1.3 + tap), armL=(-0.5, -0.4, 1.22 - tap), poleR=(1, 0.3, -1), poleL=(1, 0.3, -1),
                  head=(0.42 + 0.02 * math.sin(t * 2.0), 0, 0), brows=(0, 0), blink=blink_at(t, 3.3), smile=0.0)
        attach(phoneJ, qw["R"], (-0.06, -0.16, 0.08), SCREEN_TO_FACE); vis_phone = True; light_e = 5.0
        stare = ease((t - 5.0) / 0.8)
        for C, (kx, ky) in zip(KIDS, [(0.85, 0.2), (-0.85, -1.1), (0.85, -1.1), (0.85, 1.5)]):
            sit_on(C, kx, ky - 0.1, math.pi)
            toward = -1.1 if kx > 0 else 0.0
            pose(C, legs=SIT, armR=(0.2, -0.4, 1.0), armL=(-0.2, -0.4, 1.0), head=(0.25 * (1 - stare), 0, toward * stare * (1 if C is not KIDS[3] else 0.8)),
                 brows=(-0.2 * stare, 0.2 * stare), blink=blink_at(t, 3.0, ky))
        if t < 5.0:      # S1  window-side three-quarter, rain on glass
            k = (t - 1.0) / 4.0
            cl = (0.3 - 0.1 * k, 3.2, 1.6 - 0.05 * k); camtgt = (-0.85, 0.1, 1.55); lens = 36
        else:            # S2  low angle from the aisle
            k = (t - 5.0) / 5.0
            cl = (0.05, 3.1 - 0.3 * k, 0.95 + 0.1 * k); camtgt = (-0.3, 0.2, 1.4); lens = 27
    elif t < 15.0:  # S3 laundromat, scrolling at the dryers
        JUNO["root"].location = (LX - 0.15, -1.0, 0.0); JUNO["root"].rotation_euler = (0, 0, math.pi)
        tap = 0.015 * math.sin(t * 30)
        qw = pose(JUNO, armR=(0.18, -0.55, 1.28 + tap), armL=(-0.2, -0.4, 1.2 - tap), poleR=(1, 0.3, -1), poleL=(1, 0.3, -1),
                  head=(0.3, 0, -0.3), blink=blink_at(t, 3.0))
        attach(phoneJ, qw["R"], (-0.06, -0.14, 0.1), SCREEN_TO_FACE); vis_phone = True; light_e = 4.0
        k = (t - 10.0) / 5.0
        cl = (LX + 2.0 - 0.3 * k, -1.7, 1.6); camtgt = (LX - 0.15, -0.8, 1.5); lens = 34
    elif t < 20.0:  # S4 reflection in the dryer glass
        JUNO["root"].location = (REFDRY[0] - 0.3, -1.0, 0.0); JUNO["root"].rotation_euler = (0, 0, math.pi)
        k = ease((t - 15.6) / 0.5)
        pose(JUNO, armR=(0.2, -0.5, 1.2), head=(lerp(0.3, 0.0, k), 0, 0), brows=(-0.4 * k, 0.4 * k), smile=-0.4 * k, blink=blink_at(t, 9, 0.2))
        # middle-aged double sits inside the dryer window, facing the glass
        dx = REFDRY[0]
        REFL["root"].location = (dx, 0.42, 1.30 - 1.92 * 0.5); REFL["root"].rotation_euler = (0, 0, 0)
        REFL["root"].scale = (0.5, 0.5, 0.5)
        pose(REFL, head=(lerp(0.0, -0.05, k), 0, 0), brows=(-0.4 * k, 0.4 * k), smile=-0.4 * k, blink=blink_at(t, 9, 0.2))
        set_basecol(mat("reflh", "#6e665e"), "#6e665e")
        JUNO["root"].location = (0, 0, -50)   # POV shot: the camera is her eyes
        cl = (dx, -0.85 + 0.25 * (t - 15) / 5, 1.36); camtgt = (dx, 0.2, 1.3); lens = 40
        mlights  # (dryer inner light below)
    elif t < 25.0:  # S5 platform, drone pull-out
        k = (t - 20.0) / 5.0
        JUNO["root"].location = (PLX + 0.9, 0.0, 0.0); JUNO["root"].rotation_euler = (0, 0, math.radians(90))
        look_up = ease((t - 22.4) / 0.5)
        qw = pose(JUNO, armR=(0.15, -0.5 * (1 - look_up) - 0.2 * look_up, 1.25 - 0.4 * look_up), armL=(-0.2, -0.3, 1.0), poleR=(1, 0.3, -1),
                  head=(lerp(0.4, 0.05, look_up) + hunch * 0.5, 0, math.radians(-25 * look_up)), blink=blink_at(t, 3.0),
                  brows=(-0.3 * look_up, 0.3 * look_up))
        attach(phoneJ, qw["R"], (-0.06, -0.12, 0.08), SCREEN_TO_FACE); vis_phone = look_up < 0.5; light_e = 4.0
        for C, (sy, sx) in zip(STRAN, [(-4.5, PLX + 0.9), (6.0, PLX + 0.5)]):
            C["root"].location = (sx, sy, 0.0); C["root"].rotation_euler = (0, 0, math.radians(90))
            pose(C, blink=blink_at(t, 3.2, sy))
        # train: stops 20-21.6 then leaves faster and faster
        dep = max(0.0, t - 21.6); ty = 0.5 * 1.1 * dep * dep
        for i, body in enumerate(TRAIN): body.location = (PLX + 5.2, -9.0 + i * 8.4 + ty * 1.0, 0)
        cl = (PLX - 0.6 + 0.4 * ease(k), -2.2 - 9.0 * ease(k), lerp(1.7, 8.0, ease(k))); camtgt = (PLX + 1.2, 0.5 + 3.0 * k, lerp(1.5, 0.3, k)); lens = lerp(30, 26, k)
    else:
        # PORCH S6 / S7
        if t < 30.0:   # S6 porch at night, she knocks
            JUNO["root"].location = (PX - 0.3, -0.95, 0.3); JUNO["root"].rotation_euler = (0, 0, math.pi)
            kn = 0.0
            for kt in (26.4, 27.1, 27.8):
                kn = max(kn, math.exp(-((t - kt) * 14) ** 2))
            pose(JUNO, armR=(0.28, -0.32 - 0.12 * kn, 1.7 + 0.1 * kn), armL=(-0.1, -0.3, 0.9), poleR=(1, 0.4, -0.3),
                 head=(0.12 + hunch * 0.6, 0, 0), blink=blink_at(t, 4.0), brows=(-0.2, 0.2))
            hinge.rotation_euler = (0, 0, 0)
            k = (t - 25.0) / 5.0
            cl = (PX - 2.9 + 0.4 * k, -4.4 + 0.4 * k, 2.4); camtgt = (PX - 0.5, -0.2, 2.05); lens = 30
        else:          # S7 door opens, grandma, wall phone
            ko = ease((t - 30.0) / 0.9)
            hinge.rotation_euler = (0, 0, math.radians(105) * ko)
            ks = ease((t - 30.2) / 0.8)
            JUNO["root"].location = (PX - 0.3 - 0.85 * ks, -0.95, 0.3); JUNO["root"].rotation_euler = (0, 0, math.pi - 0.45 * ks)
            pose(JUNO, armR=(0.46, 0.02, 0.8), head=(0.1 + hunch * 0.5, 0, 0), brows=(-0.45, 0.45), smile=-0.4, blink=blink_at(t, 9, 1.0))
            GRAN["root"].location = (PX - 0.35, 0.75, 0.0); GRAN["root"].rotation_euler = (0, 0, 0)
            pose(GRAN, brows=(-0.1, 0.1), smile=0.5, blink=blink_at(t, 3.0, 0.4), talk=talk_at(t, 31.0, 31.6), armR=(0.46, 0.02, 0.8))
            if t < 32.3:
                cl = (PX + 0.9 - 0.2 * (t - 30) / 2.3, -3.8, 1.95); camtgt = (PX - 0.55, -0.1, 1.8); lens = 34
            elif t < 33.6:   # insert: the wall phone with the cut cord
                cl = (PX - 0.5, 1.55, 1.5); camtgt = (wp[0], wp[1] - 0.05, 1.4); lens = 44
            else:
                cl = (PX + 0.7 - 0.3 * (t - 33.6), -3.8, 1.95); camtgt = (PX - 0.55, -0.1, 1.8); lens = 34

    active = 'porch' if (t < 1.0 or t >= 25.0) else 'bus' if t < 10.0 else 'laundry' if t < 20.0 else 'platform'
    for nm, objs in SETOBJ.items():
        for o in objs: o.hide_render = (nm != active)
    # rain
    for o, x0, y0, z0, sp in RAIN_BUS:
        vis = t < 10.0
        o.hide_render = not vis
        if vis: o.location = (x0, y0, 1.05 + ((z0 - 1.05 - sp * t) % 0.9))
    for o, x0, y0, z0, sp in RAIN_PORCH:
        vis = (t < 1.0 or 25.0 <= t < 30.0)
        o.hide_render = not vis
        if vis: o.location = (x0, y0, (z0 - sp * t) % 4.5)

    for i, dr_ in enumerate(DRUMS): dr_.hide_render = (i == 2 and 15.0 <= t < 20.0) or active != 'laundry'
    # dryer interior light for the reflection and drum spin
    for dx, cloth in DRY:
        cloth.rotation_euler = (t * 3.5, 0, 0)

    JUNO["head"].location = (0, 0, 1.92)
    cam.location = cl; cam.rotation_euler = look(cl, camtgt); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(camtgt) - Vector(cl)).length
    phone_light.energy = light_e
    show(phoneJ_objs, vis_phone, f)

def _h(scene, *a):
    apply_frame(scene.frame_current)
bpy.app.handlers.frame_change_pre.append(_h)
apply_frame(1)
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 2.0
cam.data.dof.aperture_fstop = 4.0

# light inside the REF dryer
mlights("drylight", (REFDRY[0], 0.45, 1.37), 28, (1.0, 0.92, 0.75), 0.15)

sc.render.engine = 'CYCLES'
sc.cycles.samples = 4 if os.environ.get('Q') else 5
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05; sc.cycles.adaptive_min_samples = 2
sc.cycles.use_denoising = True
sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
sc.cycles.max_bounces = 4
sc.cycles.volume_bounces = 1
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = RES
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
