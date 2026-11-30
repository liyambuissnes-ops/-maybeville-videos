# Maybeville 003 v2 - "What if every car on Earth disappeared?"  Big-city intersection at dusk (50 s).
# One locked high camera looking down into the intersection. Everything is posed per frame from global time t.
# Render:  python3 scene_city.py -- OUTDIR f1,f2 0   |   python3 scene_city.py -- OUTDIR START END
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "common.py")).read())
from PIL import Image as _PIL   # noqa (ads must exist)
if not os.path.exists(os.path.join(HERE, "ads", "dead.png")):
    exec(open(os.path.join(HERE, "ads.py")).read())

# ---------------------------------------------------------------- timeline (s)
T_DAY, T_AVRED, T_CSGREEN, T_VANISH = 2.0, 6.6, 7.6, 11.0
T_HOUR, T_WEEK, T_YEAR, T_TEN, T_HUND, T_END = 14.0, 20.0, 26.0, 32.0, 40.0, 47.0
def era_of(t):
    if t < T_DAY: return "H", t + 1.0
    if t < T_HOUR: return "S", t - T_DAY
    if t < T_WEEK: return "O", t - T_HOUR
    if t < T_YEAR: return "W", t - T_WEEK
    if t < T_TEN: return "Y", t - T_YEAR
    if t < T_HUND: return "T", t - T_TEN
    return "H", t - T_HUND
def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)

# ---------------------------------------------------------------- extra materials
def _mixrgb(nt, fac, a, b):
    m = nt.nodes.new("ShaderNodeMix"); m.data_type = 'RGBA'
    ins = [i for i in m.inputs if i.type == 'RGBA']; outs = [o for o in m.outputs if o.type == 'RGBA']
    nt.links.new(fac, m.inputs[0])
    for sock, v in ((ins[0], a), (ins[1], b)):
        if isinstance(v, tuple): sock.default_value = v
        else: nt.links.new(v, sock)
    return outs[0]
def _math(nt, op, a, b=None):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
WIN_STRENGTH = []   # value nodes driving lit-window emission
def tower_mat(name, wall, emit, density, glass="#111722", fw=2.6, fh=3.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    u = _math(nt, 'ADD', sep.outputs[0], sep.outputs[1])
    uu = _math(nt, 'DIVIDE', u, fw); vv = _math(nt, 'DIVIDE', sep.outputs[2], fh)
    fu = _math(nt, 'FRACT', uu); fv = _math(nt, 'FRACT', vv)
    mu = _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', fu, 0.16), _math(nt, 'LESS_THAN', fu, 0.84))
    mv = _math(nt, 'MULTIPLY', _math(nt, 'GREATER_THAN', fv, 0.26), _math(nt, 'LESS_THAN', fv, 0.86))
    mask = _math(nt, 'MULTIPLY', mu, mv)
    cell = _math(nt, 'ADD', _math(nt, 'MULTIPLY', _math(nt, 'FLOOR', uu), 12.989), _math(nt, 'MULTIPLY', _math(nt, 'FLOOR', vv), 78.233))
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = '1D'; nt.links.new(cell, wn.inputs["W"])
    lit = _math(nt, 'GREATER_THAN', wn.outputs["Value"], 1 - density)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08
    nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
    wall2 = _mixrgb(nt, nz.outputs["Fac"], (*srgb(wall), 1), tuple(min(1, c * 1.25) for c in srgb(wall)) + (1,))
    nt.links.new(_mixrgb(nt, mask, wall2, (*srgb(glass), 1)), b.inputs["Base Color"])
    nt.links.new(_math(nt, 'SUBTRACT', 0.8, _math(nt, 'MULTIPLY', mask, 0.65)), b.inputs["Roughness"])
    val = nt.nodes.new("ShaderNodeValue"); val.outputs[0].default_value = 1.0; WIN_STRENGTH.append(val)
    b.inputs["Emission Color"].default_value = (*srgb(emit), 1)
    nt.links.new(_math(nt, 'MULTIPLY', _math(nt, 'MULTIPLY', mask, lit), _math(nt, 'MULTIPLY', val.outputs[0], 2.2)), b.inputs["Emission Strength"])
    return m
TOWERS = [tower_mat("tw0", "#3a4656", "#ffd49a", 0.45), tower_mat("tw1", "#6b5546", "#ffcf8a", 0.4),
          tower_mat("tw2", "#8a8f96", "#d8ecff", 0.35), tower_mat("tw3", "#9a6248", "#ffc27a", 0.5),
          tower_mat("tw4", "#c4b49a", "#ffe2b0", 0.4), tower_mat("tw5", "#222c38", "#bfe0ff", 0.5, glass="#0c1320", fw=1.8, fh=3.6)]
PODIUM = [tower_mat("pd0", "#5c534c", "#ffd49a", 0.3, fh=5.0), tower_mat("pd1", "#3d3a38", "#ffcf8a", 0.3, fh=5.0)]
roofcap = mat("roofcap", "#4a4c50", 0.9, tex="noise", hex2="#3c3e42", scale=0.5)
asph_wet = mat("asph_wet", "#23252b", 0.34, tex="noise", hex2="#33353b", scale=0.9, bump=0.12)
asph_dry = mat("asph_dry", "#5a5a58", 0.92, tex="noise", hex2="#4a4b48", scale=1.4, bump=0.3)
walkc = mat("walkc", "#8f8a84", 0.55, tex="cobble", hex2="#6e6a65", scale=0.45)
yellowm = mat("yellow", "#f2c14e", 0.6)
white = mat("white", "#f4f1ea", 0.7)
def emis(name, hexcol, s):
    return mat(name, hexcol, 0.4, emit=s)
NEON = [emis("neonC", "#3ff0ff", 6), emis("neonP", "#ff4fd8", 6), emis("neonY", "#ffd84a", 5), emis("neonR", "#ff4a4a", 5)]
SHOP = emis("shopglow", "#ffd9a0", 3.0)
LAMPH = emis("lamphead", "#ffd9a0", 10.0)
SIG_AV = [emis("sigav", "#40ff70", 8.0)]; SIG_CS = [emis("sigcs", "#ff3030", 8.0)]
def set_emit(m, s, col=None):
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = s
    if col: b.inputs["Emission Color"].default_value = (*col, 1)

# ---------------------------------------------------------------- layout constants
AVH, SW = 11.0, 7.0          # avenue half width, sidewalk width
CSY, CSH = 48.0, 8.0         # main cross street centre / half width
CROSS = [(-100.0, 6.0), (CSY, CSH), (212.0, 6.0)]
YA, YB = -260.0, 700.0
CAM = (2.5, -38.0, 78.0)
TGT = (0.0, 66.0, 0.0)

box((0, 200, -0.06), (1400, 1600, 0.1), asph_wet, bev=0)          # ground
def both_asph(cx, cy, sx, sy, z=0.0):
    box((cx, cy, z), (sx, sy, 0.1), asph_wet, bev=0, grp="asph")
    box((cx, cy, z), (sx, sy, 0.1), asph_dry, bev=0, grp="asph_old")
both_asph(0, (YA + YB) / 2, 2 * AVH, YB - YA)
for i, (cy, h) in enumerate(CROSS):
    both_asph(0, cy, 1400, 2 * h, z=-0.012)
# sidewalks + curbs
def swbox(x0, x1, y0, y1):
    box(((x0 + x1) / 2, (y0 + y1) / 2, 0.08), (x1 - x0, y1 - y0, 0.16), walkc, bev=0)
for s in (-1, 1):
    edges = [YA] + sum([[cy - h, cy + h] for cy, h in CROSS], []) + [YB]
    for k in range(0, len(edges), 2):
        y0, y1 = edges[k], edges[k + 1]
        x0, x1 = sorted((s * AVH, s * (AVH + SW)))
        swbox(x0, x1, y0, y1)
        box((s * (AVH + 0.06), (y0 + y1) / 2, 0.09), (0.14, y1 - y0, 0.18), curbm, bev=0)
    for cy, h in CROSS:
        for side in (-1, 1):
            y0, y1 = sorted((cy + side * h, cy + side * (h + SW)))
            x0, x1 = sorted((s * (AVH + SW), s * 700))
            swbox(x0, x1, y0, y1)
# markings
def lbox(loc, size, m=None, rot=(0, 0, 0)):
    box(loc, size, m or linem, rot=rot, bev=0, grp="lines"); box(loc, size, linem_old, rot=rot, bev=0, grp="lines_old")
def near_cross(y, pad): return any(abs(y - cy) < h + pad for cy, h in CROSS)
for y in range(int(YA), int(YB), 6):
    if near_cross(y, 8): continue
    for lx in (-7.25, -3.75, 3.75, 7.25): lbox((lx, y, 0.055), (0.15, 3.0, 0.02))
    for lx in (-0.18, 0.18): lbox((lx, y + 1.5, 0.055), (0.12, 6.0, 0.02), yellowm)
for cy, h in CROSS:
    for x in range(-300, 300, 6):
        if abs(x) < AVH + SW + 2: continue
        lbox((x, cy, 0.045), (3.0, 0.15, 0.02))
    for k in range(-10, 11):     # zebra across the avenue (south + north of the crossing)
        for side in (-1, 1):
            lbox((k * 1.0, cy + side * (h + 3.6), 0.055), (0.55, 4.6, 0.02))
    for side in (-1, 1):         # zebra across the cross street
        for k in range(-int(h) + 1, int(h)):
            lbox((side * (AVH + SW / 2), cy + k * 1.0, 0.045), (5.0, 0.55, 0.02))
    for side in (-1, 1):         # stop lines
        lbox((side * 5.5, cy - side * (h + 6.6), 0.055), (10.0, 0.4, 0.02))
        lbox((-side * (AVH + SW + 1.2), cy - side * h / 2, 0.045), (0.4, h, 0.02))

# ---------------------------------------------------------------- towers
BILL = []           # dicts: obj, mat(emission input), img node, slot kind, ads per era, phase
_IMG = {}
def img(name):
    if name not in _IMG: _IMG[name] = bpy.data.images.load(os.path.join(HERE, "ads", name + ".png"))
    return _IMG[name]
def _plane_mesh():
    if "plane" in _MESH: return _MESH["plane"]
    me = bpy.data.meshes.new("plane")
    me.from_pydata([(-0.5, 0, -0.5), (0.5, 0, -0.5), (0.5, 0, 0.5), (-0.5, 0, 0.5)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new();
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.update(); _MESH["plane"] = me
    return me
def billboard(cx, cy, cz, w, h, rotz, kind):
    m = bpy.data.materials.new("bb"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    it = nt.nodes.new("ShaderNodeTexImage"); it.image = img("dead"); it.interpolation = 'Linear'
    nt.links.new(it.outputs["Color"], b.inputs["Emission Color"]); nt.links.new(it.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35; b.inputs["Emission Strength"].default_value = 3.0
    o = bpy.data.objects.new("bb", _plane_mesh()); sc.collection.objects.link(o)
    o.data.materials.clear() if False else None
    o.location = (cx, cy, cz); o.rotation_euler = (0, 0, rotz); o.scale = (w, 1, h)
    if not o.material_slots: o.data.materials.append(None) if len(o.data.materials) == 0 else None
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    # frame + vines (100 years), aligned with the screen
    ux, uy = math.cos(rotz), math.sin(rotz)          # width direction
    nx, ny = math.sin(rotz), -math.cos(rotz)         # outward normal (plane faces local -y)
    box((cx - nx * 0.3, cy - ny * 0.3, cz), (w + 0.8, 0.5, h + 0.8), mat("bbframe", "#18181c", 0.5), rot=(0, 0, rotz), bev=0.05)
    for k in range(random.randint(3, 6)):
        vw, vh = random.uniform(0.15, 0.45) * w, random.uniform(0.3, 1.0) * h
        off = random.uniform(-0.5, 0.5) * (w - vw)
        box((cx + ux * off + nx * 0.25, cy + uy * off + ny * 0.25, cz + h / 2 - vh / 2 + 0.3), (vw, 0.35, vh), ivy, rot=(0, 0, rotz), bev=0.1, grp="hund")
    d = dict(obj=o, mat=b, node=it, kind=kind, ph=random.uniform(0, 6.28), sw=random.uniform(1.8, 3.2))
    BILL.append(d); return d

WIDE_ADS = ["zappo", "luma", "noodle", "skyline", "byte", "speedster"]
TALL_ADS = ["zappo_t", "luma_t", "glow_t", "musical_t", "byte_t", "skyline_t"]
SQ_ADS = ["noodle_sq", "zappo_sq", "glow_sq"]

def tower(x0, x1, y0, y1, H, facade_dir=None, ads=False):
    """facade_dir: (+1/-1, 'x') street-facing side for billboards"""
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    P = random.uniform(12, 22)
    box((cx, cy, P / 2), (w, d, P), random.choice(PODIUM), bev=0.08)
    box((cx, cy, P + 0.3), (w + 0.4, d + 0.4, 0.6), roofcap, bev=0.05)
    ins = random.uniform(1.5, 4.0)
    tm = random.choice(TOWERS)
    z = P
    tiers = [H] if random.random() < 0.5 else [H * 0.7, H]
    for i, top in enumerate(tiers):
        iw, id_ = w - 2 * ins * (i + 1), d - 2 * ins * (i + 1)
        if iw < 6 or id_ < 6 or top <= z + 4: break
        box((cx, cy, (z + top) / 2), (iw, id_, top - z), tm, bev=0.1)
        box((cx, cy, top + 0.4), (iw + 0.5, id_ + 0.5, 0.8), roofcap, bev=0.05)
        if random.random() < 0.35:   # neon edge lines
            nm = random.choice(NEON)
            for sx in (-1, 1):
                box((cx + sx * (iw / 2 + 0.05), cy - id_ / 2 - 0.05, (z + top) / 2), (0.18, 0.18, top - z), nm, bev=0, grp="neon")
        z = top
    if random.random() < 0.5:
        cyl((cx + random.uniform(-w / 5, w / 5), cy + random.uniform(-d / 5, d / 5), z + 3.0), 1.8, 4.5, mat("tank", "#7a5a40", 0.8), v=10)
    # street-level shop glow on the street faces
    if facade_dir:
        s, ax = facade_dir
        if ax == 'x':
            box((cx - s * (w / 2 + 0.06), cy, 2.6), (0.12, d - 1.5, 3.4), SHOP, bev=0, grp="shops")
            box((cx - s * (w / 2 + 1.0), cy, 4.6), (2.0, d - 1.5, 0.3), mat("canopy", "#2a2a30", 0.5), bev=0.03)
        else:
            box((cx, cy - s * (d / 2 + 0.06), 2.6), (w - 1.5, 0.12, 3.4), SHOP, bev=0, grp="shops")
    if ads and facade_dir:
        s, ax = facade_dir
        if ax == 'x' and not (60 < y0 < 72):
            # blade screens: hinged on the facade, angled to face up the street (toward the camera)
            fx = cx - s * w / 2
            ang = 0.62
            rz = -s * ang
            ux = math.cos(rz)
            for col in range(1 if d < 20 else 2):
                yb = y0 + 3 + col * 11 + random.uniform(-1, 1)
                if yb > y1 - 6: break
                zc = random.uniform(6.5, 9.5); n_ = 0
                while zc < min(P + 26, 52) and n_ < 3:
                    n_ += 1
                    kind = random.choice(["tall", "tall", "sq", "wide"])
                    if kind == "tall": bw = random.uniform(5.0, 6.2); bh = bw * 2
                    elif kind == "sq": bw = random.uniform(5.5, 7.0); bh = bw
                    else: bw = random.uniform(7.0, 8.0); bh = bw / 2
                    hx = (bw / 2) * abs(ux)
                    billboard(fx - s * (hx + 0.3), yb + (bw / 2) * abs(math.sin(rz)), zc + bh / 2, bw, bh, rz, kind)
                    zc += bh + random.uniform(1.2, 3.5)
        elif ax == 'y':
            L = w; zc = 7.5
            while zc < min(P + 30, 55):
                kind = random.choice(["wide", "wide", "tall", "sq"]) if L > 14 else random.choice(["tall", "sq"])
                if kind == "wide": bw = min(L - 3, random.uniform(14, 22)); bh = bw / 2
                elif kind == "tall": bw = random.uniform(7, 9); bh = bw * 2
                else: bw = min(L - 3, random.uniform(9, 12)); bh = bw
                off = random.uniform(-0.5, 0.5) * (L - bw - 2)
                face = d / 2 if zc < P else d / 2 - ins
                billboard(cx + off, cy - s * (face + 0.45), zc + bh / 2, bw, bh, 0.0 if s > 0 else math.pi, kind)
                zc += bh + random.uniform(1.0, 3.0)

random.seed(8)
DEPTH = 32.0
for s in (-1, 1):
    x0 = s * (AVH + SW + 0.5); x1 = s * (AVH + SW + 0.5 + DEPTH)
    xa, xb = sorted((x0, x1))
    bands = [(-94, CSY - CSH - SW - 0.5), (CSY + CSH + SW + 0.5, 205.5), (219.5, 420)]
    for bi, (ya, yb) in enumerate(bands):
        y = ya
        while y < yb - 6:
            wy = min(random.uniform(16, 28), yb - y)
            near = 8 < (y + wy / 2) < 150
            if bi == 0: H = random.uniform(38, 78)
            elif bi == 1: H = random.uniform(80, 190)
            else: H = random.uniform(60, 160)
            tower(xa, xb, y, y + wy - 0.6, H, facade_dir=(s, 'x'), ads=near and bi < 2)
            y += wy
    # buildings along the cross street frontage, beyond the avenue row
    x = abs(x1) + 0.6
    while x < 200:
        wx = random.uniform(18, 30)
        xa2, xb2 = sorted((s * x, s * (x + wx - 0.6)))
        tower(xa2, xb2, CSY + CSH + SW + 0.5, CSY + CSH + SW + 0.5 + 30, random.uniform(90, 200), facade_dir=(1, 'y'), ads=x < 90)
        tower(xa2, xb2, CSY - CSH - SW - 0.5 - 30, CSY - CSH - SW - 0.5, random.uniform(40, 90), facade_dir=None)
        x += wx
# far skyline filler
for k in range(70):
    x = random.choice((-1, 1)) * random.uniform(55, 260); y = random.uniform(120, 650)
    if abs(x) < 52: continue
    w_ = random.uniform(20, 40); H = random.uniform(70, 240)
    box((x, y, H / 2), (w_, w_, H), random.choice(TOWERS), bev=0.1)
# giant screens facing the camera on the two north corner buildings (above the crossing)
NEWS = billboard(-22.0, CSY + CSH + SW + 0.5 - 0.5, 26.0, 14.0, 7.0, 0.0, "news")
COUNT = billboard(22.0, CSY + CSH + SW + 0.5 - 0.5, 24.0, 14.0, 7.0, 0.0, "count")
for d_ in (NEWS, COUNT): d_["obj"].location.y -= 0.6

# ---------------------------------------------------------------- street furniture
LAMP_POS = []
for s in (-1, 1):
    for y in range(-90, 400, 16):
        if near_cross(y, 3): continue
        box((s * (AVH + 0.8), y, 3.5), (0.22, 0.22, 7.0), lampm)
        box((s * (AVH - 0.3), y, 7.0), (2.4, 0.18, 0.18), lampm)
        box((s * (AVH - 1.3), y, 6.85), (0.7, 0.4, 0.2), LAMPH, bev=0, grp="lamps")
        LAMP_POS.append((s * (AVH - 1.3), y, 6.4))
LIGHTS = []
for (x, y, z) in LAMP_POS:
    if -40 < y < 190:
        L_ = bpy.data.lights.new("lamp", 'POINT'); L_.energy = 1500; L_.color = (1.0, 0.72, 0.42); L_.shadow_soft_size = 0.4
        o = bpy.data.objects.new("lamp", L_); sc.collection.objects.link(o); o.location = (x, y, z); LIGHTS.append(L_)
for sx in (-1, 1):            # traffic lights on the four corners
    for sy in (-1, 1):
        px, py = sx * (AVH + 0.9), CSY + sy * (CSH + 0.9)
        box((px, py, 3.0), (0.25, 0.25, 6.0), lampm)
        box((px - sx * 3.0, py, 6.0), (6.0, 0.2, 0.2), lampm)
        box((px - sx * 5.5, py, 5.4), (0.5, 0.5, 1.4), mat("sighouse", "#202024", 0.5), bev=0.05)
        box((px - sx * 5.5, py - sy * 0.27, 5.4), (0.32, 0.05, 0.32), SIG_AV[0], bev=0, grp="lamps")
        box((px, py - sy * 2.5, 5.4), (0.5, 0.5, 1.4), mat("sighouse", "#202024", 0.5), bev=0.05)
        box((px - sx * 0.27, py - sy * 2.5, 5.4), (0.05, 0.32, 0.32), SIG_CS[0], bev=0, grp="lamps")

# ---------------------------------------------------------------- vehicles
def _taxi_parts():
    cm = mat("taxi", "#f5c518", 0.3)
    box((0, 0, 0.62), (1.85, 4.6, 0.65), cm, bev=0.08)
    box((0, -0.1, 1.2), (1.65, 2.4, 0.55), glassm, bev=0.05)
    box((0, -0.1, 1.5), (1.67, 2.3, 0.08), cm, bev=0.03)
    box((0, -0.1, 1.68), (0.9, 0.3, 0.3), emis("taxisign", "#fff3c0", 2.0), bev=0.03)
    box((0.94, 0, 0.62), (0.03, 3.8, 0.12), mat("checker", "#1a1a1a", 0.5), bev=0)
    box((-0.94, 0, 0.62), (0.03, 3.8, 0.12), mat("checker", "#1a1a1a", 0.5), bev=0)
    box((0, 2.32, 0.7), (1.3, 0.04, 0.15), emis("hl", "#fff4d6", 6.0), bev=0)
    box((0, -2.32, 0.7), (1.3, 0.04, 0.15), emis("tl", "#ff2a2a", 5.0), bev=0)
    for dx in (-0.86, 0.86):
        for dy in (-1.45, 1.45): cyl((dx, dy, 0.36), 0.36, 0.28, tirem, rot=(0, math.radians(90), 0))
def _car2_parts(col):
    cm = mat("car" + col, col, 0.28)
    box((0, 0, 0.62), (1.8, 4.3, 0.65), cm, bev=0.08)
    box((0, -0.15, 1.2), (1.6, 2.2, 0.55), glassm, bev=0.05)
    box((0, -0.15, 1.5), (1.62, 2.1, 0.08), cm, bev=0.03)
    box((0, 2.17, 0.7), (1.3, 0.04, 0.15), emis("hl", "#fff4d6", 6.0), bev=0)
    box((0, -2.17, 0.7), (1.3, 0.04, 0.15), emis("tl", "#ff2a2a", 5.0), bev=0)
    for dx in (-0.85, 0.85):
        for dy in (-1.35, 1.35): cyl((dx, dy, 0.36), 0.36, 0.28, tirem, rot=(0, math.radians(90), 0))
def _citybus_parts(col):
    bm_ = mat("bus" + col, col, 0.35); L = 12.0
    box((0, 0, 1.75), (2.55, L, 2.9), bm_, bev=0.12)
    box((0, 0, 2.35), (2.6, L - 1.0, 1.0), emis("buswin2", "#ffe8b8", 1.2), bev=0.02)
    box((0, 0, 3.25), (2.3, L - 0.6, 0.12), mat("busroof", "#e8e3d8", 0.6), bev=0.02)
    box((0, L / 2 + 0.02, 0.9), (1.6, 0.04, 0.2), emis("hl", "#fff4d6", 6.0), bev=0)
    box((0, L / 2 + 0.02, 3.0), (1.8, 0.05, 0.35), emis("busdest", "#ffb030", 3.0), bev=0)
    for dy in (-L / 2 + 2.0, L / 2 - 2.0):
        for dx in (-1.2, 1.2): cyl((dx, dy, 0.5), 0.5, 0.3, tirem, rot=(0, math.radians(90), 0))
    for side in (-1, 1):
        for j in range(9):
            y = -L / 2 + 1.0 + j * (L - 2.0) / 8
            box((side * 1.3, y, 2.3), (0.1, 0.45, 0.45), random.choice(["sk0", "sk1", "sk2", "sk3"]) and mat("skx%d" % (j % 4), ["#f1c7a5", "#e2a97f", "#c68a5e", "#8d5a3b"][j % 4], 0.6), bev=0.02)
CARCOL2 = ["#d94c3d", "#3f78c4", "#2b2f36", "#f4f1ea", "#9aa3ab", "#5aa07a", "#7a5ac4", "#1f2f4a"]
VMESH = {"taxi": compound(_taxi_parts)}
for c in CARCOL2: VMESH["car" + c] = compound(_car2_parts, c)
VMESH["busB"] = compound(_citybus_parts, "#2f6fd0"); VMESH["busR"] = compound(_citybus_parts, "#d0362f")

LANES = []   # axis, sign, fixed coord, stop_s, kind('av'/'cs')
for x in (2.0, 5.5, 9.0): LANES.append(("y", 1, x, CSY - CSH - 7.0, "av"))
for x in (-2.0, -5.5, -9.0): LANES.append(("y", -1, x, -(CSY + CSH + 7.0), "av"))
for y in (CSY - 6.0, CSY - 2.2): LANES.append(("x", 1, y, -(AVH + SW + 1.2), "cs"))
for y in (CSY + 2.2, CSY + 6.0): LANES.append(("x", -1, y, -(AVH + SW + 1.2), "cs"))
def green(kind, t):
    if kind == "av": return t < T_AVRED
    return t >= T_CSGREEN
VEH = []      # dict(obj, lane, L, traj{frame:(s,v)})
R = random.Random(21)
for li, (ax, sg, fc, stop_s, kind) in enumerate(LANES):
    s = -260.0 if kind == "av" else -320.0
    lim = 330.0 if kind == "av" else stop_s - 1.0
    cars = []
    while s < lim:
        r = R.random()
        if kind == "av" and abs(fc) > 8 and r < 0.12: typ, L = R.choice(["busB", "busR"]), 12.0
        elif r < 0.5: typ, L = "taxi", 4.6
        else: typ, L = "car" + R.choice(CARCOL2), 4.3
        cars.append(dict(typ=typ, L=L, s=s, v=(8.5 if kind == "av" else 0.0)))
        s += L + (R.uniform(3.0, 9.0) if kind == "av" else R.uniform(1.6, 2.6))
    cars.sort(key=lambda c: -c["s"])
    for c in cars:
        o = obj(VMESH[c["typ"]], (0, 0, -500), name="veh")
        VEH.append(dict(obj=o, lane=li, L=c["L"], s=c["s"], v=c["v"], traj={}))
# IDM simulation from t=-3 to the vanish
V0, TH, S0, AMAX, BCOMF = 11.0, 1.1, 2.2, 1.8, 2.6
def sim():
    dt = 1.0 / FPS; t = -3.0
    bylane = {}
    for V in VEH: bylane.setdefault(V["lane"], []).append(V)
    for li in bylane: bylane[li].sort(key=lambda V: -V["s"])
    while t <= T_VANISH + 0.01:
        f = int(round(t * FPS)) + 1
        # gridlock guard (only from t=10 so already-approved frames 1-240 stay identical):
        # cross traffic waits at the box edge while avenue cars are still stuck inside it
        box_busy = t >= 10.0 and any(abs(V["s"] * LANES[V["lane"]][1] - CSY) < CSH + 2.6 for li2, vs2 in bylane.items()
                                     if LANES[li2][4] == "av" for V in vs2)
        for li, vs in bylane.items():
            ax, sg, fc, stop_s, kind = LANES[li]
            g = green(kind, t)
            for i, V in enumerate(vs):
                front = V["s"] + V["L"] / 2
                gap, vl = 1e9, V0
                if i > 0:
                    P = vs[i - 1]; gap = (P["s"] - P["L"] / 2) - front; vl = P["v"]
                if box_busy and kind == "cs" and front < -(AVH + 0.3):
                    dbox = -(AVH + 0.3) - front
                    if dbox < gap: gap, vl = max(0.1, dbox), 0.0
                if not g and front < stop_s + 0.5:
                    dstop = stop_s - front
                    if dstop > V["v"] ** 2 / (2 * 4.0) - 0.5 and dstop < gap:
                        gap, vl = max(0.1, dstop), 0.0
                ss = S0 + V["v"] * TH + V["v"] * (V["v"] - vl) / (2 * math.sqrt(AMAX * BCOMF))
                a = AMAX * (1 - (V["v"] / V0) ** 4 - (ss / max(gap, 0.1)) ** 2)
                V["v"] = max(0.0, V["v"] + max(-7.0, a) * dt)
                V["s"] += V["v"] * dt
                V["traj"][f] = (V["s"], V["v"])
        t += dt
sim()
def veh_xyh(V, s):
    ax, sg, fc, stop_s, kind = LANES[V["lane"]]
    if ax == "y": return fc, sg * s, (0.0 if sg > 0 else math.pi)
    return sg * s, fc, (-math.pi / 2 if sg > 0 else math.pi / 2)
F_VAN = int(round(T_VANISH * FPS)) + 1
def in_view(x, y): return -30 < y < 175 and abs(x) < 70 + max(0, y) * 0.35
VIS_VEH = [V for V in VEH if in_view(*veh_xyh(V, V["traj"][F_VAN][0])[:2])]
VIS_VEH.sort(key=lambda V: math.hypot(*veh_xyh(V, V["traj"][F_VAN][0])[:2]) - 0 * V["L"])
PUFFS = [obj(compound(lambda: ico((0, 0, 0), 1.0, puffm)), (0, 0, -500), name="puff") for _ in range(len(VIS_VEH))]

# ---------------------------------------------------------------- people, riders, animals
SKIN = [mat("sk%d" % i, h, 0.6) for i, h in enumerate(["#f1c7a5", "#e2a97f", "#c68a5e", "#8d5a3b", "#5e3a26"])]
SHIRT = [mat("sh%d" % i, h, 0.8) for i, h in enumerate(["#3f7fc4", "#d94c3d", "#f2c14e", "#5aa07a", "#f4f1ea", "#8d6cc4",
                                                          "#e87f3a", "#2f5d50", "#e8b7c8", "#1f2f4a", "#ff5fa2", "#30c0c0"])]
PANTS = [mat("pa%d" % i, h, 0.85) for i, h in enumerate(["#2d3550", "#3a3a3a", "#6b5a44", "#4a5a3a", "#22262e", "#7a3040"])]
HAIR = [mat("ha%d" % i, h, 0.7) for i, h in enumerate(["#1b1b1b", "#3b2618", "#6b4a2b", "#c9a36b", "#a0a0a0"])]
shoem = mat("shoe", "#2a1f1a", 0.6)
S = 1.35
_PM = {}
def pmesh(kind, *ms):
    key = (kind,) + tuple(m.name for m in ms)
    if key in _PM: return _PM[key]
    def fn():
        if kind == "torso": box((0, 0, 1.25 * S), (0.56 * S, 0.34 * S, 0.66 * S), ms[0], bev=0.04)
        elif kind == "head":
            box((0, 0, 0), (0.46 * S, 0.44 * S, 0.46 * S), ms[0], bev=0.03)
            box((0, 0.03 * S, 0.25 * S), (0.5 * S, 0.48 * S, 0.12 * S), ms[1], bev=0.03)
            box((0, 0.22 * S, 0.05 * S), (0.48 * S, 0.07 * S, 0.34 * S), ms[1], bev=0.02)
        elif kind == "leg":
            box((0, 0, -0.44 * S), (0.22 * S, 0.26 * S, 0.88 * S), ms[0], bev=0.03)
            box((0, -0.06 * S, -0.88 * S), (0.24 * S, 0.36 * S, 0.1 * S), shoem, bev=0.02)
        elif kind == "arm":
            box((0, 0, -0.34 * S), (0.16 * S, 0.18 * S, 0.68 * S), ms[0], bev=0.03)
            box((0, 0, -0.72 * S), (0.15 * S, 0.15 * S, 0.12 * S), ms[1], bev=0.02)
    _PM[key] = compound(fn); return _PM[key]
def make_person():
    sk, sh, pa, ha = random.choice(SKIN), random.choice(SHIRT), random.choice(PANTS), random.choice(HAIR)
    r = obj(pmesh("torso", sh), (0, 0, -500), name="p")
    hd = obj(pmesh("head", sk, ha), (0, 0, 1.86 * S), r)
    legs = [obj(pmesh("leg", pa), (sx * S, 0, 0.92 * S), r) for sx in (-0.14, 0.14)]
    arms = [obj(pmesh("arm", sh, sk), (sx * S, 0, 1.5 * S), r) for sx in (-0.36, 0.36)]
    return dict(root=r, head=hd, legs=legs, arms=arms)
random.seed(31)
NP = 300
PEOPLE = [make_person() for _ in range(NP)]

def _bike_parts(col):
    fm = mat("bikef" + col, col, 0.4)
    for dy in (-0.55, 0.55): cyl((0, dy, 0.36), 0.36, 0.06, tirem, rot=(0, math.radians(90), 0), v=14)
    box((0, 0, 0.62), (0.08, 1.1, 0.08), fm, bev=0); box((0, -0.15, 0.48), (0.08, 0.08, 0.5), fm, bev=0)
    box((0, 0.5, 0.85), (0.6, 0.06, 0.06), lampm, bev=0)
def _scooter_parts():
    box((0, 0, 0.12), (0.22, 1.0, 0.06), mat("scdeck", "#2a2a2a", 0.5), bev=0.01)
    box((0, 0.45, 0.6), (0.06, 0.06, 1.0), mat("scpole", "#30c0c0", 0.4), bev=0)
    box((0, 0.45, 1.1), (0.5, 0.06, 0.06), lampm, bev=0)
    for dy in (-0.42, 0.42): cyl((0, dy, 0.09), 0.09, 0.05, tirem, rot=(0, math.radians(90), 0))
def _skate_parts():
    box((0, 0, 0.1), (0.25, 0.85, 0.04), mat("skdeck", "#e8b04a", 0.5), bev=0.01)
    for dy in (-0.3, 0.3): box((0, dy, 0.05), (0.22, 0.06, 0.06), tirem, bev=0)
RMESH = {("bike", c): compound(_bike_parts, c) for c in ["#c8453b", "#3f78c4", "#f2c14e", "#2f8f6a", "#ff5fa2"]}
RMESH[("scooter",)] = compound(_scooter_parts); RMESH[("skate",)] = compound(_skate_parts)
def make_rider(kind):
    key = ("bike", random.choice(["#c8453b", "#3f78c4", "#f2c14e", "#2f8f6a", "#ff5fa2"])) if kind == "bike" else (kind,)
    r = obj(RMESH[key], (0, 0, -500), name=kind)
    P = make_person(); P["root"].parent = r
    if kind == "bike":
        P["root"].location = (0, -0.2, -0.25)
        for a in P["arms"]: a.rotation_euler = (math.radians(-55), 0, 0)
    else:
        P["root"].location = (0, 0, 0.0)
        for a in P["arms"]: a.rotation_euler = (math.radians(-40 if kind == "scooter" else 0), 0, 0)
    P["root"].rotation_euler = (0, 0, math.pi)
    return dict(root=r, rider=P, kind=kind)
RIDERS = [make_rider("bike") for _ in range(50)] + [make_rider("scooter") for _ in range(14)] + [make_rider("skate") for _ in range(12)]
_st = random.getstate(); random.seed(99)          # extra riders without disturbing the rest of the random stream
RIDERS += [make_rider("bike") for _ in range(30)] + [make_rider("scooter") for _ in range(8)] + [make_rider("skate") for _ in range(6)]
BLIGHT = compound(lambda: [box((0, 0.62, 0.85), (0.22, 0.08, 0.14), emis("bikehl", "#fff6dc", 12.0), bev=0),
                           box((0, -0.62, 0.7), (0.18, 0.06, 0.1), emis("biketl", "#ff2a2a", 10.0), bev=0)])
for R_ in RIDERS:
    R_["light"] = obj(BLIGHT, (0, 0, 0), R_["root"], name="blight")
random.setstate(_st)

def _hat_parts(c):
    cyl((0, 0, 0.03), 0.32, 0.04, mat("hat" + c, c, 0.7), v=14); cyl((0, 0, 0.14), 0.2, 0.22, mat("hat" + c, c, 0.7), v=14)
def _bag_parts(c):
    box((0, 0, 0.18), (0.6, 0.25, 0.36), mat("bag" + c, c, 0.7), bev=0.04)
    box((0, 0, 0.42), (0.4, 0.05, 0.12), mat("bag" + c, c, 0.7), bev=0.01)
DROPS = []
for k in range(110):
    c = random.choice(["#2b2b2b", "#6b4a2b", "#b03a3a", "#3a5a8a", "#c9a36b"])
    me = compound(_hat_parts, c) if k % 2 else compound(_bag_parts, c)
    DROPS.append(obj(me, (0, 0, -500), name="drop"))

def _deer_body():
    br = mat("deer", "#8a5a36", 0.8); lt = mat("deerlt", "#d9b48a", 0.8)
    box((0, 0, 1.2), (0.55, 1.5, 0.6), br, bev=0.06); box((0, -0.05, 1.0), (0.45, 1.2, 0.2), lt, bev=0.04)
    box((0, 0.85, 1.65), (0.28, 0.35, 0.7), br, rot=(0.5, 0, 0), bev=0.04)
    box((0, 1.1, 2.0), (0.3, 0.55, 0.3), br, bev=0.04); box((0, 1.38, 1.95), (0.16, 0.06, 0.12), mat("nose", "#1a1a1a", 0.5), bev=0)
    for sx in (-1, 1):
        box((sx * 0.25, 0.95, 2.45), (0.05, 0.05, 0.5), lt, rot=(0, sx * 0.3, 0), bev=0)
        box((sx * 0.35, 1.0, 2.6), (0.25, 0.05, 0.05), lt, bev=0)
    box((0, -0.8, 1.35), (0.15, 0.12, 0.25), lt, bev=0.02)
def _deer_leg():
    box((0, 0, -0.45), (0.12, 0.12, 0.9), mat("deer", "#8a5a36", 0.8), bev=0.02)
DEER_B, DEER_L = compound(_deer_body), compound(_deer_leg)
DEER = []
for k in range(4):
    r = obj(DEER_B, (0, 0, -500), name="deer")
    legs = [obj(DEER_L, (sx * 0.2, sy * 0.6, 0.95), r) for sy in (-1, 1) for sx in (-1, 1)]
    DEER.append(dict(root=r, legs=legs))
def _bird_body(): box((0, 0, 0), (0.22, 0.6, 0.18), mat("bird", "#2a2a30", 0.6), bev=0.03)
def _bird_wing(): box((0.45, 0, 0), (0.9, 0.3, 0.04), mat("bird", "#2a2a30", 0.6), bev=0)
BIRD_B, BIRD_W = compound(_bird_body), compound(_bird_wing)
BIRDS = []
for k in range(18):
    r = obj(BIRD_B, (0, 0, -500), name="bird")
    w1 = obj(BIRD_W, (0.08, 0, 0), r); w2 = obj(BIRD_W, (-0.08, 0, 0), r); w2.scale = (-1, 1, 1)
    BIRDS.append(dict(root=r, w=(w1, w2), ph=random.uniform(0, 6), sp=random.uniform(9, 14), z=random.uniform(18, 45),
                      y=random.uniform(20, 130), dirn=random.choice((-1, 1)), x0=random.uniform(-60, 60)))
LEAFM = [mat("leafo", "#e08a2a", 0.8), mat("leafy", "#e8c040", 0.8), mat("leafg", "#7fae4f", 0.8)]
LEAF_MESH = [compound(lambda m=m: box((0, 0, 0), (0.7, 0.45, 0.04), m, bev=0)) for m in LEAFM]
LEAVES = [dict(o=obj(random.choice(LEAF_MESH), (0, 0, -500), name="leaf"), x=random.uniform(-25, 25), y=random.uniform(-5, 110),
               ph=random.random(), sp=random.uniform(0.12, 0.22)) for _ in range(90)]

# trees (movable so they sway)
def _tree_parts(k):
    box((0, 0, 1.4), (0.35, 0.35, 2.8), trunk)
    lm = blossom if k == 4 else leafs[k]
    ico((0, 0, 3.6), 1.8, lm, (1, 1, 0.95)); ico((0.6, -0.5, 4.6), 1.1, lm, rot=(0.3, 0, 0.7)); ico((-0.7, 0.4, 4.2), 1.0, lm, rot=(0.2, 0, 1.4))
TREE_MESH = [compound(_tree_parts, k) for k in range(5)]
TREES = []   # dict(o, era set, ph)
def dyn_tree(x, y, s, eras, z0=0.0, k=None):
    o = obj(TREE_MESH[random.randrange(5) if k is None else k], (x, y, z0), name="tree"); o.scale = (s, s, s)
    o.rotation_euler = (0, 0, random.uniform(0, 6.28))
    TREES.append(dict(o=o, eras=eras, ph=random.uniform(0, 6.28), base=(x, y, z0), rz=o.rotation_euler.z))

# ---------------------------------------------------------------- era dressing
random.seed(44)
# YEAR: cracks + weeds
crackm = mat("crack", "#121214", 0.95)
tuft = [mat("tuft1", "#7fa84a", 0.95), mat("tuft2", "#9cbc55", 0.95), mat("tuft3", "#6a9a3e", 0.95)]
def crack_line(x, y, n, ang, grp="year"):
    for k in range(n):
        ang += random.uniform(-0.7, 0.7); L = random.uniform(1.2, 3.0)
        nx, ny = x + math.cos(ang) * L, y + math.sin(ang) * L
        box(((x + nx) / 2, (y + ny) / 2, 0.062 + 0.001 * k), (L, 0.16, 0.02), crackm, rot=(0, 0, ang), bev=0, grp=grp)
        if random.random() < 0.75:
            for j in range(random.randint(1, 4)):
                cyl((nx + random.uniform(-0.5, 0.5), ny + random.uniform(-0.5, 0.5), 0.3), random.uniform(0.3, 0.7),
                    random.uniform(0.5, 1.1), random.choice(tuft), v=5, r2=0.05, grp=grp)
        x, y = nx, ny
for k in range(170):
    if random.random() < 0.6: x, y = random.uniform(-10.5, 10.5), random.uniform(-30, 180)
    else: x, y = random.uniform(-90, 90), CSY + random.uniform(-7.5, 7.5)
    crack_line(x, y, random.randint(2, 6), random.uniform(0, 6.3))
for k in range(320):
    if random.random() < 0.5: s_ = random.choice((-1, 1)); x, y = s_ * random.uniform(9.8, 10.9), random.uniform(-30, 180)
    elif random.random() < 0.5: x, y = random.uniform(-90, 90), CSY + random.choice((-1, 1)) * random.uniform(6.6, 7.8)
    else: s_ = random.choice((-1, 1)); x, y = s_ * random.uniform(11.2, 17.8), random.uniform(-30, 180)
    cyl((x, y, 0.3), random.uniform(0.35, 0.8), random.uniform(0.5, 1.2), random.choice(tuft), v=5, r2=0.05, grp="year")
# soccer goals on the avenue south of the crossing
for gy, sgn in ((6.0, 1), (29.0, -1)):
    for gx in (-2.6, 2.6): box((gx, gy, 1.1), (0.15, 0.15, 2.2), white, bev=0, grp="year")
    box((0, gy, 2.2), (5.35, 0.15, 0.15), white, bev=0, grp="year")
    box((0, gy - sgn * 0.8, 1.1), (5.2, 0.04, 2.1), mat("net", "#d8d8d8", 0.9), bev=0, grp="year")
# WEEK: food stalls in the road
STALLS = [(-8.5, 12.0, 0), (8.0, 22.0, 0), (-8.0, 88.0, 0), (8.5, 100.0, 0), (-32.0, CSY - 5.5, 1), (30.0, CSY + 5.5, 1), (-55, CSY + 5.5, 1),
          (8.5, 0.0, 0), (-8.5, 26.0, 0), (8.0, 72.0, 0), (-8.5, 112.0, 0), (-22.0, CSY + 5.5, 1), (22.0, CSY - 5.5, 1), (8.5, 128.0, 0)]
UMB = [mat("umbR", "#d94c3d", 0.7), mat("umbY", "#f2c14e", 0.7), mat("umbB", "#3f78c4", 0.7), mat("umbG", "#2f8f6a", 0.7)]
for i, (x, y, rot) in enumerate(STALLS):
    rz = math.pi / 2 if rot else 0
    box((x, y, 0.55), (2.0, 3.2, 1.1) if not rot else (3.2, 2.0, 1.1), mat("cart", "#c9b79c", 0.7), bev=0.05, grp="week")
    box((x, y, 1.12), (2.1, 3.3, 0.06) if not rot else (3.3, 2.1, 0.06), mat("cartTop", "#8a5a3b", 0.6), bev=0.02, grp="week")
    box((x, y, 1.6), (0.08, 0.08, 1.4), lampm, bev=0, grp="week")
    cyl((x, y, 2.5), 2.0, 0.6, UMB[i % 4], v=8, r2=0.05, grp="week")
    box((x, y, 1.25), (1.6, 2.4, 0.2), emis("stallglow", "#ffd9a0", 2.0), bev=0, grp="week")
# TEN: tram rails, bike lanes, planters, cafe tables
box((0, (YA + YB) / 2, 0.065), (3.6, YB - YA, 0.03), mat("tramstrip", "#6f7a60", 0.9, tex="noise", hex2="#5f6a50", scale=1), bev=0, grp="ten")
for rx in (-0.72, 0.72): box((rx, (YA + YB) / 2, 0.12), (0.12, YB - YA, 0.08), railm, bev=0, grp="ten")
for s_ in (-1, 1):
    box((s_ * 2.9, (YA + YB) / 2, 0.06), (2.0, YB - YA, 0.03), redpaint, bev=0, grp="ten")
    for y in range(-80, 300, 9):
        if near_cross(y, 9): continue
        box((s_ * 8.6, y, 0.35), (3.6, 5.2, 0.7), mat("planter", "#9a7a5a", 0.8, tex="noise", hex2="#8a6a4a", scale=2), bev=0.05, grp="ten")
        box((s_ * 8.6, y, 0.72), (3.3, 4.9, 0.06), soil, bev=0, grp="ten")
        for j in range(4):
            ico((s_ * 8.6 + random.uniform(-1, 1), y - 1.8 + j * 1.2, 1.0), 0.55, random.choice(leafs + [blossom]), grp="ten")
CAFE = []
for x in list(range(-62, -20, 6)) + list(range(22, 64, 6)):
    for y in (CSY - 4.0, CSY + 1.0, CSY + 5.5):
        if random.random() < 0.25: continue
        cyl((x, y, 0.75), 0.6, 0.05, white, v=12, grp="ten"); box((x, y, 0.38), (0.08, 0.08, 0.75), lampm, bev=0, grp="ten")
        box((x, y, 1.5), (0.06, 0.06, 1.5), lampm, bev=0, grp="ten")
        cyl((x, y, 2.35), 1.5, 0.4, random.choice(UMB), v=8, r2=0.05, grp="ten")
        CAFE.append((x, y))
_RC = random.Random(123)      # cafe plaza inside the old intersection (own random stream)
CAFE2 = []
for sx in (-1, 1):
    for cx_ in (4.6, 8.4):
        for cy_ in (42.0, 46.6, 51.2, 55.0):
            x, y = sx * cx_, CSY - 6.5 + (cy_ - 42.0) * 1.0 + 0.5
            cyl((x, y, 0.75), 0.6, 0.05, white, v=12, grp="ten"); box((x, y, 0.38), (0.08, 0.08, 0.75), lampm, bev=0, grp="ten")
            box((x, y, 1.5), (0.06, 0.06, 1.5), lampm, bev=0, grp="ten")
            cyl((x, y, 2.35), 1.45, 0.4, _RC.choice(UMB), v=8, r2=0.05, grp="ten")
            CAFE2.append((x, y))
for k in range(10):     # string of warm lights over the plaza
    box((-10 + k * 2.2, CSY, 3.4), (0.35, 0.35, 0.35), emis("plazabulb", "#ffd9a0", 8.0), bev=0, grp="ten")
for k in range(16):    # flower beds in the old lanes of the cross street
    x = random.choice((-1, 1)) * random.uniform(20, 80)
    box((x, CSY - 7.0, 0.3), (4.0, 1.4, 0.6), mat("planter", "#9a7a5a", 0.8), bev=0.04, grp="ten")
    for j in range(3): ico((x - 1.2 + j * 1.2, CSY - 7.0, 0.8), 0.5, random.choice([blossom, mat("flY", "#f6d04d", 0.8), mat("flR", "#e0475b", 0.8)]), grp="ten")
for s_ in (-1, 1):     # trees in the lanes
    for y in range(-60, 260, 10):
        if near_cross(y, 9): continue
        dyn_tree(s_ * 5.6, y + (5 if s_ > 0 else 0), random.uniform(1.05, 1.35), "TH")
# HUNDRED: grass over everything, forest, ivy on podiums, a winding path with people living here
def hpath(y): return 4.2 * math.sin(y / 17.0)
y_ = -40.0
while y_ < 240:
    a_, b_ = hpath(y_), hpath(y_ + 2.0)
    box(((a_ + b_) / 2, y_ + 1.0, 0.28 + 0.003 * (int(y_) % 4)), (3.2, 2.3, 0.04), gravel, rot=(0, 0, -math.atan2(b_ - a_, 2.0)), bev=0, grp="hund")
    y_ += 2.0
box((0, CSY + 3.0, 0.27), (220, 2.8, 0.04), gravel, bev=0, grp="hund")
BLANKETS = []
for k, (bx_, by_) in enumerate([(-9.5, 8.0), (8.5, 22.0), (-8.0, 38.0), (9.0, 72.0), (-9.0, 96.0), (8.0, 118.0), (-30.0, CSY - 4.5), (32.0, CSY - 5.0)]):
    box((bx_, by_, 0.27), (3.2, 2.4, 0.04), random.choice(UMB + [mat("blkW", "#f4f1ea", 0.8)]), rot=(0, 0, random.uniform(-0.4, 0.4)), bev=0, grp="hund")
    BLANKETS.append((bx_, by_))
for i_, (cx, cy, sx, sy) in enumerate([(0, (YA + YB) / 2, 2 * (AVH + SW) + 0.4, YB - YA)] + [(0, cy, 1400, 2 * (h + SW)) for cy, h in CROSS]):
    box((cx, cy, 0.22 + 0.004 * i_), (sx, sy, 0.08), grass, bev=0, grp="hund")
for k in range(240):
    if random.random() < 0.6: x, y = random.uniform(-17, 17), random.uniform(-30, 260)
    else: x, y = random.uniform(-100, 100), CSY + random.uniform(-14, 14)
    if abs(x) < 3 and 30 < y < 70: continue     # keep a clearing where the deer cross
    if abs(x - hpath(y)) < 3.0 or abs(y - CSY - 3.0) < 2.5: continue
    if any(math.hypot(x - bx_, y - by_) < 3.5 for bx_, by_ in BLANKETS): continue
    dyn_tree(x, y, random.uniform(0.9, 1.7), "H", z0=0.2, k=None if random.random() > 0.08 else 4)
for k in range(260):
    x, y = random.uniform(-17, 17), random.uniform(-30, 200)
    ico((x, y, 0.45), random.uniform(0.4, 0.9), random.choice(leafs), (1, 1, 0.7), grp="hund")
for s_ in (-1, 1):
    for y in range(-90, 400, 7):
        if random.random() < 0.6:
            hh = random.uniform(4, 22)
            box((s_ * (AVH + SW + 0.6), y, hh / 2), (0.3, random.uniform(3, 6), hh), ivy, bev=0.1, grp="hund")

finalize_static()

# ---------------------------------------------------------------- light, world, camera
sun_d = bpy.data.lights.new("sun", 'SUN'); sun_d.energy = 2.2; sun_d.color = (1.0, 0.62, 0.38); sun_d.angle = math.radians(2)
sun = bpy.data.objects.new("sun", sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(80), 0, math.radians(-100))
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
wn = world.node_tree.nodes; wl = world.node_tree.links; bg = wn["Background"]
tc = wn.new("ShaderNodeTexCoord"); sep = wn.new("ShaderNodeSeparateXYZ"); ramp = wn.new("ShaderNodeValToRGB")
wl.new(tc.outputs["Generated"], sep.inputs[0]); wl.new(sep.outputs["Z"], ramp.inputs["Fac"])
cr = ramp.color_ramp
cr.elements[0].position = 0.0; cr.elements[0].color = (*srgb("#ff9a5c"), 1)
cr.elements[1].position = 0.35; cr.elements[1].color = (*srgb("#1e2a5a"), 1)
e = cr.elements.new(0.09); e.color = (*srgb("#d96a8a"), 1)
wl.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.55
fill_d = bpy.data.lights.new("fill", 'AREA'); fill_d.size = 60; fill_d.energy = 60000; fill_d.color = (0.55, 0.6, 1.0)
fill = bpy.data.objects.new("fill", fill_d); sc.collection.objects.link(fill); fill.location = (0, 50, 120)

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = CAM; cam.rotation_euler = (Vector(TGT) - Vector(CAM)).to_track_quat('-Z', 'Y').to_euler()
cam_d.lens = 30; cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 36; cam_d.clip_end = 3000

# ---------------------------------------------------------------- per-frame animation
FAR = (0, 0, -500)
FACE = math.pi
def hide(o): o.location = FAR
def set_person(P, x, y, heading, walk_ph=None, look=0.0, arms_up=0.0, z=0.0, bend=0.0, sit=False, kick=0.0, wave=0.0):
    r = P["root"]; r.location = (x, y, 0.16 + z); r.rotation_euler = (bend, 0, heading); r.scale = (1, 1, 1)
    if walk_ph is not None:
        s = math.sin(walk_ph)
        P["legs"][0].rotation_euler = (0.55 * s, 0, 0); P["legs"][1].rotation_euler = (-0.55 * s, 0, 0)
        P["arms"][0].rotation_euler = (-0.45 * s, 0, 0); P["arms"][1].rotation_euler = (0.45 * s, 0, 0)
    elif sit:
        P["legs"][0].rotation_euler = (-1.5, 0, 0); P["legs"][1].rotation_euler = (-1.5, 0, 0)
        P["arms"][0].rotation_euler = (-0.5 - wave, 0, 0); P["arms"][1].rotation_euler = (-0.3, 0, 0)
    else:
        P["legs"][0].rotation_euler = (kick, 0, 0); P["legs"][1].rotation_euler = (0, 0, 0)
        P["arms"][0].rotation_euler = (0, -2.4 * arms_up, 0); P["arms"][1].rotation_euler = (-wave, 2.4 * arms_up, 0)
    P["head"].rotation_euler = (0, 0, look)
def walk_seg(P, i, tl, x0, y0, x1, y1, sp, ph, loop=True):
    L = math.hypot(x1 - x0, y1 - y0)
    d = (ph * L + sp * tl) % L if loop else min(L, ph * L + sp * tl)
    u = d / L; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    hd = math.atan2(-(x1 - x0), (y1 - y0))
    moving = loop or d < L
    set_person(P, x, y, hd + FACE, walk_ph=(tl * sp * 3.3 + i) if moving else None, look=0 if moving else 0.4 * math.sin(tl + i))
    return x, y

RR = random.Random(77)
SIDEW = [(-(AVH + 1.6), -40, -(AVH + 1.6), 200), (-(AVH + 4.0), -40, -(AVH + 4.0), 200), (-(AVH + 6.0), -40, -(AVH + 6.0), 200),
         ((AVH + 1.6), -40, (AVH + 1.6), 200), ((AVH + 4.0), -40, (AVH + 4.0), 200), ((AVH + 6.0), -40, (AVH + 6.0), 200),
         (-120, CSY - CSH - 2.5, 120, CSY - CSH - 2.5), (-120, CSY - CSH - 5.0, 120, CSY - CSH - 5.0),
         (-120, CSY + CSH + 2.5, 120, CSY + CSH + 2.5), (-120, CSY + CSH + 5.0, 120, CSY + CSH + 5.0)]
ROADW = [(-9.0, -40, -9.0, 200), (-5.5, -40, -5.5, 200), (-2.0, -40, -2.0, 200), (2.0, -40, 2.0, 200), (5.5, -40, 5.5, 200),
         (9.0, -40, 9.0, 200), (-120, CSY - 6, 120, CSY - 6), (-120, CSY - 2, 120, CSY - 2), (-120, CSY + 2, 120, CSY + 2), (-120, CSY + 6, 120, CSY + 6)]
def plan(n, lanes, sp=(1.1, 1.6), jit=1.0):
    out = []
    for k in range(n):
        x0, y0, x1, y1 = RR.choice(lanes)
        if RR.random() < 0.5: x0, y0, x1, y1 = x1, y1, x0, y0
        o = RR.uniform(-jit, jit)
        if abs(x1 - x0) < 1: x0 += o; x1 += o
        else: y0 += o; y1 += o
        out.append((x0, y0, x1, y1, RR.uniform(*sp), RR.random()))
    return out
P_SIDE = plan(110, SIDEW)
# crossers: phase A crosses the cross street (on the side crosswalks), phase B crosses the avenue
CROSS_A = []
for k in range(46):
    sx = RR.choice((-1, 1)); x = sx * (AVH + RR.uniform(1.0, 6.0)); dirn = RR.choice((-1, 1))
    y0, y1 = (CSY - CSH - 1.5, CSY + CSH + 1.5) if dirn > 0 else (CSY + CSH + 1.5, CSY - CSH - 1.5)
    CROSS_A.append((x, y0, x, y1, RR.uniform(-4.0, 3.0), RR.uniform(1.5, 1.9)))      # x0,y0,x1,y1,start,speed
CROSS_B = []
for k in range(60):
    sy = RR.choice((-1, 1)); y = CSY + sy * (CSH + RR.uniform(1.6, 5.6)); dirn = RR.choice((-1, 1))
    x0, x1 = (-(AVH + 1.5), AVH + 1.5) if dirn > 0 else (AVH + 1.5, -(AVH + 1.5))
    CROSS_B.append((x0, y, x1, y, RR.uniform(T_AVRED + 0.7 - T_DAY, T_VANISH - T_DAY - 0.3), RR.uniform(1.4, 1.8)))
WAITERS = [(RR.choice((-1, 1)) * RR.uniform(AVH + 0.8, AVH + 6.5), CSY + RR.choice((-1, 1)) * RR.uniform(CSH + 0.8, CSH + 6.5)) for _ in range(40)]
# +1 HOUR
POUR = []
for k in range(235):
    if RR.random() < 0.65:     # avenue: step off the curb into the lanes
        sx = RR.choice((-1, 1)); ay = RR.uniform(-12, 98)
        a = (sx * RR.uniform(AVH + 0.8, AVH + 5.5), ay) if RR.random() < 0.6 else (sx * RR.uniform(5, 10), ay)
        b = (sx * RR.uniform(0.5, 9.5) * (1 if RR.random() < 0.7 else -1), ay + RR.uniform(-5, 5))
    else:                      # cross street
        sy = RR.choice((-1, 1)); ax = RR.uniform(-45, 45)
        a = (ax, CSY + sy * RR.uniform(CSH + 0.8, CSH + 5.5)) if RR.random() < 0.6 else (ax, CSY + sy * RR.uniform(2, 7))
        b = (ax + RR.uniform(-5, 5), CSY + RR.uniform(-7, 7))
    c = (b[0] + RR.uniform(-5, 5), b[1] + RR.uniform(-6, 6))
    POUR.append((a, b, c, RR.uniform(-1.5, 2.0), RR.uniform(1.0, 1.5)))
SITTERS = [(RR.uniform(-7, 7), CSY + RR.uniform(-6, 6), RR.uniform(0, 6.28)) for _ in range(30)]
# +1 WEEK
P_WEEK = plan(175, ROADW[1:5] + ROADW[7:9] + SIDEW, jit=1.2)
RIDE_W = plan(116, [(-2.0, -40, -2.0, 200), (2.0, -40, 2.0, 200), (-4.0, -40, -4.0, 200), (4.0, -40, 4.0, 200),
                   (-120, CSY - 2, 120, CSY - 2), (-120, CSY + 2, 120, CSY + 2)], sp=(3.5, 5.5), jit=0.6)
# +1 YEAR
P_YEAR = plan(40, SIDEW + ROADW[6:])
RIDE_Y = plan(14, [(-120, CSY - 2, 120, CSY - 2), (-120, CSY + 2, 120, CSY + 2)], sp=(3.5, 5), jit=0.8)
SPECT = [(RR.choice((-1, 1)) * RR.uniform(AVH + 0.6, AVH + 3), RR.uniform(4, 32)) for _ in range(22)]
PLAYERS = [(RR.uniform(0, 6.28), RR.uniform(2.0, 6.0), RR.uniform(0.6, 1.4), k % 2) for k in range(12)]
# +10 YEARS
P_TEN = plan(150, SIDEW + [(-8.6 + 2.6, -40, -8.6 + 2.6, 200)], jit=0.6)
RIDE_T = plan(30, [(-2.9, -40, -2.9, 200), (2.9, -40, 2.9, 200)], sp=(3.5, 5), jit=0.2)
CAFE_P = [(x + RR.choice((-0.9, 0.9)), y + RR.uniform(-0.6, 0.6)) for (x, y) in CAFE for _ in range(RR.randint(1, 2))][:70]
# +100 YEARS
H_WALK = [(RR.uniform(-30, 200), RR.choice((-1, 1)), RR.uniform(0.9, 1.4)) for _ in range(30)]
H_CROSSW = [(RR.uniform(-90, 90), RR.choice((-1, 1)), RR.uniform(1.0, 1.4)) for _ in range(10)]
H_KIDS = [(bx_ + RR.uniform(-1, 1), by_ + RR.uniform(-1, 1), RR.uniform(1.8, 2.8), RR.uniform(0, 6.28)) for (bx_, by_) in BLANKETS[:5] for _ in range(1)]
_RP = random.Random(321)
CAFE2_P = [(x + _RP.choice((-0.95, 0.95)), y + _RP.uniform(-0.5, 0.5), _RP.uniform(0, 6.28)) for (x, y) in CAFE2 for _ in range(_RP.randint(1, 3))]
DEER_PLAN = [(-40 + k * 9.0, CSY - 3 + k * 2.2, 1.0 + 0.15 * k) for k in range(4)]

def ad_for(B, era, tl, t):
    k = B["kind"]
    if k == "news":
        if era == "S": return "news_now" if t < T_VANISH else "news_hour"
        return {"O": "news_hour", "W": "news_week", "Y": "news_year", "T": "news_ten"}.get(era, "dead")
    if k == "count":
        if era == "H": return "dead"
        return "count_now" if (era == "S" and t < T_VANISH) else "count_zero"
    pool = {"wide": WIDE_ADS, "tall": TALL_ADS, "sq": SQ_ADS}[k]
    idx = int(B["ph"] * 10 + (t / B["sw"])) % len(pool)
    name = pool[idx]
    if era == "W" and name == "speedster": name = "pedal"
    if era == "T":
        name = {"wide": ["citybike", "garden", "noodle", "skyline", "citybike"], "tall": ["tram_t", "glow_t", "musical_t", "tram_t"],
                "sq": SQ_ADS}[k][int(B["ph"] * 10 + t / B["sw"]) % (5 if k == "wide" else (4 if k == "tall" else 3))]
    return name

def apply_frame(f):
    t = (f - 1) / FPS
    era, tl = era_of(t)
    show_grp("lines", era in "SOW"); show_grp("lines_old", era == "Y")
    show_grp("asph", era in "SOWT"); show_grp("asph_old", era == "Y")
    show_grp("year", era == "Y"); show_grp("week", era == "W"); show_grp("ten", era == "T"); show_grp("hund", era == "H")
    show_grp("neon", era != "H"); show_grp("shops", era != "H"); show_grp("lamps", era != "H")
    # lights + screens
    lit = 0.0 if era == "H" else 1.0
    for v in WIN_STRENGTH: v.outputs[0].default_value = (0.0 if era == "H" else (0.75 if era == "Y" else 1.0))
    for L_ in LIGHTS: L_.energy = 0 if era == "H" else 1500
    if era == "Y":   # one street light sputters
        LIGHTS[3].energy = 900 * (1 if math.sin(t * 23) + math.sin(t * 7.1) > 0 else 0.05)
    for i, m in enumerate(NEON): set_emit(m, (6.0 + 1.5 * math.sin(t * 3.0 + i * 1.7)) * (1 if era != "Y" or i % 2 else 0.6 + 0.4 * (math.sin(t * 17 + i) > 0)))
    avg = t < T_AVRED or (era != "S")
    set_emit(SIG_AV[0], 8.0, srgb("#40ff70") if (era == "S" and t < T_AVRED) else (srgb("#ffb020") if era == "S" and t < T_AVRED + 0.6 else srgb("#ff3030")))
    set_emit(SIG_CS[0], 8.0, srgb("#40ff70") if (era == "S" and t >= T_CSGREEN) else srgb("#ff3030"))
    if era == "T":
        set_emit(SIG_AV[0], 8.0, srgb("#40ff70")); set_emit(SIG_CS[0], 8.0, srgb("#40ff70"))
    for i, B in enumerate(BILL):
        if era == "H":
            dying = (i % 7 == 0) and tl < 2.5 and math.sin(t * 31 + i) > 0.3
            B["node"].image = img(ad_for(B, "T", tl, t) if dying else "dead"); B["mat"].inputs["Emission Strength"].default_value = 1.2 if dying else 0.0
            continue
        name = ad_for(B, era, tl, t)
        if era == "Y" and i % 5 == 2: name = "dead"
        flick = 1.0
        if era == "Y" and i % 5 == 4: flick = 1.0 if math.sin(t * 19 + i) + math.sin(t * 5.3 + i) > -0.6 else 0.08
        sw_k = ((t / B["sw"]) % 1.0)
        pulse = 1.0 + 0.6 * max(0, 1 - sw_k * B["sw"] / 0.25)          # flash when the ad changes
        B["node"].image = img(name)
        B["mat"].inputs["Emission Strength"].default_value = (0.05 if name == "dead" else 3.2 * pulse * flick * (0.92 + 0.08 * math.sin(t * 6 + B["ph"])))
    if era == "S" and 0 <= t - T_VANISH < 0.25:      # the flash: every screen spikes white-hot
        for B in BILL: B["mat"].inputs["Emission Strength"].default_value *= 2.5
    # vehicles
    for V in VEH:
        o = V["obj"]
        if era == "S" and t < T_VANISH + 2 / FPS:
            fr = min(f, F_VAN); s, v = V["traj"].get(fr, (V["s"], 0))
            x, y, h = veh_xyh(V, s); o.location = (x, y, 0.0); o.rotation_euler = (0, 0, h)
            k = 1.0 if t < T_VANISH else max(0.0, 1 - (t - T_VANISH) * FPS / 2)
            o.scale = (k + 0.001,) * 3
        else:
            hide(o)
    pk = (t - T_VANISH) / 0.35 if era == "S" else -1
    for P_, V in zip(PUFFS, VIS_VEH):
        if 0 <= pk < 1:
            x, y, h = veh_xyh(V, V["traj"][F_VAN][0]); s_ = (0.6 + 1.6 * pk) * (2.2 if V["L"] > 10 else 1)
            P_.location = (x, y, 0.9); P_.scale = (s_ * 0.8, s_ * 1.4, s_ * 0.6); P_.rotation_euler = (0, 0, h)
        else: hide(P_)
    bsdf = puffm.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Emission Strength"].default_value = 3.0 * max(0, 1 - pk) if 0 <= pk < 1 else 0
    bsdf.inputs["Alpha"].default_value = 0.7 * max(0.0, 1 - pk) ** 1.5 if 0 <= pk < 1 else 0
    # people
    used = [0]
    def nxt():
        P = PEOPLE[used[0]] if used[0] < NP else None; used[0] += 1; return P
    def put(fn, *a, **k):
        P = nxt()
        if P: fn(P, *a, **k)
    rider_used = {"bike": 0, "scooter": 0, "skate": 0}
    def rider(kind):
        pool = [R_ for R_ in RIDERS if R_["kind"] == kind]
        i = rider_used[kind]; rider_used[kind] += 1
        return pool[i] if i < len(pool) else None
    tv = T_VANISH - T_DAY
    frozen = era == "S" and tl > tv + 0.25
    if era == "S":
        for i, (x0, y0, x1, y1, sp, ph) in enumerate(P_SIDE):
            P = nxt()
            tt_ = min(tl, tv + 0.25)
            x, y = walk_seg(P, i, tt_, x0, y0, x1, y1, sp, ph)
            if frozen: set_person(P, x, y, P["root"].rotation_euler.z, look=0.8 * math.sin((tl - tv) * 1.3 + i), arms_up=0.15)
        for i, (x0, y0, x1, y1, st, sp) in enumerate(CROSS_A + CROSS_B):
            P = nxt()
            ta = (min(tl, tv + 0.25) - st)
            if ta < 0:      # waiting at the curb, shifting weight
                set_person(P, x0, y0, math.atan2(-(x1 - x0), (y1 - y0)) + FACE, look=0.3 * math.sin(tl * 1.1 + i), z=0)
                continue
            L = math.hypot(x1 - x0, y1 - y0); d = ta * sp
            if d >= L:
                d2 = d - L; ex, ey = x1, y1
                hd = math.atan2(-(x1 - x0), (y1 - y0))
                set_person(P, ex + math.cos(hd + math.pi / 2) * 0, ey + (d2 if abs(x1 - x0) < 1 else 0) * 0, hd + FACE, look=0.5 * math.sin(tl + i))
                continue
            u = d / L; x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            hd = math.atan2(-(x1 - x0), (y1 - y0))
            if frozen: set_person(P, x, y, hd + FACE, look=0.9 * math.sin((tl - tv) * 1.6 + i), arms_up=0.35 if i % 3 == 0 else 0.1)
            else: set_person(P, x, y, hd + FACE, walk_ph=ta * sp * 3.3 + i)
        for i, (x, y) in enumerate(WAITERS):
            put(set_person, x, y, i * 1.3, look=0.4 * math.sin(tl * 0.9 + i), arms_up=0.0 if not frozen else 0.2)
        if tl >= tv:
            kk = tl - tv
            for i, V in enumerate(VIS_VEH):
                P = nxt()
                if P is None: break
                x, y, h = veh_xyh(V, V["traj"][F_VAN][0])
                side = 0.5 if i % 2 else -0.5
                drop = max(0.0, 0.55 * (1 - kk / 0.2))
                stumble = 0.55 * math.sin(math.pi * min(1, kk / 0.8)) * (1 if kk < 0.8 else 0)
                step = min(1.0, kk / 1.5) * (0.8 if i % 3 == 0 else 0.2)
                fx, fy = -math.sin(h) * step, math.cos(h) * step
                look = 0.9 * math.sin(kk * (1.2 + (i % 5) * 0.25) + i) * ease((kk - 0.8) / 0.5)
                set_person(P, x + side * math.cos(h) + fx, y + side * math.sin(h) + fy, h + FACE + 0.3 * math.sin(i), z=drop, bend=stumble,
                           arms_up=0.6 * ease(kk / 0.3) * (1 - 0.6 * ease((kk - 1.2) / 0.8)), look=look,
                           walk_ph=(kk * 6 + i) if 0.3 < kk < 1.5 and i % 3 == 0 else None)
    elif era == "O":
        for i, (a, b, c, st, sp) in enumerate(POUR):
            P = nxt(); ta = tl - st
            if ta < 0:
                set_person(P, a[0], a[1], math.atan2(-(b[0] - a[0]), b[1] - a[1]) + FACE, look=0.5 * math.sin(tl + i)); continue
            l1 = math.hypot(b[0] - a[0], b[1] - a[1]); l2 = math.hypot(c[0] - b[0], c[1] - b[1]); d = ta * sp
            if d < l1: p0, p1, u = a, b, d / l1
            elif d < l1 + l2: p0, p1, u = b, c, (d - l1) / l2
            else:
                set_person(P, c[0], c[1], i * 0.7, look=0.6 * math.sin(tl * 1.2 + i), arms_up=0.1, wave=0.6 * max(0, math.sin(tl * 3 + i)) if i % 4 == 0 else 0); continue
            set_person(P, p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, math.atan2(-(p1[0] - p0[0]), p1[1] - p0[1]) + FACE, walk_ph=ta * sp * 3.3 + i)
        for i, (x, y, h) in enumerate(SITTERS):
            put(set_person, x, y, h, sit=True, z=-0.5, look=0.4 * math.sin(tl * 0.8 + i), wave=0.5 * max(0, math.sin(tl * 2 + i)) if i % 3 == 0 else 0)
    elif era == "W":
        for i, pl in enumerate(P_WEEK):
            P = nxt()
            if P: walk_seg(P, i, tl, *pl)
        for i, (x, y, rot) in enumerate(STALLS):
            put(set_person, x + (1.6 if not rot else 0), y + (0 if not rot else 1.6), (math.pi / 2 if not rot else 0) + FACE, look=0.3 * math.sin(tl + i), wave=0.6 * max(0, math.sin(tl * 2.5 + i)))
            for q in range(3):
                put(set_person, x - (2.0 + q * 0.9) * (1 if not rot else 0), y - (2.0 + q * 0.9) * (1 if rot else 0) + 0.3 * q,
                    (-math.pi / 2 if not rot else math.pi) + FACE, look=0.2 * math.sin(tl * 1.3 + q + i))
    elif era == "Y":
        for i, pl in enumerate(P_YEAR):
            P = nxt()
            if P: walk_seg(P, i, tl, *pl)
        bx, by = 0.0 + 6.5 * math.sin(tl * 0.9) + 1.5 * math.sin(tl * 2.3), 17.5 + 7.5 * math.sin(tl * 0.63 + 1) + 1.0 * math.sin(tl * 1.9)
        BALL.location = (bx, by, 0.55 + 0.6 * abs(math.sin(tl * 3.1))); BALL.rotation_euler = (tl * 7, tl * 5, 0)
        for i, (ang, rad, spd, team) in enumerate(PLAYERS):
            a = ang + tl * spd * (1 if i % 2 else -1)
            px = max(-10, min(10, bx + rad * math.cos(a) * 0.8)); py = max(6.5, min(28.5, by + rad * math.sin(a)))
            hd = math.atan2(-(bx - px), (by - py))
            put(set_person, px, py, hd + FACE, walk_ph=tl * 9 + i)
        for i, (x, y) in enumerate(SPECT):
            put(set_person, x, y, (math.pi / 2 if x > 0 else -math.pi / 2) + FACE, look=0.4 * math.sin(tl * 1.5 + i), wave=0.8 * max(0, math.sin(tl * 2.2 + i)) if i % 3 == 0 else 0)
    elif era == "T":
        for i, pl in enumerate(P_TEN):
            P = nxt()
            if P: walk_seg(P, i, tl, *pl)
        for i, (x, y) in enumerate(CAFE_P):
            put(set_person, x, y, i * 1.9, sit=True, z=-0.25, look=0.4 * math.sin(tl * 0.7 + i), wave=0.4 * max(0, math.sin(tl * 2.1 + i)) if False else 0.4 * max(0, math.sin(tl * 1.7 + i)))
        for i, (x, y, h) in enumerate(CAFE2_P):
            put(set_person, x, y, h, sit=True, z=-0.25, look=0.5 * math.sin(tl * 0.9 + i), wave=0.6 * max(0, math.sin(tl * 2.1 + i)) if i % 3 == 0 else 0)
    elif era == "H":
        for i, (y0, dirn, sp) in enumerate(H_WALK):          # strollers on the winding path
            y = y0 + dirn * sp * tl; x = hpath(y) + (0.7 if dirn > 0 else -0.7)
            dx = hpath(y + dirn * 0.5) - hpath(y)
            put(set_person, x, y, math.atan2(-dx, dirn * 0.5) + FACE, walk_ph=tl * sp * 3.3 + i, z=0.12)
        for i, (x0, dirn, sp) in enumerate(H_CROSSW):        # walkers on the cross path
            put(set_person, x0 + dirn * sp * tl, CSY + 3.0 + (0.6 if dirn > 0 else -0.6), -dirn * math.pi / 2 + FACE, walk_ph=tl * sp * 3.3 + i, z=0.12)
        for i, (bx_, by_) in enumerate(BLANKETS):           # picnics
            for q in range(3 if i % 2 == 0 else 2):
                a_ = q * 2.1 + i
                put(set_person, bx_ + 0.9 * math.cos(a_), by_ + 0.7 * math.sin(a_), a_ + math.pi / 2, sit=True, z=-0.4 + 0.1,
                    look=0.4 * math.sin(tl * 0.9 + q + i), wave=0.7 * max(0, math.sin(tl * 2.0 + q * 2 + i)) if q == 0 else 0)
        for i, (kx, ky, rad, ph) in enumerate(H_KIDS):      # kids running around the picnics
            a_ = ph + tl * 1.6 * (1 if i % 2 else -1)
            put(set_person, kx + rad * math.cos(a_), ky + rad * math.sin(a_), a_ + (0 if i % 2 else math.pi) + FACE, walk_ph=tl * 10 + i, z=0.1)
            PEOPLE[used[0] - 1]["root"].scale = (0.7, 0.7, 0.7)
    for P in PEOPLE[min(used[0], NP):]: hide(P["root"])
    if era != "Y": hide(BALL)
    # riders
    def ride(R_, x0, y0, x1, y1, sp, ph, i):
        L = math.hypot(x1 - x0, y1 - y0); d = (ph * L + sp * tl) % L; u = d / L
        R_["root"].location = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 0.06 + (0.12 if era in "T" else 0))
        R_["root"].rotation_euler = (0, 0, math.atan2(-(x1 - x0), (y1 - y0)))
        P = R_["rider"]; ph2 = tl * sp * 2 + i; R_["light"].hide_render = False
        if R_["kind"] == "bike":
            P["legs"][0].rotation_euler = (math.radians(-60) + 0.45 * math.sin(ph2), 0, 0); P["legs"][1].rotation_euler = (math.radians(-60) - 0.45 * math.sin(ph2), 0, 0)
        elif R_["kind"] == "skate":
            P["root"].rotation_euler = (0, 0.12 * math.sin(tl * 2 + i), math.pi / 2); P["legs"][0].rotation_euler = (0.25 * max(0, math.sin(tl * 2.5 + i)), 0, 0)
        else:
            P["legs"][0].rotation_euler = (0.35 * max(0, math.sin(tl * 2.2 + i)), 0, 0)
    if era == "H":
        for i in range(4):
            R_ = rider("bike"); dirn = 1 if i % 2 else -1
            y = ((-30 + i * 55 + dirn * 4.0 * tl) + 40) % 280 - 40; x = hpath(y) + (0.7 if dirn > 0 else -0.7)
            dx = hpath(y + dirn * 0.5) - hpath(y)
            R_["root"].location = (x, y, 0.34); R_["root"].rotation_euler = (0, 0, math.atan2(-dx, dirn * 0.5)); R_["light"].hide_render = True
            ph2 = tl * 8 + i
            R_["rider"]["legs"][0].rotation_euler = (math.radians(-60) + 0.45 * math.sin(ph2), 0, 0)
            R_["rider"]["legs"][1].rotation_euler = (math.radians(-60) - 0.45 * math.sin(ph2), 0, 0)
    plans = {"W": RIDE_W, "Y": RIDE_Y, "T": RIDE_T}.get(era, [])
    kinds = ["bike", "scooter", "skate"] if era == "W" else ["bike"]
    for i, pl in enumerate(plans):
        k = kinds[i % len(kinds)] if era == "W" else "bike"
        R_ = rider(k)
        if R_ is None: R_ = rider("bike")
        if R_: ride(R_, *pl, i)
    usedR = set()
    for kind, n in rider_used.items():
        pool = [R_ for R_ in RIDERS if R_["kind"] == kind]
        for R_ in pool[n:]: hide(R_["root"])
    # hats & bags dropped where the drivers were
    for i, D in enumerate(DROPS):
        if (era == "S" and tl >= tv) or era == "O":
            if i >= len(VIS_VEH): hide(D); continue
            x, y, h = veh_xyh(VIS_VEH[i], VIS_VEH[i]["traj"][F_VAN][0])
            fall = max(0.0, 0.9 * (1 - ((t - T_VANISH) / 0.3) ** 2)) if era == "S" else 0
            D.location = (x + 0.9 * math.cos(h + i), y + 0.9 * math.sin(h + i), 0.02 + fall); D.rotation_euler = (0, 0, i * 1.3)
        else: hide(D)
    # tram
    if era == "T":
        TRAM.location = (0, -12 + 5.0 * tl, 0.15); TRAM.rotation_euler = (0, 0, 0)
        TRAM2.location = (0, 150 - 4.5 * tl, 0.15); TRAM2.rotation_euler = (0, 0, math.pi)
    else: hide(TRAM); hide(TRAM2)
    # trees sway (wind)
    for T_ in TREES:
        if era in T_["eras"]:
            bx, by, bz = T_["base"]; T_["o"].location = (bx, by, bz)
            g = 0.035 * math.sin(t * 1.4 + T_["ph"]) + 0.015 * math.sin(t * 3.7 + T_["ph"] * 2)
            T_["o"].rotation_euler = (g, 0.6 * g, T_["rz"])
        else: hide(T_["o"])
    # leaves blowing (year, ten, hundred)
    for i, Lf in enumerate(LEAVES):
        if era in "YTH":
            u = (Lf["ph"] + tl * Lf["sp"]) % 1.0
            Lf["o"].location = (Lf["x"] + 6 * u + 1.2 * math.sin(tl * 2 + i), Lf["y"] + 2 * math.sin(tl + i), 22 * (1 - u) + 0.3)
            Lf["o"].rotation_euler = (tl * 3 + i, tl * 2.3 + i, tl + i)
        else: hide(Lf["o"])
    # deer + birds (hundred years)
    for i, D in enumerate(DEER):
        if era == "H":
            x0, y0, sp = DEER_PLAN[i]
            x = x0 + sp * tl * 1.8; y = y0 + 0.6 * math.sin(tl * 0.5 + i)
            D["root"].location = (x, y, 0.22); D["root"].rotation_euler = (0, 0, -math.pi / 2)
            for j, Lg in enumerate(D["legs"]): Lg.rotation_euler = (0.4 * math.sin(tl * 6 * sp + j * 1.6 + i), 0, 0)
        else: hide(D["root"])
    for i, Bd in enumerate(BIRDS):
        if era == "H":
            x = Bd["x0"] + Bd["dirn"] * Bd["sp"] * tl; x = ((x + 90) % 180) - 90
            Bd["root"].location = (x, Bd["y"] + 3 * math.sin(tl * 0.8 + i), Bd["z"] + 1.5 * math.sin(tl * 1.3 + i))
            Bd["root"].rotation_euler = (0, 0, -Bd["dirn"] * math.pi / 2)
            fl = 0.7 * math.sin(tl * 14 + Bd["ph"]); Bd["w"][0].rotation_euler = (0, fl, 0); Bd["w"][1].rotation_euler = (0, -fl, 0)
        else: hide(Bd["root"])
    # world per era
    bg.inputs["Strength"].default_value = 2.4 if era == "H" else 0.7
    sun.rotation_euler = (math.radians(62 if era == "H" else 80), 0, math.radians(-100))
    cr.elements[2].color = (*srgb("#7f9fd0" if era == "H" else "#1e2a5a"), 1)
    sun_d.energy = 6.0 if era == "H" else 2.2
    fill_d.energy = 160000 if era == "H" else 80000

BALL = obj(compound(lambda: ico((0, 0, 0), 0.45, white)), FAR, name="ball")
TRAM = obj(compound(lambda: None) if False else compound(lambda: [box((0, yy, 1.8), (2.6, 14.0, 2.9), mat("tram", "#f4f1ea", 0.4), bev=0.15) or
                                                               box((0, yy, 2.4), (2.66, 12.6, 1.1), emis("tramwin", "#ffe8b8", 1.2), bev=0.02) or
                                                               box((0, yy, 0.9), (2.66, 14.0, 0.4), mat("tramstripe", "#2f8f6a", 0.5), bev=0.02)
                                                               for yy in (-7.2, 7.2)]), FAR, name="tram")
TRAM2 = obj(TRAM.data, FAR, name="tram2")

def _h(scene, *a): apply_frame(scene.frame_current)
bpy.app.handlers.frame_change_pre.append(_h)
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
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
print("objects:", len(bpy.data.objects), "vehicles:", len(VEH), "visible:", len(VIS_VEH), "billboards:", len(BILL))
if FRAMES:
    for fr in FRAMES:
        sc.frame_set(fr); sc.render.filepath = OUT + "/f_%04d.png" % fr
        bpy.ops.render.render(write_still=True)
else:
    sc.frame_start, sc.frame_end = START, END
    sc.render.filepath = OUT + "/f_"
    bpy.ops.render.render(animation=True)
