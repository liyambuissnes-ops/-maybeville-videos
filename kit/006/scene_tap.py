# Video 006: "What if you felt a tap on your shoulder every time someone thought about you?"
# Blender (pip bpy), MIX look. Four NEW sets, each at its own origin:
#   kitchen (0,0)  |  harbor bus stop (100,0)  |  hardware aisle (200,0)  |  Sam's porch (300,0)
# Usage: python3 scene_tap.py -- OUTDIR f1,f2,...  0     (test frames)
#        python3 scene_tap.py -- OUTDIR START END         (frame range, 1-based)
# Env: SAMPLES (default 16), RES=WxH (default 720x1280)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "common.py")).read())

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/home/claude/v6/t", "1", "0"]
OUT = argv[0]
FRAMES = [int(x) for x in argv[1].split(",") if x] if ("," in argv[1] or argv[2] == "0") else None
START, END = int(argv[1].split(",")[0]), int(argv[2])
RES = tuple(int(v) for v in os.environ.get("RES", "720x1280").split("x"))
TOTAL = 37 * FPS
random.seed(6)
R = random.Random(606)

# ------------------------------------------------------------------ material helpers
def glass(name, col, alpha, rough=0.08):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(col), 1); b.inputs["Alpha"].default_value = alpha
    b.inputs["Roughness"].default_value = rough
    MATS[name] = m; return m

def gloss(name, col, rough=0.18):
    """wet / polished surface: same MIX noise but low roughness"""
    m = mat(name, col, 0.3)
    for n in m.node_tree.nodes:
        if n.bl_idname == "ShaderNodeMapRange":
            n.inputs[3].default_value = max(0.02, rough - 0.08); n.inputs[4].default_value = rough + 0.08
    return m

def emat(name, col, strength): return mat(name, col, 0.5, strength)
def set_emit(m, v): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v

def light(name, loc, energy, color=(1, 1, 1), size=0.5, kind='POINT', rot=(0, 0, 0)):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind in ('POINT', 'SPOT'): l.shadow_soft_size = size
    else: l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o, l

FONT = bpy.data.fonts.load("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf")
def sign(text, loc, size, m, rot=(math.pi / 2, 0, 0), align='CENTER'):
    cu = bpy.data.curves.new("txt", 'FONT'); cu.body = text; cu.font = FONT; cu.size = size
    cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = 0.004
    o = bpy.data.objects.new("txt", cu); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    return o

def torus_mesh():
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.045, major_segments=40, minor_segments=6)
    o = bpy.context.object; me = o.data; bpy.data.objects.remove(o); me.materials.append(None); return me
RING_ME = torus_mesh()

# ------------------------------------------------------------------ shared materials
def gold_mat(name, strength, alpha=1.0, col=(1.0, 0.62, 0.04)):
    """pure emission + a little transparency: reads as a glowing 'ghost' hand, never as skin"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader")
    em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    mx.inputs[0].default_value = 1 - alpha
    L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
GOLD = gold_mat("taphand", float(os.environ.get("GOLDE", "2.2")), 0.6, (1.0, 0.6, 0.05))
GOLD_RING = gold_mat("tapring", 2.0, 0.8, (1.0, 0.75, 0.2))
HALO = gold_mat("tapHalo", 1.0, 0.12)
wood = mat("wood", "#9a6a43", 0.6); wood_d = mat("woodd", "#6b4429", 0.6); wood_l = mat("woodl", "#c99a68", 0.6)
metal = mat("metal", "#b9bec4", 0.35); dark = mat("darkm", "#2b2e33", 0.5)
white = mat("white2", "#f2eee6", 0.6); paper = mat("paper", "#fbf7ee", 0.8)
leaf = mat("leaf6", "#5f9a46", 0.8); pot = mat("pot", "#c0643f", 0.7)

# ================================================================== SET 1: WALT'S KITCHEN
K = Vector((0, 0, 0))
def kb(loc, size, m, **kw): return box((K.x + loc[0], K.y + loc[1], loc[2]), size, m, **kw)
k_floor_a = mat("ktileA", "#d8d2c2", 0.5); k_floor_b = mat("ktileB", "#8a9a8c", 0.5)
kb((0, 0.5, -0.05), (7.0, 7.0, 0.1), k_floor_a)
for ix in range(-6, 7):
    for iy in range(-6, 8):
        if (ix + iy) % 2 == 0: kb((ix * 0.5, iy * 0.5 + 0.25, 0.002), (0.49, 0.49, 0.01), k_floor_b)
k_wall = mat("kwall", "#b9c6b3", 0.7)       # sage plaster
kb((0, 3.6, 1.6), (7.2, 0.2, 3.2), k_wall)                     # back wall
kb((-3.5, 0.5, 1.6), (0.2, 6.4, 3.2), k_wall)                  # left wall
kb((3.5, 0.5, 1.6), (0.2, 6.4, 3.2), k_wall)                   # right wall
kb((0, 0.5, 3.25), (7.2, 6.4, 0.1), mat("kceil", "#e8e3d6", 0.8))
kb((0, 3.47, 0.1), (7.0, 0.06, 0.2), wood_d)                   # skirting
# window in back wall (behind Walt), with evening-blue sky panel
WIN_SKY = emat("kwinsky", "#1b2d5c", 1.0)
kb((0.0, 3.44, 1.75), (1.7, 0.02, 1.2), WIN_SKY)
kb((0.0, 3.435, 1.3), (1.7, 0.02, 0.3), emat("kwinroofs", "#0e1628", 0.6))      # rooftop silhouettes
for i, (wx, wz) in enumerate(((-0.6, 1.3), (-0.35, 1.38), (0.2, 1.28), (0.45, 1.36), (0.68, 1.3))):
    kb((wx, 3.425, wz), (0.06, 0.01, 0.07), emat("kwinlit", "#ffc66e", 3.0))
for dx in (-0.87, 0.87): kb((dx, 3.45, 1.75), (0.08, 0.12, 1.3), white)
for dz in (1.13, 2.37, 1.75): kb((0, 3.45, dz), (1.82, 0.12, 0.07), white)
kb((0, 3.38, 1.1), (1.95, 0.25, 0.06), white)                  # sill
for dx in (-1.15, 1.15): kb((dx, 3.4, 1.85), (0.38, 0.06, 1.55), mat("curtain", "#c2694f", 0.8))
kb((0, 3.42, 2.66), (2.7, 0.05, 0.05), wood_d)                 # rod
cyl((K.x - 0.45, K.y + 3.3, 1.17), 0.07, 0.12, pot); ico((K.x - 0.45, K.y + 3.3, 1.32), 0.11, leaf)
# counters + cabinets along left wall
cab = mat("kcab", "#3f6f78", 0.55)                              # teal cabinets
kb((-3.1, 1.2, 0.45), (0.6, 3.6, 0.9), cab)
kb((-3.08, 1.2, 0.93), (0.68, 3.7, 0.06), mat("ktop", "#e9e2d2", 0.4))
for i in range(4):
    kb((-2.79, -0.3 + i * 0.95, 0.47), (0.02, 0.85, 0.75), mat("kcabdoor", "#4a7f89", 0.55))
    kb((-2.76, -0.3 + i * 0.95 + 0.3, 0.72), (0.03, 0.03, 0.16), metal)
kb((-3.1, 1.2, 2.25), (0.5, 3.6, 0.8), cab)                    # upper cabinets
for i in range(4): kb((-2.84, -0.3 + i * 0.95, 2.25), (0.02, 0.85, 0.7), mat("kcabdoor", "#4a7f89", 0.55))
tile_m = mat("ktile", "#efe9dc", 0.4)
for iy in range(18):
    for iz in range(4): kb((-3.38, -0.48 + iy * 0.2, 1.05 + iz * 0.2), (0.02, 0.18, 0.18), tile_m)
kb((-3.05, 2.1, 0.94), (0.45, 0.7, 0.04), metal)               # sink
cyl((K.x - 3.2, K.y + 2.1, 1.1), 0.02, 0.3, metal)
kettle = cyl((K.x - 3.0, K.y + 0.4, 1.06), 0.12, 0.2, mat("kettle", "#d9472b", 0.4))
# fridge in back-left corner with a child's old drawing (Sam's) on it
fr_m = mat("fridge", "#e6e2d8", 0.35)
kb((-2.9, 3.05, 1.0), (0.9, 0.8, 2.0), fr_m)
kb((-2.9, 2.64, 1.35), (0.86, 0.02, 0.02), dark)
kb((-2.55, 2.63, 1.7), (0.03, 0.03, 0.4), metal); kb((-2.55, 2.63, 0.8), (0.03, 0.03, 0.4), metal)
kb((-3.0, 2.635, 1.72), (0.36, 0.01, 0.28), paper)
kb((-3.08, 2.63, 1.68), (0.06, 0.01, 0.16), mat("crayon1", "#2f6fd1", 0.8))   # tall stick figure
kb((-2.94, 2.63, 1.64), (0.05, 0.01, 0.09), mat("crayon2", "#e0442f", 0.8))   # small stick figure
kb((-3.0, 2.63, 1.83), (0.1, 0.01, 0.05), mat("crayon3", "#f2c230", 0.8))     # sun
for mx in (-3.25, -2.75): kb((mx, 2.62, 1.95), (0.05, 0.02, 0.05), mat("magnet", "#e0442f", 0.5))
# wall clock on right of window
CLOCK = Vector((K.x + 1.75, K.y + 3.48, 2.3))
cyl(CLOCK, 0.26, 0.05, white, rot=(math.pi / 2, 0, 0), v=32)
cyl(CLOCK + Vector((0, 0.005, 0)), 0.29, 0.04, wood_d, rot=(math.pi / 2, 0, 0), v=32)
for i in range(12):
    a = i * math.pi / 6
    box(CLOCK + Vector((0.21 * math.sin(a), -0.03, 0.21 * math.cos(a))), (0.025, 0.01, 0.05), dark, rot=(0, -a, 0))
HAND_H = empty("hourh", CLOCK + Vector((0, -0.035, 0))); box((0, 0, 0.06), (0.025, 0.01, 0.13), dark, HAND_H)
HAND_M = empty("minh", CLOCK + Vector((0, -0.04, 0))); box((0, 0, 0.09), (0.016, 0.01, 0.19), dark, HAND_M)
def set_clock(hours):
    HAND_H.rotation_euler = (0, (hours % 12) / 12 * 2 * math.pi, 0)
    HAND_M.rotation_euler = (0, (hours % 1) * 2 * math.pi, 0)
# framed photos on right wall
for i, (py, pz) in enumerate(((0.6, 1.9), (1.4, 2.05), (2.2, 1.85))):
    kb((3.38, py, pz), (0.04, 0.5, 0.4), wood_d); kb((3.36, py, pz), (0.02, 0.42, 0.32), mat("ph%d" % i, ["#a9c3d6", "#d6c1a9", "#b5d6a9"][i], 0.7))
# table + chairs
TABLE = Vector((K.x + 0.0, K.y + 0.9, 0.0))
kb((0, 0.9, 0.82), (1.6, 1.0, 0.06), wood_l)
for dx in (-0.72, 0.72):
    for dy in (-0.42, 0.42): kb((dx, 0.9 + dy, 0.4), (0.07, 0.07, 0.8), wood)
kb((0, 0.9, 0.855), (0.55, 1.02, 0.008), mat("runner", "#d5b26a", 0.8))   # table runner
def chair(x, y, yaw):
    c = empty("chair", (K.x + x, K.y + y, 0)); c.rotation_euler = (0, 0, yaw)
    box((0, 0, 0.47), (0.74, 0.52, 0.06), wood, c)
    for dx in (-0.33, 0.33):
        for dy in (-0.21, 0.21): box((dx, dy, 0.23), (0.05, 0.05, 0.46), wood, c)
    for dx in (-0.33, 0.33): box((dx, 0.24, 0.85), (0.06, 0.06, 0.8), wood, c)
    box((0, 0.24, 1.18), (0.72, 0.05, 0.18), wood, c); box((0, 0.24, 0.9), (0.66, 0.04, 0.06), wood, c)
    box((0, 0, 0.51), (0.68, 0.46, 0.04), mat("cushion", "#b8473a", 0.8), c)
    return c
CH_WALT = chair(0.0, 1.75, 0.0)              # Walt: behind the table, facing camera (-y)
CH_EMPTY = chair(-1.15, 0.9, -math.pi / 2)   # the empty chair at the end (Sam's old seat)
plate = cyl((K.x + 0.0, K.y + 0.75, 0.86), 0.17, 0.02, white, v=24)
mug = cyl((K.x + 0.42, K.y + 0.95, 0.92), 0.07, 0.14, mat("mug", "#e7c547", 0.5))
cyl((K.x + 0.42, K.y + 0.95, 0.98), 0.06, 0.01, mat("tea", "#6b3e1f", 0.3))
box((K.x + 0.5, K.y + 0.95, 0.93), (0.03, 0.04, 0.08), mat("mug", "#e7c547", 0.5))
# Walt's phone lying on the table (old model) - lights up when it rings
TPHONE = empty("tphone", (K.x - 0.38, K.y + 0.62, 0.86)); TPHONE.rotation_euler = (0, 0, 0.25)
box((0, 0, 0.012), (0.14, 0.27, 0.024), phone_body, TPHONE)
TSCREEN_M = emat("tscreen", "#bfe2ff", 0.0)
box((0, 0, 0.026), (0.12, 0.24, 0.004), TSCREEN_M, TPHONE)
# pendant lamp over table
kb((0, 0.9, 3.05), (0.02, 0.02, 0.4), dark)
cyl((K.x, K.y + 0.9, 2.82), 0.28, 0.2, mat("shade", "#2f4f4a", 0.5), v=24)
PEND_M = emat("bulb", "#ffd39a", 8.0); cyl((K.x, K.y + 0.9, 2.7), 0.12, 0.05, PEND_M, v=24)
PEND, PEND_L = light("pend", (K.x, K.y + 0.9, 2.55), 160, (1.0, 0.78, 0.52), 0.3)
KFILL, KFILL_L = light("kfill", (K.x + 0.5, K.y - 2.5, 2.2), 260, (0.75, 0.84, 1.0), 2.0, 'AREA', (math.radians(70), 0, 0))
KWIN, KWIN_L = light("kwin", (K.x, K.y + 3.2, 1.8), 120, (0.6, 0.72, 1.0), 1.5, 'AREA', (math.radians(-90), 0, 0))
KWIN.visible_camera = False; KWIN.visible_glossy = False
KFILL_L.shape = 'RECTANGLE'; KFILL_L.size, KFILL_L.size_y = 2.5, 1.5

# ================================================================== SET 2: HARBOR BUS STOP (rain)
B = Vector((100, 0, 0))
def bb(loc, size, m, **kw): return box((B.x + loc[0], B.y + loc[1], loc[2]), size, m, **kw)
asph = gloss("asphwet", "#2a2d33", 0.2)
bb((0, -4, -0.05), (40, 8, 0.1), asph)
for i in range(-8, 9): bb((i * 2.4, -2.6, 0.003), (1.2, 0.12, 0.01), mat("lane", "#d9c46a", 0.5))
bb((0, 0.1, 0.07), (40, 0.25, 0.16), mat("curb", "#9da3a8", 0.5))
pav_a = gloss("pavA", "#7d858b", 0.25); pav_b = gloss("pavB", "#6c7379", 0.25)
bb((0, 2.6, 0.08), (40, 4.8, 0.14), pav_a)
for ix in range(-14, 15):
    for iy in range(5):
        if (ix + iy) % 2: bb((ix * 0.8, 0.65 + iy * 0.8, 0.152), (0.78, 0.78, 0.01), pav_b)
PUD = gloss("puddle", "#3d4650", 0.03)
for (px, py, sx, sy) in ((-1.6, 1.0, 1.4, 0.7), (2.6, 1.6, 1.0, 0.6), (-4.0, 2.4, 1.2, 0.8), (-2.5, -0.9, 1.3, 0.6)):
    bb((px, py, 0.16 if py > 0 else 0.004), (sx, sy, 0.006), PUD)
# shelter: green frame, glass back, roof, ad panel, bench, route sign
sh_m = mat("shelter", "#2f7d5b", 0.4); gl = glass("shglass", "#cfe3ef", 0.22)
for sx in (-1.9, 1.9):
    for sy in (1.3, 2.6): bb((sx, sy, 1.3), (0.09, 0.09, 2.6), sh_m)
bb((0, 2.65, 1.35), (3.7, 0.04, 2.0), gl); bb((0, 1.95, 2.66), (4.2, 1.7, 0.1), sh_m)
bb((0, 1.95, 2.72), (4.0, 1.5, 0.04), glass("shroof", "#bcd6e3", 0.4))
bb((-1.9, 1.95, 1.35), (0.04, 1.2, 2.0), gl)
AD = emat("busad", "#f4b942", 1.4); bb((1.9, 1.95, 1.4), (0.06, 1.1, 1.7), AD)
sign("HARBOR\nLINE", (B.x + 1.86, B.y + 1.95, 1.65), 0.2, mat("adtxt", "#1f2d3a", 0.5), rot=(math.pi / 2, 0, -math.pi / 2))
bb((0, 2.35, 0.48), (2.8, 0.42, 0.06), wood_l)
for sx in (-1.2, 1.2): bb((sx, 2.35, 0.24), (0.06, 0.4, 0.46), dark)
bb((0, 2.55, 0.72), (2.8, 0.06, 0.4), wood_l)
bb((-2.6, 0.55, 1.6), (0.07, 0.07, 3.2), metal)
bb((-2.6, 0.5, 3.0), (0.5, 0.04, 0.5), mat("busstopsign", "#2f6fd1", 0.4))
sign("12", (B.x - 2.6, B.y + 0.47, 3.0), 0.32, white)
# railing + harbor water + far shore in fog behind the shelter
bb((0, 4.9, 1.0), (40, 0.08, 0.08), metal); bb((0, 4.9, 0.6), (40, 0.05, 0.05), metal)
for i in range(-16, 17): bb((i * 1.2, 4.9, 0.55), (0.06, 0.06, 0.9), metal)
WATER = gloss("water", "#3c5a6e", 0.08); bb((0, 30, -0.6), (120, 50, 0.1), WATER)
for i, (hx, hh, hw) in enumerate(((-30, 6, 18), (-8, 9, 22), (16, 7, 20), (38, 5, 16))):
    bb((hx, 55, hh / 2 - 1), (hw, 6, hh), mat("hill%d" % i, "#7e93a3", 0.9))
for i, hx in enumerate((-12, -7, 6, 11, 20)):
    hh = 2.5 + (i % 3) * 1.2
    bb((hx, 38, hh / 2 - 0.5), (2.2, 2.2, hh), mat("fwh%d" % i, ["#a3b4c0", "#b6a8a0", "#9fb0a6"][i % 3], 0.9))
CRANE = mat("crane", "#d9693a", 0.6)
bb((9, 40, 6), (0.4, 0.4, 12), CRANE); bb((11.5, 40, 12), (7, 0.35, 0.35), CRANE)
# street lamp (still on in the gloom) + bollards + bins
bb((6.4, 0.6, 2.0), (0.1, 0.1, 4.0), dark); bb((6.0, 0.6, 4.0), (0.9, 0.12, 0.08), dark)
SLAMP = emat("slamp", "#ffe3a8", 2.5); bb((5.6, 0.6, 3.93), (0.32, 0.2, 0.06), SLAMP)
light("slampL", (B.x + 5.6, B.y + 0.6, 3.7), 120, (1.0, 0.85, 0.6), 0.6)
WWIN = emat("hwin", "#ffc677", 3.0)
for i, hx in enumerate((-12, -7, 6, 11, 20)):
    hh = 2.5 + (i % 3) * 1.2
    for wz in [0.6 + 0.9 * j for j in range(int(hh / 0.9))]:
        for wx in (-0.5, 0.5):
            if (i + int(wz * 3) + int(wx * 2)) % 3: bb((hx + wx, 36.85, wz), (0.4, 0.05, 0.45), WWIN)
for i in range(22):  # string lights along the railing
    bb((-6.5 + i * 0.6, 4.86, 1.25 + 0.12 * math.sin(i * 0.9)), (0.07, 0.07, 0.07), emat("bulb", "#ffd27a", 6.0))
light("busrim", (B.x + 0.5, B.y + 4.0, 3.2), 500, (1.0, 0.78, 0.5), 3.0, 'AREA', (math.radians(-120), 0, 0))
for sx in (-6, -4.5, 6.5, 8): bb((sx, 0.45, 0.45), (0.18, 0.18, 0.6), mat("bollard", "#e0b53a", 0.5))
cyl((B.x + 2.9, B.y + 2.6, 0.55), 0.25, 0.8, mat("bin", "#2f7d5b", 0.5))
# rain streaks (shared mesh, animated per frame)
RAIN_M = glass("rain", "#dfe9f2", 0.35, 0.05)
RAIN = []
for i in range(520):
    x = R.uniform(-5.5, 5.5); y = R.uniform(-3.5, 4.5); z0 = R.uniform(0, 5)
    o = bb((x, y, z0), (0.008, 0.008, 0.34), RAIN_M); RAIN.append((o, x, y, z0, R.uniform(7, 9)))
light("busfill", (B.x, B.y - 6, 3.5), 900, (0.78, 0.86, 1.0), 4.0, 'AREA', (math.radians(65), 0, 0))
# a few rain ripples in puddles (thin rings)
RIPPLES = []
for i in range(14):
    o = bpy.data.objects.new("rip", RING_ME); sc.collection.objects.link(o)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = glass("ripm", "#e8f0f5", 0.22, 0.05)
    RIPPLES.append((o, B.x + R.uniform(-4.5, 3.0), B.y + R.uniform(-1.4, 2.6), R.uniform(0, 1)))

# ================================================================== SET 3: HARDWARE STORE AISLE
A = Vector((200, 0, 0))
def ab(loc, size, m, **kw): return box((A.x + loc[0], A.y + loc[1], loc[2]), size, m, **kw)
ab((0, 4, -0.05), (8, 16, 0.1), gloss("concrete", "#a7a59e", 0.3))
for iy in range(-3, 12): ab((0, iy * 1.0, 0.002), (8, 0.015, 0.006), mat("seam", "#8f8d86", 0.6))
ab((0, 4, 4.2), (8, 16, 0.1), mat("aceil", "#d9dbd8", 0.8))
ab((0, 11.5, 2.0), (8, 0.2, 4.2), mat("abackwall", "#e2d6b8", 0.8))
upr = mat("upright", "#e26b1f", 0.45); shelf = mat("shelf", "#8f969c", 0.4)
PAINT = ["#d94b3f", "#3f7fd9", "#f2c230", "#4fae6a", "#f4f1ea", "#8a59c7", "#2f3d4a", "#ef8fae", "#5fc6c4"]
def shelving(x, face):
    for iy in range(-2, 11, 2): ab((x, iy, 1.35), (0.08, 0.08, 2.7), upr)
    ab((x + 0.25 * face, 4.5, 2.72), (0.08, 13.5, 0.12), upr)
    ab((x + 0.05 * face, 4.5, 1.3), (0.04, 13.5, 2.6), mat("pegback", "#cdbb96", 0.8))
    for lz in (0.15, 0.75, 1.35, 1.95, 2.5):
        ab((x + 0.3 * face, 4.5, lz), (0.6, 13.5, 0.04), shelf)
        ab((x + 0.6 * face, 4.5, lz + 0.03), (0.02, 13.5, 0.08), mat("pricestrip", "#f2e45c", 0.5))
        y = -2.4
        while y < 11:
            kind = R.random()
            if lz < 2.4 and kind < 0.65:
                c = PAINT[R.randrange(len(PAINT))]; r_ = R.choice((0.13, 0.13, 0.17))
                for k in range(R.choice((1, 2))):
                    cyl((A.x + x + (0.22 + 0.27 * k) * face, A.y + y, lz + 0.02 + r_ * 1.3 / 2 + 0.0), r_, r_ * 1.3, mat("can" + c, "#c9ccd0", 0.35), v=16)
                    cyl((A.x + x + (0.22 + 0.27 * k) * face, A.y + y, lz + 0.02 + r_ * 0.65), r_ + 0.004, r_ * 0.7, mat("lab" + c, c, 0.6), v=16)
                y += 2 * r_ + 0.05
            elif kind < 0.85:
                w_ = R.uniform(0.25, 0.45); h_ = R.uniform(0.2, 0.45)
                ab((x + 0.3 * face, y + w_ / 2, lz + 0.02 + h_ / 2), (0.45, w_, h_), mat("box%d" % R.randrange(4), ["#c98b4f", "#d9c08a", "#7a9ac0", "#e26b1f"][R.randrange(4)], 0.8))
                y += w_ + 0.05
            else:
                y += R.uniform(0.2, 0.5)
shelving(-1.4, 1); shelving(1.4, -1)
for iy, lab in ((1.0, "AISLE 7  ·  PAINT"), (7.0, "AISLE 7  ·  BRUSHES")):
    ab((0, iy, 3.35), (1.9, 0.05, 0.42), mat("aislesign", "#1f5f8f", 0.5))
    sign(lab, (A.x, A.y + iy - 0.035, 3.35), 0.17, white)
    for sx in (-0.7, 0.7): ab((sx, iy, 3.75), (0.015, 0.015, 0.8), dark)
TUBE = emat("tube", "#f3fbff", 7.0)
for iy in range(-1, 11, 3): ab((0, iy, 4.12), (0.16, 2.2, 0.05), TUBE)
light("afill", (A.x, A.y + 2, 3.9), 600, (0.92, 0.98, 1.0), 6.0, 'AREA', (0, 0, 0))
light("afill2", (A.x, A.y + 7, 3.9), 500, (0.92, 0.98, 1.0), 6.0, 'AREA', (0, 0, 0))
light("akey", (A.x + 0.4, A.y - 2.5, 2.4), 260, (1.0, 0.93, 0.85), 1.6, 'AREA', (math.radians(75), 0, 0))
# end-cap display of brushes at the far end + a ladder + a cart
ab((0, 10.4, 0.6), (1.6, 0.8, 1.2), upr)
for i in range(7): cyl((A.x - 0.6 + i * 0.2, A.y + 10.2, 1.35), 0.04, 0.35, mat("brush%d" % (i % 3), ["#d94b3f", "#3f7fd9", "#f2c230"][i % 3], 0.6))
CART = empty("cart", (A.x - 0.55, A.y + 5.2, 0))
box((0, 0, 0.75), (0.55, 0.85, 0.5), mat("cartred", "#c7372f", 0.45), CART); box((0, -0.5, 1.05), (0.55, 0.04, 0.04), dark, CART)
for dx in (-0.22, 0.22):
    for dy in (-0.35, 0.35): cyl((dx, dy, 0.08), 0.07, 0.05, dark, CART, rot=(0, math.pi / 2, 0))
    box((dx, 0, 0.3), (0.03, 0.03, 0.5), metal, CART)

# ================================================================== SET 4: SAM'S PORCH (night)
P = Vector((300, 0, 0))
def pb(loc, size, m, **kw): return box((P.x + loc[0], P.y + loc[1], loc[2]), size, m, **kw)
pb((0, -3, -0.05), (30, 20, 0.1), mat("lawn", "#3f6b3a", 0.9))
siding = mat("siding", "#7fa7a1", 0.7)                         # pale teal clapboard
pb((0, 3.2, 2.2), (9, 0.2, 4.6), siding)
for iz in range(22): pb((0, 3.08, 0.9 + iz * 0.17), (9, 0.04, 0.03), mat("sidingline", "#6a8f89", 0.7))
pb((0, 1.7, 0.6), (6.4, 3.0, 0.1), wood_l)                     # porch floor
for ix in range(-16, 17): pb((ix * 0.2, 1.7, 0.652), (0.012, 3.0, 0.006), wood_d)
pb((0, 0.22, 0.3), (6.4, 0.06, 0.6), mat("lattice", "#e9e4d8", 0.7))
for k in range(3): pb((0, 0.05 - k * 0.32, 0.45 - k * 0.15), (1.6, 0.32, 0.15), wood_l)   # steps
pb((0, 1.7, 3.0), (6.6, 3.2, 0.12), mat("porchceil", "#e9e4d8", 0.7))
for sx in (-3.0, -0.95, 0.95, 3.0): pb((sx, 0.35, 1.8), (0.16, 0.16, 2.4), white)
for sx0, sx1 in ((-3.0, -0.95), (0.95, 3.0)):
    cx_ = (sx0 + sx1) / 2; w_ = sx1 - sx0
    pb((cx_, 0.35, 1.55), (w_, 0.1, 0.07), white); pb((cx_, 0.35, 0.75), (w_, 0.1, 0.05), white)
    n = int(w_ / 0.16)
    for k in range(n): pb((sx0 + 0.12 + k * 0.16, 0.35, 1.15), (0.04, 0.04, 0.8), white)
DOOR_M = mat("door", "#8c3b2c", 0.5)
pb((0.0, 3.08, 1.7), (1.0, 0.08, 2.1), DOOR_M)
pb((0.0, 3.03, 2.15), (0.5, 0.02, 0.6), emat("doorwin", "#ffcf7a", 2.0))
pb((0.38, 3.0, 1.6), (0.06, 0.06, 0.06), mat("knob", "#d9b44a", 0.3))
for sx in (-0.6, 0.6): pb((sx, 3.08, 1.7), (0.1, 0.1, 2.25), white)
pb((0, 3.05, 2.85), (1.3, 0.1, 0.1), white)
for sx in (-2.3, 2.3):                                         # lit windows
    pb((sx, 3.07, 2.0), (1.1, 0.04, 1.2), emat("pwin%d" % (sx > 0), "#ffd68f", 1.6))
    pb((sx, 3.04, 2.0), (1.24, 0.06, 0.06), white); pb((sx, 3.04, 2.0), (0.06, 0.06, 1.34), white)
PLAMP_M = emat("porchlamp", "#ffd27a", 9.0)
pb((-0.85, 3.0, 2.45), (0.16, 0.12, 0.28), PLAMP_M); pb((-0.85, 3.0, 2.62), (0.22, 0.16, 0.05), dark)
light("porchL", (P.x - 0.85, P.y + 2.7, 2.4), 140, (1.0, 0.78, 0.45), 0.25)
light("porchFill", (P.x + 0.6, P.y - 3.5, 2.0), 140, (0.55, 0.65, 1.0), 3.0, 'AREA', (math.radians(80), 0, 0))
pb((0.0, 2.6, 0.67), (0.8, 0.5, 0.02), mat("mat", "#7a5a3a", 0.9))
for sx in (-1.6, 1.7): cyl((P.x + sx, P.y + 2.5, 0.85), 0.2, 0.4, pot); ico((P.x + sx, P.y + 2.5, 1.2), 0.28, leaf)
# porch swing on the left, Lily's bike on the lawn, fence, moths
pb((-2.3, 1.9, 1.2), (1.3, 0.45, 0.07), wood); pb((-2.3, 2.1, 1.45), (1.3, 0.06, 0.45), wood)
for sx in (-2.9, -1.7): pb((sx, 1.9, 2.1), (0.015, 0.015, 1.8), dark)
BIKE = empty("bike", (P.x + 2.2, P.y - 1.4, 0.0)); BIKE.rotation_euler = (0, 0, 0.5)
for dx in (-0.35, 0.35): cyl((dx, 0, 0.25), 0.22, 0.04, dark, BIKE, rot=(math.pi / 2, 0, 0), v=20)
box((0, 0, 0.42), (0.7, 0.04, 0.05), mat("bikepink", "#e86fa6", 0.4), BIKE); box((-0.15, 0, 0.55), (0.18, 0.08, 0.04), dark, BIKE)
box((0.3, 0, 0.6), (0.04, 0.3, 0.04), metal, BIKE)
for i in range(-14, 15):
    pb((i * 0.35, -4.6, 0.45), (0.1, 0.05, 0.9), white)
pb((0, -4.6, 0.7), (10, 0.05, 0.07), white)
MOTHS = [pb((-0.85 + R.uniform(-0.4, 0.4), 2.7 + R.uniform(-0.3, 0.2), 2.5 + R.uniform(-0.2, 0.4)), (0.03, 0.03, 0.01), white) for _ in range(5)]
for i, (hx, hy) in enumerate(((-9, 14), (8, 16), (16, 12))):          # neighbours' houses, dim windows
    pb((hx, hy, 2), (5, 4, 4), mat("nh%d" % i, ["#3c4a63", "#4a3f5a", "#35505a"][i], 0.9))
    pb((hx, hy - 2.02, 2.2), (0.8, 0.02, 0.8), emat("nhw%d" % i, "#ffcf80", 1.2))

# ================================================================== CHARACTERS
def wrinkle_set(hp, level):
    wm = mat("wrinkle", "#b07a58", 0.8)
    for loc, size, need in (((0, -0.262, 0.15), (0.3, 0.01, 0.014), 1), ((0, -0.262, 0.2), (0.24, 0.01, 0.014), 2),
                            ((-0.165, -0.262, 0.02), (0.012, 0.01, 0.07), 1), ((0.165, -0.262, 0.02), (0.012, 0.01, 0.07), 1),
                            ((-0.13, -0.262, -0.1), (0.012, 0.01, 0.12), 2), ((0.13, -0.262, -0.1), (0.012, 0.01, 0.12), 2)):
        if need <= level: box(loc, size, wm, hp)

def recolor_brows(C, hexcol):
    m = mat("brow" + C["name"], hexcol, 0.8)
    for k in ("browL", "browR"):
        for ch in C[k].children: ch.material_slots[0].material = m

def make_walt():
    C = make_char("walt", "#7a5236", "#5b5f66", "#cfcfcb")
    hp = C["head"]; root = C["root"]
    gm = mat("waltgray", "#d9d9d4", 0.8)
    recolor_brows(C, "#e4e4df")
    for ch in C["browL"].children + C["browR"].children: ch.scale = (0.15, 0.03, 0.05)
    box((0, -0.27, -0.085), (0.24, 0.03, 0.06), gm, hp)                       # mustache
    gl_m = mat("glassframe", "#2a2a2a", 0.4)
    for ex in (-0.11, 0.11):                                                   # glasses
        box((ex, -0.275, 0.13), (0.17, 0.012, 0.03), gl_m, hp); box((ex, -0.275, -0.05), (0.17, 0.012, 0.03), gl_m, hp)
        box((ex - 0.085, -0.275, 0.04), (0.03, 0.012, 0.2), gl_m, hp); box((ex + 0.085, -0.275, 0.04), (0.03, 0.012, 0.2), gl_m, hp)
    box((0, -0.275, 0.09), (0.05, 0.012, 0.016), gl_m, hp)
    for sx in (-0.26, 0.26): box((sx, -0.1, 0.09), (0.012, 0.32, 0.016), gl_m, hp)
    wrinkle_set(hp, 2)
    C["tears"] = [box((ex, -0.268, -0.045), (0.03, 0.012, 0.07), gloss("tear", "#bfe3ff", 0.02), hp) for ex in (-0.15, 0.15)]
    card_d = mat("cardd", "#5e3d27", 0.8)                                       # cardigan details
    box((0, -0.175, 1.2), (0.12, 0.02, 0.64), mat("shirtblue", "#9fc0dc", 0.7), root)
    for sx in (-0.07, 0.07): box((sx, -0.177, 1.2), (0.03, 0.02, 0.64), card_d, root)
    for z in (1.0, 1.15, 1.3): box((0.07, -0.19, z), (0.035, 0.02, 0.035), mat("button", "#d9c7a0", 0.4), root)
    for sx in (-0.2, 0.2): box((sx, -0.176, 1.0), (0.14, 0.02, 0.12), card_d, root)
    return C

def make_sam():
    C = make_char("sam", "#26355a", "#3b4250", "#4a3020")
    hp = C["head"]
    box((0, -0.255, -0.17), (0.46, 0.02, 0.16), mat("stubble", "#6b4a35", 0.9), hp)
    box((0, -0.177, 1.2), (0.04, 0.02, 0.6), metal, C["root"])                 # zip
    for sx in (-0.2, 0.2): box((sx, -0.176, 1.02), (0.16, 0.02, 0.1), mat("samp", "#1e2a47", 0.7), C["root"])
    return C

def make_kid(name, shirt, pants, hair, sc_=0.62, head=1.25):
    C = make_char(name, shirt, pants, hair)
    C["root"].scale = (sc_, sc_, sc_); C["head"].scale = (head, head, head); C["kid"] = (sc_, head)
    return C

WALT = make_walt(); SAM = make_sam()
LILY = make_kid("lily", "#b79be0", "#9c7fcf", "#5a3622")
for sx in (-1, 1): box((sx * 0.29, 0.05, 0.22), (0.16, 0.16, 0.16), mat("lilyh", "#5a3622"), LILY["head"])   # pigtail buns
for z in (1.05, 1.3): box((0, -0.177, z), (0.5, 0.02, 0.04), mat("pjstripe", "#f1e7ff", 0.7), LILY["root"])
SKID = make_kid("skid", "#d9472b", "#2f3d5a", "#2a1c14", 0.68, 1.2)
box((0, 0.0, 0.3), (0.55, 0.55, 0.12), mat("cap", "#2f6fd1", 0.5), SKID["head"]); box((0, -0.36, 0.25), (0.5, 0.25, 0.03), mat("cap", "#2f6fd1", 0.5), SKID["head"])
TEEN = make_char("teen", "#4f8a5b", "#2b2f3a", "#1a1a1a")
hm_ = mat("headph", "#e8e3d8", 0.4)
box((0, 0.0, 0.33), (0.6, 0.08, 0.05), hm_, TEEN["head"])
for sx in (-0.29, 0.29): box((sx, 0.0, 0.05), (0.08, 0.17, 0.2), hm_, TEEN["head"]); box((sx, 0, 0.2), (0.04, 0.06, 0.28), hm_, TEEN["head"])
box((0, 0.24, 1.55), (0.6, 0.3, 0.3), mat("teens", "#4f8a5b"), TEEN["root"])   # hood
RED = make_char("redcoat", "#c8302b", "#2a2a2a", "#5a2a1c")
box((0, 0, 0.62), (0.66, 0.38, 0.6), mat("redcoats", "#c8302b"), RED["root"])   # long coat skirt
box((0, 0.1, -0.05), (0.56, 0.4, 0.5), mat("redcoath", "#5a2a1c"), RED["head"])   # long hair
BRIDE = make_char("bride", "#f6f3ee", "#f6f3ee", "#2a1a12")
for z, w_, d_ in ((0.78, 0.62, 0.42), (0.5, 0.78, 0.56), (0.2, 0.96, 0.7)): box((0, 0.0, z), (w_, d_, 0.3), mat("dress", "#f9f6f1", 0.7), BRIDE["root"])
box((0, 0.2, -0.1), (0.5, 0.06, 0.9), glass("veil", "#ffffff", 0.55, 0.4), BRIDE["head"])
box((0, 0.12, 0.33), (0.5, 0.2, 0.08), mat("tiara", "#f2e3b0", 0.3), BRIDE["head"])
box((0, 0.3, -0.25), (0.62, 0.05, 1.1), glass("veil2", "#ffffff", 0.75, 0.35), BRIDE["head"])
BQ = empty("bouquet", (0, 0, 0), BRIDE["hdR"], quat=True)
BQ_OBJS = [box((0, 0, -0.08), (0.06, 0.06, 0.22), mat("stems", "#4c8a3f", 0.6), BQ)]
for i, (fx, fy, fz, col) in enumerate(((0, 0, 0.1, "#e8506e"), (0.08, 0.02, 0.07, "#f4a3b8"), (-0.08, 0.01, 0.07, "#ffffff"),
                                       (0.04, -0.07, 0.08, "#f2c14e"), (-0.04, 0.07, 0.09, "#e8506e"), (0.0, -0.02, 0.16, "#ffffff"))):
    BQ_OBJS.append(box((fx, fy, fz), (0.09, 0.09, 0.08), mat("bq%d" % i, col, 0.6), BQ))
CROWD = [TEEN, RED, BRIDE]

# props
def prop_frame(parent):
    p = empty("pframe", (0, 0, 0), parent, quat=True)
    box((0, 0, 0), (0.36, 0.03, 0.28), wood_d, p)
    box((0, -0.017, 0), (0.29, 0.005, 0.21), mat("photo", "#e6dcc4", 0.6), p)
    box((-0.05, -0.022, -0.015), (0.06, 0.004, 0.15), mat("phwalt", "#7a5236", 0.6), p)   # tall figure
    box((0.05, -0.022, -0.04), (0.045, 0.004, 0.09), mat("phsam", "#d9472b", 0.6), p)    # small boy
    box((-0.05, -0.022, 0.075), (0.045, 0.004, 0.045), skin, p); box((0.05, -0.022, 0.025), (0.04, 0.004, 0.04), skin, p)
    return p
PFRAME = prop_frame(WALT["root"])
PH_WALT, PH_WALT_OBJS = prop_phone(WALT["hdL"])
PH_SAM, PH_SAM_OBJS = prop_phone(SAM["hdR"])
CAN = empty("paintcan", (0, 0, 0), WALT["hdR"], quat=True)
CAN_OBJS = [cyl((0, 0, 0), 0.13, 0.17, mat("cancan", "#c9ccd0", 0.35), CAN, v=16), cyl((0, 0, 0), 0.134, 0.11, mat("canlab", "#3f7fd9", 0.6), CAN, v=16)]
CAN_OBJS += [box((0, 0, 0.18), (0.24, 0.015, 0.015), dark, CAN),
             box((-0.12, 0, 0.13), (0.015, 0.015, 0.1), dark, CAN), box((0.12, 0, 0.13), (0.015, 0.015, 0.1), dark, CAN)]
UMB = empty("umb", (0, 0, 0), WALT["hdR"], quat=True)
UMB_OBJS = [cyl((0, 0, 0.68), 0.022, 1.36, dark, UMB), cyl((0, 0, 1.36), 0.62, 0.08, mat("umbrella", "#1d2b3a", 0.5), UMB, v=10),
            cyl((0, 0, 1.43), 0.35, 0.08, mat("umbrella", "#1d2b3a", 0.5), UMB, v=10)]

# gold "tap" hands: palm on top of the shoulder, fingers curling over the front
def make_tap(name):
    e = empty(name, (0, 0, 0))
    box((0, 0.04, 0), (0.18, 0.2, 0.05), GOLD, e)
    for i, fx in enumerate((-0.075, -0.026, 0.024, 0.074)):
        ln = (0.11, 0.13, 0.125, 0.1)[i]
        box((fx * 1.15, -0.06 - ln / 2, -0.01), (0.034, ln, 0.04), GOLD, e)
        box((fx * 1.2, -0.06 - ln - 0.02, -0.05), (0.032, 0.035, 0.08), GOLD, e)
    box((0.13, 0.0, -0.01), (0.1, 0.04, 0.04), GOLD, e, rot=(0, 0, -0.6))
    ring = bpy.data.objects.new(name + "r", RING_ME); sc.collection.objects.link(ring)
    ring.material_slots[0].link = 'OBJECT'; ring.material_slots[0].material = GOLD_RING
    ring.parent = e; ring.location = (0, 0, -0.02)
    l = bpy.data.lights.new(name + "L", 'POINT'); l.energy = 0; l.color = (1.0, 0.7, 0.25); l.shadow_soft_size = 0.3
    lo = bpy.data.objects.new(name + "L", l); sc.collection.objects.link(lo); lo.parent = e; lo.location = (0, -0.45, 0.25)
    return {"e": e, "ring": ring, "light": l, "objs": [c for c in e.children if c.type == 'MESH']}
TAPS = [make_tap("tap%d" % i) for i in range(10)]

def tap_place(T, C, side, k, ring_k, energy=25, extra=(0, 0, 0), yaw=0.0):
    """put gold hand T on character C's shoulder ('L'/'R'). k = press 0..1 (0 = hovering above, invisible)"""
    root = C["root"]
    sx = C["sh" + side].location.x * 0.75
    local = Vector((sx + extra[0], 0.04 + extra[1], 1.6 + extra[2] + 0.25 * (1 - k)))
    from mathutils import Matrix
    M = Matrix.LocRotScale(Vector(root.location), root.rotation_euler, Vector(root.scale))
    T["e"].location = M @ local
    T["e"].rotation_euler = (0.25 * (1 - k), 0, root.rotation_euler.z + yaw)
    s = root.scale.x * 1.45
    T["e"].scale = (s, s, s)
    vis = k > 0.01
    for o in T["objs"]: o.hide_render = not vis
    T["ring"].hide_render = True   # ripple ring is drawn in the 2D overlay (3D ring read as a collar)
    rs = 0.1 + 0.22 * ring_k
    T["ring"].scale = (rs, rs, 1); T["light"].energy = 0.2 * energy * k if vis else 0

CONTACTS = []
def tap_anim(T, C, side, u, energy=18, extra=(0, 0, 0), period=0.8):
    """clear tap: hand drops in from above (growing), presses + squashes, lifts away (shrinking). u = s since first tap."""
    if u < 0:
        for o in T["objs"]: o.hide_render = True
        T["ring"].hide_render = True; T["light"].energy = 0; return
    c = u % period
    if c < 0.16: k = ease(c / 0.16); h = 0.55 * (1 - k); g = 0.55 + 0.45 * k; sq = 1.0
    elif c < 0.46: h = 0.0; g = 1.0; sq = 0.8 + 0.2 * ease((c - 0.16) / 0.12)
    elif c < 0.62: k = ease((c - 0.46) / 0.16); h = 0.4 * k; g = 1.0 - 0.45 * k; sq = 1.0
    else: h = None
    root = C["root"]
    from mathutils import Matrix
    sx = C["sh" + side].location.x * 0.75
    vis = h is not None
    for o in T["objs"]: o.hide_render = not vis
    T["ring"].hide_render = True
    if not vis: T["light"].energy = 0; return
    M = Matrix.LocRotScale(Vector(root.location), root.rotation_euler, Vector(root.scale))
    T["e"].location = M @ Vector((sx + extra[0], 0.04 + extra[1], 1.62 + extra[2] + h))
    T["e"].rotation_euler = (0.35 * h, 0, root.rotation_euler.z)
    s_ = root.scale.x * 2.4 * g
    T["e"].scale = (s_, s_, s_ * sq)
    T["light"].energy = 0.25 * energy * (1.0 if h < 0.05 else 0.5)
    if 0.16 <= c < 0.16 + 1.0 / 24: CONTACTS.append(T["e"].location.copy())

def tap_once(T, C, side, u, hold=1.4, energy=30):
    """one slow, deliberate tap: drop in, rest on the shoulder (gentle squeeze), lift away."""
    if u < 0 or u > 0.4 + hold + 0.4:
        tap_anim(T, C, side, -1); return
    if u < 0.4: c = 0.16 * u / 0.4
    elif u < 0.4 + hold: c = 0.16 + 0.29 * ((u - 0.4) / hold)
    else: c = 0.46 + 0.16 * (u - 0.4 - hold) / 0.4
    n0 = len(CONTACTS)
    tap_anim(T, C, side, c, energy=energy, period=10.0)
    del CONTACTS[n0:]
    if 0.4 <= u < 0.4 + 1.0 / 24: CONTACTS.append(T["e"].location.copy())

def taps_off(start=0):
    for T in TAPS[start:]:
        for o in T["objs"]: o.hide_render = True
        T["ring"].hide_render = True; T["light"].energy = 0

# ================================================================== WORLD / CAMERA
bpy.ops.object.light_add(type='SUN'); sunobj = bpy.context.object; sun = sunobj.data; sun.angle = math.radians(1.0)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0

def set_world(col, strength, sun_e, sun_col=(1, 1, 1), sun_rot=(55, 0, -30)):
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength
    sun.energy = sun_e; sun.color = sun_col
    sunobj.rotation_euler = tuple(math.radians(a) for a in sun_rot)

def sit(C, x, y, yaw, seat=0.66):
    C["root"].location = (x, y, seat - 0.74 * C["root"].scale.z); C["root"].rotation_euler = (0, 0, yaw)
SIT = ((-math.pi / 2, 1.35), (-math.pi / 2, 1.35))
UPRIGHT = Quaternion()

def place(C, loc, yaw):
    C["root"].location = loc; C["root"].rotation_euler = (0, 0, yaw)

def hide_char(C, h):
    def rec(o):
        if o.type in ('MESH', 'FONT'): o.hide_render = h
        for c in o.children: rec(c)
    rec(C["root"])

ALL = [WALT, SAM, LILY, SKID, TEEN, RED, BRIDE]
SECTION_CHARS = {"kitchen": [WALT], "bus": [WALT, TEEN, RED, BRIDE], "aisle": [WALT, SKID], "porch": [SAM, LILY]}

def where(t):
    if t < 1.6: return "kitchen"      # hook (flash-forward of the twist, built from section 7 frames)
    if t < 10: return "bus"
    if t < 15: return "aisle"
    if t < 22.5: return "kitchen"
    if t < 30: return "porch"
    return "kitchen"

# ------------------------------------------------------------------ per-frame
def apply_frame(f):
    t = (f - 1) / FPS
    loc = where(t)
    for C in ALL: hide_char(C, C not in SECTION_CHARS[loc])
    # hidden-character props
    show(PH_WALT_OBJS, False, f); show(PH_SAM_OBJS, False, f); show(CAN_OBJS, False, f); show(UMB_OBJS, False, f)
    for o in PFRAME.children: o.hide_render = True
    taps_off()
    for o in WALT["tears"]: o.hide_render = True
    set_emit(TSCREEN_M, 0.0)
    for o, *_ in RAIN: o.hide_render = loc != "bus"
    for o, *_ in RIPPLES: o.hide_render = loc != "bus"
    fstop = 4.0

    if loc == "kitchen":
        evening = t >= 15
        set_world((0.12, 0.17, 0.32), 0.25, 0.0)
        set_emit(WIN_SKY, 1.0)
        PEND_L.energy = 220; set_emit(PEND_M, 8.0)
        KFILL_L.energy = 45
        hrs = 18.97 + (t - 15) / 7.5 * 0.03 if t < 22.5 else 19.0 + (t - 30) / 60
        if t < 1.6: hrs = 19.08
        set_clock(hrs)
        sit(WALT, K.x + 0.0, K.y + 1.72, 0.0, seat=0.55)
        if 15 <= t < 22.5:
            # S4/S5a: holding the old photo, then setting it down and reaching toward the phone
            reach = ease((t - 18.0) / 1.2) * (1 - ease((t - 19.6) / 0.8))
            hb = (0.19, -0.5, 1.2)
            armR = lerpv(hb, (0.0, -0.95, 1.06), reach * 0) if True else hb
            q = pose(WALT, armL=(-0.21, -0.52, 1.3), armR=(0.21, -0.52, 1.3), legs=((-math.pi / 2 + 0.45, 1.12), (-math.pi / 2 + 0.45, 1.12)), head=(0.32, 0, 0),
                     brows=(0.25, -0.25), blink=blink_at(t, 3.4), smile=-0.4, poleL=(0.5, 0.2, -1), poleR=(0.5, 0.2, -1))
            PFRAME.location = (0, -0.56, 1.34); PFRAME.rotation_quaternion = qx(math.radians(-15))
            for o in PFRAME.children: o.hide_render = False
            kp = ease((t - 15.0) / 7.5); cl = lerpv((K.x + 1.3, K.y - 2.4, 1.6), (K.x + 0.95, K.y - 1.75, 1.55), kp)
            tgt = lerpv((K.x - 0.3, K.y + 1.4, 1.25), (K.x - 0.2, K.y + 1.4, 1.32), kp); lens = lerp(28, 32, kp)
        else:
            # S7 + hook: the phone rings; Walt answers; a gold hand lands on his shoulder
            k_ans = ease((t - 31.0) / 0.9) if t >= 1.6 else 1.0
            ear = (-0.34, -0.06, 1.86); table_ph = (-0.36, -1.0, 1.02)
            hand = lerpv(table_ph, ear, k_ans)
            q = pose(WALT, armL=hand, armR=None, legs=((-math.pi / 2 + 0.45, 1.12), (-math.pi / 2 + 0.45, 1.12)), head=(0.05 * (1 - k_ans), 0.06 * k_ans, 0),
                     brows=(-0.3, 0.3), blink=0.35 if t < 1.6 or t > 33.2 else blink_at(t, 3.4),
                     smile=0.45 if (t < 1.6 or t > 33.2) else 0.0, poleL=(0.9, 0.6, -0.4))
            if k_ans > 0.02:
                attach(PH_WALT, q["L"], (0.05, -0.08, 0.06), Quaternion((0, 0, 1), math.radians(90)))
                show(PH_WALT_OBJS, True, f)
            else:
                set_emit(TSCREEN_M, 2.5 if (t * 3) % 1 < 0.6 else 1.2)
            press = 1.0 if t < 1.6 else ease((t - 33.0) / 0.45)
            ringk = ((t - 33.0) / 0.9) if t >= 1.6 else 0.0
            tap_place(TAPS[0], WALT, "R", press, ringk, energy=30)
            for o in WALT["tears"]: o.hide_render = not (t < 1.6 or t > 33.6)
            if t < 1.6:
                # hook frame: extreme close-up, face + gold hand, slow push
                k = t / 1.6
                cl = lerpv((K.x + 0.3, K.y - 0.75, 1.92), (K.x + 0.28, K.y - 0.5, 1.9), k)
                tgt = (K.x + 0.05, K.y + 1.72, 1.72); lens = 45; fstop = 2.2
            else:
                k = ease((t - 30.0) / 5.0)
                cl = lerpv((K.x + 1.3, K.y - 2.4, 1.75), (K.x + 0.3, K.y - 0.75, 1.92), k)
                tgt = lerpv((K.x - 0.35, K.y + 1.4, 1.4), (K.x + 0.05, K.y + 1.72, 1.72), k)
                lens = lerp(28, 45, k); fstop = lerp(4.0, 2.2, k)
        WALT["head"].location = (0, 0, 1.92)

    elif loc == "bus":
        set_world((0.42, 0.50, 0.60), 1.1, 0.6, (0.8, 0.86, 1.0), (60, 0, -40))
        for o, x, y, z0, sp in RAIN: o.location.z = (z0 - sp * t) % 5.0
        for o, x, y, ph in RIPPLES:
            k = ((t * 1.3) + ph) % 1.0
            o.location = (x, y, 0.17 if y > 0.2 else 0.012); o.scale = (0.03 + 0.07 * k, 0.03 + 0.07 * k, 0.08)
        # Walt: alone at the right end of the shelter, under his umbrella, waiting
        place(WALT, (B.x + 1.5, B.y + 0.7, 0.15), -0.3)
        hd = (0.12, 0, 0.15); armL = None; sm = -0.3; br = (0.2, -0.2); bl = blink_at(t, 3.3)
        if t >= 7.5:   # S2b: the shoulder check - big turn to his own shoulder, hand to it, hold, nothing, head drops
            kin = ease((t - 7.85) / 0.4); kout = ease((t - 9.05) / 0.4)
            turn = kin * (1 - kout)
            hd = (0.12 + 0.3 * turn + 0.22 * kout, 0, 0.15 - 1.25 * turn)
            armL = lerpv((-0.3, 0.02, 0.9), (-0.13, -0.24, 1.47), turn) if turn > 0.01 else None
            br = (0.2 + 0.25 * turn, -0.2 - 0.25 * turn); sm = -0.3 - 0.3 * kout
            if 7.7 < t < 9.5: bl = 0
        q = pose(WALT, armL=armL, armR=(0.36, -0.2, 1.1), head=hd, brows=br, blink=bl, smile=sm, poleR=(0.6, 0.4, -1))
        attach(UMB, q["R"], (0, -0.02, 0.0), UPRIGHT); show(UMB_OBJS, True, f)
        # teen on the bench (headphones) - taps keep landing
        sit(TEEN, B.x - 0.2, B.y + 2.2, -0.1, seat=0.51 + 0.15)
        pose(TEEN, armL=(-0.2, -0.45, 1.05), armR=(0.2, -0.45, 1.05), legs=SIT, head=(0.3, 0, 0.1), blink=blink_at(t, 2.7, 1),
             smile=0.6, poleL=(0.5, 0.2, -1), poleR=(0.5, 0.2, -1))
        # woman in red coat standing, smiling
        place(RED, (B.x + 0.45, B.y + 2.05, 0.15), -0.25)
        pose(RED, armL=None, armR=None, head=(-0.12, 0, 0.35), blink=blink_at(t, 3.0, 2), smile=0.8)
        tap_anim(TAPS[8], TEEN, "R", t - 2.5); tap_anim(TAPS[9], RED, "R", t - 3.3, period=0.9)
        # bride: arrives in S2, walks in from the left with her bouquet, then stands as the taps pile on
        hide_char(BRIDE, t < 5.0); show(BQ_OBJS, t >= 5.0, f)
        if t >= 5.0:
            kw = (t - 5.0) / 1.0
            bx = lerp(-2.5, -1.35, ease(kw)); walking = kw < 1.0
            place(BRIDE, (B.x + bx, B.y + 0.85, 0.15), 0.35)
            legs, swing, bob = gait(t, 1.9) if walking else (((0, 0), (0, 0)), 0.0, 0.0)
            joy = ease((t - 6.2) / 0.6)
            qb = pose(BRIDE, armL=lerpv((-0.3, -0.05, 0.95 + swing * 0.3), (-0.34, -0.2, 1.38), joy), armR=(0.2, -0.32, 1.05),
                      legs=((legs[0][0] * 0.5, legs[0][1] * 0.5), (legs[1][0] * 0.5, legs[1][1] * 0.5)),
                      head=(-0.12 * joy, 0, -0.25 + 0.15 * joy), blink=0 if t > 6 else blink_at(t, 2.5), smile=0.7 + 0.5 * joy, brows=(-0.2, 0.2))
            BRIDE["root"].location.z += bob
            attach(BQ, qb["R"], (0, -0.06, 0.06), UPRIGHT)
            spots = [("L", (-0.05, 0.08, 0)), ("R", (0.05, 0.08, 0)), ("L", (-0.14, 0.05, -0.32)), ("R", (0.14, 0.05, -0.32)),
                     ("L", (0.2, 0.2, 0.78)), ("R", (0.1, 0.12, 0.16)), ("L", (-0.1, 0.12, 0.16)), ("R", (0.16, 0.05, -0.62))]
            for i, (side, ex) in enumerate(spots):
                tap_anim(TAPS[i], BRIDE, side, t - (5.7 + 0.22 * i), period=0.7 + 0.05 * (i % 3), extra=ex)
        if t < 5.0:      # S1: drone descends onto the shelter, ends on the teen, the woman and Walt
            k = ease((t - 1.6) / 3.4)
            cl = lerpv((B.x + 0.7, B.y - 5.0, 5.0), (B.x + 0.75, B.y - 3.7, 1.35), k)
            tgt = lerpv((B.x + 0.7, B.y + 1.5, 0.6), (B.x + 0.75, B.y + 1.5, 1.2), k); lens = lerp(24, 28, k); fstop = 8.0
        elif t < 7.5:    # S2a: low angle up at the bride, slow push-in
            k = ease((t - 5.0) / 2.5)
            cl = lerpv((B.x - 0.8, B.y - 2.3, 0.95), (B.x - 0.9, B.y - 1.95, 1.0), k)
            tgt = (B.x - 1.25, B.y + 0.85, 1.5); lens = 24; fstop = 4.0
        else:            # S2b: medium on Walt, slow push-in
            k = ease((t - 7.5) / 2.5)
            cl = lerpv((B.x + 1.15, B.y - 1.85, 1.35), (B.x + 1.25, B.y - 1.6, 1.4), k)
            tgt = (B.x + 1.62, B.y + 0.7, 1.65); lens = 28; fstop = 3.2

    elif loc == "aisle":
        set_world((0.5, 0.52, 0.5), 0.3, 0.0)
        # Walt browses the left shelf with a paint can; the kid runs past and clips his back (in view);
        # Walt jolts, spins round hopeful, sees it's just a kid, smile fades; camera pushes in
        bump = 12.0
        if t < bump:
            kx, ky = 0.35, lerp(7.5, 2.2, ease((t - 9.9) / 2.1) * 0.15 + (t - 9.9) / 2.1 * 0.85)
        else:
            k2 = (t - bump) / 0.6
            kx, ky = lerp(0.35, 1.05, ease(k2)), lerp(2.2, 0.1, k2)
        place(SKID, (A.x + kx, A.y + ky, 0), 0.0 if t < bump else -0.5 * ease((t - bump) / 0.3))
        hide_char(SKID, t > bump + 0.62)
        lean = math.exp(-((t - bump) / 0.12) ** 2)
        SKID["root"].rotation_euler = (0, -0.25 * lean, SKID["root"].rotation_euler.z)
        legs, swing, bob = gait(t, 2.3)
        pose(SKID, armL=(-0.5, -0.15 + swing, 1.0), armR=(0.45, -0.1 - swing, 1.0), legs=legs, head=(0.0, 0.0, -0.3 * lean), blink=0,
             smile=0.7 - 0.9 * lean, brows=(0.3 * lean, -0.3 * lean))
        SKID["root"].location.z += bob * 0.6
        jolt = math.exp(-((t - bump - 0.05) / 0.07) ** 2)
        tb = (t - bump - 0.2) / 0.5                                  # body spin, 12 frames, slight overshoot
        spin = ease(tb) + 0.08 * math.sin(math.pi * max(0, min(1, (tb - 0.7) / 0.6)))
        th = (t - bump - 0.11) / 0.45                                # head leads by ~2 frames
        hspin = ease(th)
        yaw = lerp(-math.pi / 2, 0.28, spin)
        place(WALT, (A.x - 0.35, A.y + 2.2, 0), yaw + 0.12 * jolt)
        hope = ease((t - bump - 0.05) / 0.2) * (1 - ease((t - 13.15) / 0.8))
        sad = ease((t - 13.2) / 0.9)
        hd = (0.25 * (1 - ease((t - bump) / 0.3)) + 0.3 * sad, 0, 0.55 * (hspin - spin) * (1 if t < 13 else 0))
        q = pose(WALT, armL=None, armR=lerpv((0.14, -0.4, 1.2), (0.16, -0.32, 1.02), sad), head=hd,
                 brows=(0.7 * sad - 0.55 * hope, -0.7 * sad + 0.55 * hope), blink=0 if 11.8 < t < 13.4 else blink_at(t, 3.1),
                 smile=2.6 * hope - 1.3 * sad, poleR=(0.6, 0.2, -1))
        for e in WALT["eyes"]: e.scale = (1 + 0.18 * hope, 1, e.scale.z * (1 + 0.18 * hope))
        WALT["root"].rotation_euler.x = 0.06 * sad
        attach(CAN, q["R"], (0, -0.02, -0.2), Quaternion((0, 0, 1), 0.35 * jolt)); show(CAN_OBJS, True, f)
        push = ease((t - 12.9) / 2.1)
        cl = lerpv((A.x + 0.55, A.y - 2.6, 1.55), (A.x + 0.2, A.y - 0.9, 1.75), push)
        tgt = lerpv((A.x - 0.05, A.y + 2.4, 1.45), (A.x - 0.3, A.y + 2.2, 1.85), push); lens = lerp(40, 50, push); fstop = 3.2

    elif loc == "porch":
        set_world((0.05, 0.08, 0.18), 0.6, 0.0)
        # Sam on the top step with his phone, Lily next to him; at 7:00 a gold hand lands on HIS shoulder
        sit(SAM, P.x - 0.35, P.y + 0.45, 0.25, seat=0.67)
        feel = ease((t - 23.5) / 0.5) * (1 - ease((t - 25.2) / 0.6))
        dial = ease((t - 27.0) / 0.8)
        q = pose(SAM, armL=lerpv((-0.2, -0.5, 1.05), (-0.12, -0.45, 1.25), dial), armR=(0.12, -0.5, 1.3), legs=((-math.pi / 2 + 0.45, 1.12), (-math.pi / 2 + 0.45, 1.12)),
                 head=(0.35 - 0.2 * feel, 0.0, -0.9 * feel), brows=(0.3 * (1 - dial) * (1 - feel), -0.3 * (1 - dial) * (1 - feel)), blink=blink_at(t, 3.6), smile=0.3 * dial - 0.2 + 1.2 * feel,
                 poleL=(0.5, 0.2, -1), poleR=(0.5, 0.2, -1))
        attach(PH_SAM, q["R"], (0, -0.06, 0.08), qx(math.radians(-60))); show(PH_SAM_OBJS, True, f)
        tap_once(TAPS[0], SAM, "L", t - 23.0)
        sit(LILY, P.x + 0.5, P.y + 0.45, -0.35, seat=0.67)
        pose(LILY, armL=(-0.2, -0.4, 1.05), armR=(0.2, -0.4, 1.05), legs=((-math.pi / 2, 1.4), (-math.pi / 2, 1.4)),
             head=(0.05, 0, -0.4), blink=blink_at(t, 2.9, 0.7), smile=0.5, poleL=(0.5, 0.2, -1), poleR=(0.5, 0.2, -1))
        for i, m in enumerate(MOTHS): m.location.z = 2.55 + 0.15 * math.sin(t * 7 + i * 1.7)
        ko = ease((t - 22.5) / 7.5); ang = math.radians(lerp(-22, 14, ko)); rad = lerp(3.9, 3.3, ko)
        cl = (P.x + 0.05 + rad * math.sin(ang), P.y + 0.7 - rad * math.cos(ang), 1.35)
        tgt = (P.x + 0.05, P.y + 0.7, 1.3); lens = lerp(30, 34, ko); fstop = 3.2

    cam.location = cl; cam.rotation_euler = look(cl, tgt); cam.data.lens = lens
    cam.data.dof.focus_distance = (Vector(tgt) - Vector(cl)).length; cam.data.dof.aperture_fstop = fstop

def _h(scene, *a): apply_frame(scene.frame_current)
bpy.app.handlers.frame_change_pre.append(_h)

for o in bpy.data.objects:
    if o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = False

sc.render.engine = 'CYCLES'
sc.cycles.samples = int(os.environ.get("SAMPLES", "16"))
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = RES
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.render.image_settings.file_format = 'PNG'
sc.frame_start, sc.frame_end = 1, TOTAL
os.makedirs(OUT, exist_ok=True)
if os.environ.get('NORENDER'):
    FRAMES = []; START, END = 1, 0
if FRAMES:
    for fr in FRAMES:
        sc.frame_set(fr); sc.render.filepath = OUT + "/f_%04d.png" % fr
        bpy.ops.render.render(write_still=True)
elif END >= START:
    sc.frame_start, sc.frame_end = START, END
    sc.render.filepath = OUT + "/f_"
    bpy.ops.render.render(animation=True)
