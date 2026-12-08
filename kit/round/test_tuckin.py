"""Maybeville Reel-style 2 s TEST (uses kit/round/common.py): night living room, mom tucks sleeping kid in.
Run:  blender -b -P test_tuckin.py -- main START END [STEP]
Env: ENGINE=cycles to force Cycles fallback. Frames are written to out/frames/f_NNNN.png"""
import sys, os, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import common as C
from common import mat, srgb, box, sphere, capsule, empty

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['main', '1', '72']
MODE = args[0] if args else 'main'
F0 = int(args[1]) if len(args) > 1 else 1
F1 = int(args[2]) if len(args) > 2 else 72
STEP = int(args[3]) if len(args) > 3 else 1
OUT = os.path.join(HERE, 'out', 'frames')
os.makedirs(OUT, exist_ok=True)
NF = 48
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(max((x - a) / (b - a), 0.0), 1.0))
lerp = lambda a, b, t: a + (b - a) * t

# ------------------------------------------------------------------ render setup
ENGINE_USED = 'EEVEE'
if os.environ.get('ENGINE', '').lower() == 'cycles':
    sc.render.engine = 'CYCLES'
    ENGINE_USED = 'CYCLES'
else:
    for nm in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try:
            sc.render.engine = nm
            ENGINE_USED = nm
            break
        except TypeError:
            pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, NF
sc.render.image_settings.file_format = 'PNG'
if ENGINE_USED == 'CYCLES':
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 9
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
else:
    ev = sc.eevee
    for k, v in (('taa_render_samples', 64), ('use_shadows', True), ('use_raytracing', False), ('use_gtao', True),
                 ('use_soft_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 6)):
        if hasattr(ev, k):
            try:
                setattr(ev, k, v)
            except Exception:
                pass
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    try:
        sc.view_settings.look = 'Punchy'
    except Exception:
        pass
sc.view_settings.exposure = 0.0

w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.022, 0.034, 0.075, 1)
bg.inputs['Strength'].default_value = 1.0

# ------------------------------------------------------------------ set
M_wall = mat('wall', srgb('#a8998a'), 0.95)
M_ceil = mat('ceil', srgb('#4a3b3a'), 0.95)
M_couch = mat('couch', srgb('#2f6d72'), 0.9)
M_couch2 = mat('couch2', srgb('#3a8187'), 0.9)
M_trim = mat('trim', srgb('#e9dcc6'), 0.8)
M_wood = [mat('wood%d' % i, srgb(h), 0.7) for i, h in enumerate(('#8a5a37', '#7b4e2e', '#946239'))]
M_rug = mat('rug', srgb('#c46a5a'), 0.95)
M_rug2 = mat('rug2', srgb('#e2b98a'), 0.95)

WALL_Y = 2.35
box('wall', (9, 0.2, 5.5), M_wall, (0.2, WALL_Y + 0.1, 1.7))
box('wallL', (0.2, 6, 5.5), M_wall, (-2.4, 0.5, 1.7))
box('wallR', (0.2, 6, 5.5), M_wall, (2.9, 0.5, 1.7))
box('ceil', (9, 7, 0.1), M_ceil, (0.2, 0.5, 4.6))
box('skirt', (9, 0.03, 0.12), M_trim, (0.2, WALL_Y - 0.015, 0.06))
# wood floor planks along x
for i in range(34):
    box('plank%d' % i, (7.6, 0.2 - 0.004, 0.04), M_wood[(i * 7) % 3], (0.2, -1.6 + i * 0.2, -0.02))
# rug
rug = sphere('rug', 1.0, M_rug, (1.35, 0.8, 0.012), None, (0.25, 0.95, 0.012), 40, 8)
sphere('rug_in', 1.0, M_rug2, (1.1, 0.58, 0.016), None, (0.25, 0.95, 0.014), 40, 8)

# window (left of centre, behind mom/kid)
WX, WZ = -0.55, 1.62
sky = box('sky', (0.95, 0.02, 1.25), mat('sky', srgb('#243f86'), emit=1.6), (WX, WALL_Y - 0.01, WZ))
moon = sphere('moon', 0.09, mat('moon', srgb('#e8efff'), emit=4), (1, 0.1, 1), None, (WX + 0.22, WALL_Y - 0.03, WZ + 0.42), 20, 10)
M_tree = mat('tree', srgb('#0f2038'), emit=0.35)
M_tree2 = mat('tree2', srgb('#163453'), emit=0.45)
for (tx, th, tr, mm) in ((-0.28, 0.65, 0.16, M_tree), (-0.05, 0.55, 0.20, M_tree2), (0.17, 0.72, 0.15, M_tree), (0.33, 0.50, 0.14, M_tree2)):
    x = WX + tx
    box('trunk', (0.03, 0.01, th), M_tree, (x, WALL_Y - 0.025, WZ - 0.62 + th / 2))
    sphere('crown', tr, mm, (1, 0.05, 1.35), None, (x, WALL_Y - 0.03, WZ - 0.62 + th + tr * 0.5), 16, 10)
    sphere('crown2', tr * 0.7, mm, (1, 0.05, 1.2), None, (x + 0.05, WALL_Y - 0.03, WZ - 0.62 + th * 0.7), 16, 10)
M_frame = mat('frame', srgb('#efe6d6'), 0.7)
for nm, sz, loc in (('fT', (1.08, 0.05, 0.06), (WX, WALL_Y - 0.03, WZ + 0.655)), ('fB', (1.08, 0.07, 0.07), (WX, WALL_Y - 0.04, WZ - 0.66)),
                    ('fL', (0.06, 0.05, 1.3), (WX - 0.51, WALL_Y - 0.03, WZ)), ('fR', (0.06, 0.05, 1.3), (WX + 0.51, WALL_Y - 0.03, WZ)),
                    ('fM', (0.03, 0.04, 1.25), (WX, WALL_Y - 0.03, WZ)), ('fH', (0.95, 0.04, 0.03), (WX, WALL_Y - 0.03, WZ + 0.05))):
    box(nm, sz, M_frame, loc)
M_curt = mat('curtain', srgb('#a8463f'), 0.95)
for sx in (-1, 1):
    cx = WX + sx * 0.66
    for k in range(3):
        sphere('curt', 0.12, M_curt, (0.85, 0.5, 8.0), None, (cx + (k - 1) * 0.07, WALL_Y - 0.12, 1.55), 12, 8)
box('rod', (1.9, 0.03, 0.03), mat('rod', srgb('#3a2a20'), 0.6), (WX, WALL_Y - 0.1, 2.52))

# couch
cz = 0.0
box('couch_base', (1.5, 0.95, 0.30), M_couch, (0.30, 1.675, 0.20))
box('couch_seat', (1.3, 0.72, 0.14), M_couch2, (0.33, 1.58, 0.39))
box('couch_back', (1.5, 0.24, 0.62), M_couch, (0.30, 2.10, 0.64))
box('couch_armL', (0.14, 0.95, 0.34), M_couch, (-0.38, 1.675, 0.47))
box('couch_armR', (0.14, 0.95, 0.34), M_couch, (0.98, 1.675, 0.47))
for o in bpy.data.objects:
    if o.name.startswith('couch'):
        m = o.modifiers.new('bev', 'BEVEL')
        m.width = 0.025
        m.segments = 3
        for p in o.data.polygons:
            p.use_smooth = True
# couch legs
for lx in (-0.4, 0.95):
    for ly in (1.3, 2.05):
        box('cleg', (0.05, 0.05, 0.06), mat('wood0', srgb('#3a2a20'), 0.6), (lx, ly, 0.03))

# side table + lamp (warm light on the right)
TX, TY = 1.33, 1.45
M_tab = mat('table', srgb('#6a4630'), 0.7)
cyl = box('tabtop', (0.34, 0.34, 0.03), M_tab, (TX, TY, 0.52))
box('tableg', (0.05, 0.05, 0.5), M_tab, (TX, TY, 0.26))
sphere('lampbase', 0.06, mat('lbase', srgb('#e9dcc6'), 0.5), (1, 1, 1.4), None, (TX, TY, 0.60), 16, 10)
capsule('lampstem', 0.012, 0.2, mat('lstem', srgb('#caa86a'), 0.4), (1, 1), None, (TX, TY, 0.80))
LAMP = Vector((TX, TY, 0.98))
_me = bpy.data.meshes.new('shade')
_bm = bmesh.new()
bmesh.ops.create_cone(_bm, cap_ends=False, segments=28, radius1=0.17, radius2=0.10, depth=0.20)
_bm.to_mesh(_me); _bm.free()
shade = bpy.data.objects.new('shade', _me)
sc.collection.objects.link(shade)
shade.location = tuple(LAMP)
shade.data.materials.append(mat('shade', srgb('#ffc470'), emit=4.0))
for _p in _me.polygons:
    _p.use_smooth = True
M_mug = mat('mug', srgb('#e8e0d0'), 0.5)
capsule('mug', 0.032, 0.08, M_mug, (1, 1), None, (TX - 0.10, TY - 0.08, 0.68))
sphere('book', 0.1, mat('book', srgb('#2d5f8a'), 0.7), (1.0, 0.7, 0.14), None, (TX + 0.04, TY + 0.1, 0.56), 12, 8)

# glow halo: camera-facing plane with a radial gradient (transparent emission)
hm = bpy.data.materials.new('halo')
hm.use_nodes = True
nt = hm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputMaterial')
em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.6, 0.25, 1); em.inputs['Strength'].default_value = 1.6
tr = nt.nodes.new('ShaderNodeBsdfTransparent')
tc = nt.nodes.new('ShaderNodeTexCoord')
mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Location'].default_value = (-0.5, -0.5, 0)
mp.inputs['Scale'].default_value = (2, 2, 2)
gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'QUADRATIC_SPHERE'
mm_ = nt.nodes.new('ShaderNodeMath'); mm_.operation = 'MULTIPLY'; mm_.inputs[1].default_value = 0.55
mm2 = nt.nodes.new('ShaderNodeMath'); mm2.operation = 'MULTIPLY'
mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
nt.links.new(mp.outputs[0], gr.inputs['Vector'])
nt.links.new(gr.outputs['Fac'], mm2.inputs[0])
nt.links.new(gr.outputs['Fac'], mm2.inputs[1])
nt.links.new(mm2.outputs[0], mm_.inputs[0])
nt.links.new(mm_.outputs[0], mx.inputs['Fac'])
nt.links.new(tr.outputs[0], mx.inputs[1])
nt.links.new(em.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs[0])
for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
    try:
        setattr(hm, attr, val)
    except Exception:
        pass
_hme = bpy.data.meshes.new('halo')
_hme.from_pydata([(-0.5, 0, -0.5), (0.5, 0, -0.5), (0.5, 0, 0.5), (-0.5, 0, 0.5)], [], [(0, 1, 2, 3)])
_hme.materials.append(hm)
halo = bpy.data.objects.new('halo', _hme)
sc.collection.objects.link(halo)
halo.location = (LAMP.x, LAMP.y - 0.3, LAMP.z)
halo.rotation_euler = (math.radians(90), 0, 0)
HALO_S = 1.25
halo.scale = (HALO_S,) * 3
for _o in (halo, shade):
    try:
        _o.visible_shadow = False
    except Exception:
        pass

# props: plant, picture, plush
box('pot', (0.16, 0.16, 0.2), mat('pot', srgb('#b5593a'), 0.8), (-1.50, 2.05, 0.10))
M_leaf = mat('leaf', srgb('#2f6b3d'), 0.8)
for (dx, dz, r) in ((0, 0.35, 0.16), (-0.1, 0.22, 0.12), (0.1, 0.5, 0.12), (0.05, 0.7, 0.1)):
    sphere('leaf', r, M_leaf, (1, 1, 1.4), None, (-1.50 + dx, 2.05, 0.2 + dz), 14, 10)
box('pic2', (0.5, 0.03, 0.4), mat('picframe', srgb('#3a2a20'), 0.6), (-0.3, WALL_Y - 0.02, 3.0))
box('pic2i', (0.42, 0.035, 0.32), mat('pic2i', srgb('#7fa6b8'), 0.9), (-0.3, WALL_Y - 0.04, 3.0))
box('pic', (0.42, 0.03, 0.52), mat('picframe', srgb('#3a2a20'), 0.6), (1.2, WALL_Y - 0.02, 1.75))
box('picin', (0.34, 0.035, 0.44), mat('picin', srgb('#e7b872'), 0.9), (1.2, WALL_Y - 0.04, 1.75))
M_bear = mat('bear', srgb('#b98a5a'), 0.9)
sphere('bearb', 0.07, M_bear, (1, 0.9, 1), None, (0.95, 0.92, 0.075), 16, 10)
sphere('bearh', 0.055, M_bear, (1, 1, 1), None, (0.95, 0.90, 0.17), 16, 10)
sphere('bearE1', 0.02, M_bear, (1, 1, 1), None, (0.91, 0.91, 0.215), 8, 6)
sphere('bearE2', 0.02, M_bear, (1, 1, 1), None, (0.99, 0.91, 0.215), 8, 6)
sphere('beart', 0.007, mat('dark', (0.01, 0.01, 0.01), 0.5), (1, 1, 1), None, (0.93, 0.845, 0.18), 6, 4)
sphere('beart2', 0.007, mat('dark', (0.01, 0.01, 0.01), 0.5), (1, 1, 1), None, (0.97, 0.845, 0.18), 6, 4)

# ------------------------------------------------------------------ people
mom = C.make_round_char('mom', 1.65, skin='#e8b08c', hair='#4a2e20', top='#c23a2c', bottom='#506c9a', shoes='#5b3b2a', hair_style='bun')
kid = C.make_round_char('kid', 1.30, skin='#f0c19b', hair='#6b4226', top='#8c909a', bottom='#2c3e66', shoes='#e8e8e8',
                        hair_style='short', hood=False, head_scale=1.12)

MOM_FEET = Vector((-0.70, 1.68, 0))
MOM_YAW = math.radians(86)
mom.root.location = MOM_FEET
mom.root.rotation_euler = (0, 0, MOM_YAW)
KID_PELV = Vector((0.33, 1.68, 0.525))
KM = Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0)))  # lying on back, head toward -X, face up
kid.root.rotation_euler = KM.to_euler()
kid.root.location = KID_PELV - KM @ Vector((0, 0, kid.dims['hip_h']))

# pillow
pil = sphere('pillow', 0.2, mat('pillow', srgb('#efe3cf'), 0.9), (1.0, 1.15, 0.45), None, (-0.17, 1.68, 0.50), 24, 12)

# blanket
NX, NY = 26, 14
XF, XT_A, XT_B = 1.1, 0.20, 0.06
YC = 1.68


def blanket_pts(top_x, tuck=0.0):
    pts = []
    for iy in range(NY + 1):
        dy = -0.46 + 0.92 * iy / NY
        for ix in range(NX + 1):
            u = ix / NX
            tx = top_x + 0.035 * (dy / 0.46) ** 2
            x = lerp(XF, tx, u)
            hump = 1 - ss(0.10, 0.30, abs(dy))
            hb = 0.150 if x < 0.30 else (lerp(0.150, 0.115, ss(0.30, 0.55, x)))
            ex = ss(0.0, 0.08, u) * 0  # edge handled below
            z = 0.46 + 0.013 + hb * hump
            # soft fold near the top edge + near foot end
            z -= 0.02 * (1 - ss(0.0, 0.12, 1 - u)) * hump * 0
            z -= 0.03 * (1 - ss(0.0, 0.06, u)) * hump
            z += 0.012 * math.sin(u * 14 + dy * 5) * hump * 0.5
            y = YC + dy * (1.0 + 0.0)
            pts.append((x, y, z))
    return pts


me = bpy.data.meshes.new('blanket')
faces = []
for iy in range(NY):
    for ix in range(NX):
        a = iy * (NX + 1) + ix
        faces.append((a, a + 1, a + NX + 2, a + NX + 1))
me.from_pydata(blanket_pts(XT_A), [], faces)
bl = bpy.data.objects.new('blanket', me)
sc.collection.objects.link(bl)
bl.data.materials.append(mat('blanket', srgb('#e2a653'), 0.95))
for p in me.polygons:
    p.use_smooth = True
bl.shape_key_add(name='Basis')
kb = bl.shape_key_add(name='pulled')
for v, p in zip(kb.data, blanket_pts(XT_B)):
    v.co = p
kt = bl.shape_key_add(name='tuck')
for v, p0, p1 in zip(kt.data, blanket_pts(XT_B), blanket_pts(XT_B)):
    v.co = (p1[0] - 0.0, p1[1], p1[2])
sol = bl.modifiers.new('sol', 'SOLIDIFY')
sol.thickness = 0.012
sol.offset = 1

# ------------------------------------------------------------------ lights & camera
def light(name, kind, energy, color, loc, rot=None, size=0.2):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == 'AREA':
        ld.shape = 'RECTANGLE'
        ld.size, ld.size_y = size
    else:
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    return ob


lamp_l = light('lamp', 'POINT', 230, (1.0, 0.62, 0.30), tuple(LAMP + Vector((-0.05, -0.1, 0.0))), size=0.12)
lamp_fill = light('lampfill', 'POINT', 25, (1.0, 0.65, 0.35), (0.6, -1.6, 1.6), size=0.5)
win_l = light('window', 'AREA', 700, (0.42, 0.58, 1.0), (WX, 2.15, WZ), (math.radians(-90), 0, 0), size=(0.9, 1.2))
cool_fill = light('coolfill', 'AREA', 500, (0.4, 0.55, 1.0), (-1.9, 0.2, 1.9), size=(1.6, 1.6))
_d = Vector((0.0, 1.7, 0.9)) - cool_fill.location
cool_fill.rotation_euler = _d.to_track_quat('-Z', 'Y').to_euler()
for lo in (lamp_l, win_l):
    if hasattr(lo.data, 'use_shadow'):
        lo.data.use_shadow = True

cd = bpy.data.cameras.new('cam')
cd.sensor_fit = 'HORIZONTAL'
cd.sensor_width = 36
cd.lens = 50
cam = bpy.data.objects.new('cam', cd)
sc.collection.objects.link(cam)
# 3/4 from front-right, chest height: mom (left, by the couch arm) faces us, kid's face toward camera
CAM_TGT = Vector((-0.30, 1.68, 0.88))
CAM_A = Vector((0.80, -0.20, 1.40))
CAM_B = CAM_A + (CAM_TGT - CAM_A) * 0.07   # slow push


def aim_cam(p):
    cam.location = p
    cam.rotation_euler = (CAM_TGT - p).to_track_quat('-Z', 'Y').to_euler()


aim_cam(CAM_A)
sc.camera = cam

# dust motes
random.seed(8)
motes = []
M_dust = mat('dust', srgb('#ffd9a0'), emit=6)
for i in range(34):
    p = Vector((random.uniform(0.9, 1.55), random.uniform(1.0, 2.0), random.uniform(0.8, 1.75)))
    o = sphere('mote%d' % i, random.uniform(0.007, 0.012), M_dust, (1, 1, 1), None, tuple(p), 6, 4)
    motes.append((o, p, random.uniform(0, 6.28)))

# ------------------------------------------------------------------ animation
def keyframe_set_for_frame(f):
    t = f / 24.0
    sc.frame_set(f)
    # ---- timelines
    lean = ss(-4, 12, f) * (1 - 0.82 * ss(50, 64, f))
    reach = ss(0, 9, f) * (1 - ss(50, 62, f))
    pull = ss(6, 26, f)
    pat = sum(math.exp(-((f - c0) / 2.2) ** 2) for c0 in (30, 40))
    # blanket
    kbs = bl.data.shape_keys.key_blocks
    kbs['pulled'].value = pull
    kbs['pulled'].keyframe_insert('value', frame=f)
    kbs['tuck'].value = 0
    kbs['tuck'].keyframe_insert('value', frame=f)

    # ---- MOM
    im = C.idle(mom, f, seed=1)
    m = mom
    C.key_joint(m.root, f, euler_deg=(0, 0, math.degrees(MOM_YAW)), loc=tuple(MOM_FEET))
    sway = im['sway'] * (1 - lean)
    C.key_joint(m.pelvis, f, euler_deg=(8 * lean, im['roll'] * (1 - lean) * 0.6, 0),
                loc=(sway, -0.20 * lean, m.dims['hip_h'] - 0.07 * lean))
    C.key_joint(m.spine, f, euler_deg=(40 * lean, 0, 0), scale=(1, 1, im['breath']))
    C.key_joint(m.neck, f, euler_deg=(-10 * lean + 4 * pat, 0, 0))
    C.key_joint(m.head, f, euler_deg=(-8 * lean + im['pitch'], 0, -30 + im['yaw'] * 1.5 + 4 * math.sin(t * 1.1)))
    # face
    keys = [(1, {'neutral': 1}), (12, {'neutral': 1}), (24, {'softsmile': 0.8, 'neutral': 0.2}), (38, {'smile': 1}), (72, {'smile': 1})]
    wts = expr_at(f, keys)
    blink = C.blink_amount(f, [19, 47, 66], 4)
    eyeopen = sum(C.EXPR[k]['eye'] * v for k, v in wts.items()) / sum(wts.values())
    C.set_expression(m, f, wts, eye_scale=eyeopen * blink)
    # legs: fixed feet
    bpy.context.view_layer.update()
    fwd = Vector((math.sin(MOM_YAW), -math.cos(MOM_YAW), 0))
    rgt = Vector((-fwd.y, fwd.x, 0)) * -1  # char right = -X local = world direction
    side = {'L': Vector((-fwd.y, fwd.x, 0)).normalized() * -1 * -1, 'R': Vector((-fwd.y, fwd.x, 0)).normalized() * -1}
    for nm in ('L', 'R'):
        hx = m.leg[nm][2]
        tgt = MOM_FEET + Matrix.Rotation(MOM_YAW, 3, 'Z') @ Vector((hx * 1.1, -0.01, 0.03 * m.s))
        C.look_at_ik(m, 'leg', nm, tgt, tgt + fwd * 1.0 + Vector((0, 0, 0.8)), (m.dims['leg_up'], m.dims['leg_lo']), f)
    # arms
    xt = lerp(XT_A, XT_B, pull)
    handR = Vector((xt - 0.02, YC - 0.18 - 0.02 * pat, 0.665 - 0.025 * pat))
    handL = Vector((xt + 0.0, YC + 0.10, 0.665 - 0.02 * pat))
    for nm, tgt in (('R', handR), ('L', handL)):
        sh = m.arm[nm][0]
        bpy.context.view_layer.update()
        shw = sh.matrix_world.translation
        pole = shw + Vector((0, -0.5 if nm == 'R' else 0.5, 0.0)) + Vector((0, 0, -0.3))
        C.look_at_ik(m, 'arm', nm, tgt, pole, (m.dims['arm_up'], m.dims['arm_lo']), f, w=reach)

    # ---- KID
    ik_ = C.idle(kid, f, seed=3, breath=1.2, sway=0.0, turn=0.5)
    k = kid
    C.key_joint(k.root, f, loc=tuple(kid.root.location))
    k.root.keyframe_insert('rotation_euler', frame=f)
    C.key_joint(k.pelvis, f, euler_deg=(0, 0, 0), loc=(0, 0, k.dims['hip_h']))
    C.key_joint(k.spine, f, euler_deg=(0, 0, 0), scale=(1, 1, ik_['breath']))
    C.key_joint(k.neck, f, euler_deg=(2, 0, 0))
    C.key_joint(k.head, f, euler_deg=(ik_['pitch'] * 0.5, 0, -72 + ik_['yaw'] * 0.4 + 5 * ss(30, 44, f)))
    kkeys = [(1, {'sleepy': 1}), (28, {'sleepy': 1}), (36, {'softsmile': 0.9, 'sleepy': 0.1}), (48, {'softsmile': 0.9, 'sleepy': 0.1})]
    C.set_expression(k, f, expr_at(f, kkeys), eye_scale=0.12)
    bpy.context.view_layer.update()
    for nm in ('L', 'R'):
        hx = k.leg[nm][2]
        tgt = Vector((1.07, YC + (hx / abs(hx)) * 0.07 * 1.0 * (-1 if nm == 'R' else 1) * (-1) * (-1), 0.505))
        tgt = Vector((1.0, YC + (0.07 if nm == 'L' else -0.07) * -1, 0.51))
        C.look_at_ik(k, 'leg', nm, tgt, tgt + Vector((0, 0, 1.0)), (k.dims['leg_up'], k.dims['leg_lo']), f)
    for nm in ('L', 'R'):
        sgn = -1 if nm == 'R' else 1
        tgt = Vector((0.30, YC + (0.17 if nm == 'L' else -0.17) * -1, 0.50))
        pole = tgt + Vector((0, (0.5 if nm == 'L' else -0.5) * -1, 0.2))
        C.look_at_ik(k, 'arm', nm, tgt, pole, (k.dims['arm_up'], k.dims['arm_lo']), f)

    # ---- lamp pulse, halo, motes, camera
    pulse = 1 + 0.10 * math.sin(2 * math.pi * t / 1.5) + 0.22 * math.exp(-((f - 50) / 7.0) ** 2)
    lamp_l.data.energy = 230 * pulse
    lamp_l.data.keyframe_insert('energy', frame=f)
    hs = HALO_S * (1 + 0.2 * (pulse - 1))
    halo.scale = (hs, hs, hs)
    halo.keyframe_insert('scale', frame=f)
    for o, p0, ph in motes:
        o.location = p0 + Vector((0.05 * math.sin(t * 0.9 + ph) + 0.02 * t, 0.04 * math.cos(t * 0.7 + ph), 0.035 * math.sin(t * 1.3 + ph * 2) + 0.012 * t))
        o.keyframe_insert('location', frame=f)
        tw = 0.6 + 0.4 * math.sin(t * 3 + ph * 3)
        o.scale = (tw, tw, tw)
        o.keyframe_insert('scale', frame=f)
    aim_cam(CAM_A.lerp(CAM_B, ss(1, NF, f)))
    cam.keyframe_insert('location', frame=f)
    cam.keyframe_insert('rotation_euler', frame=f)


def expr_at(f, keys):
    for (fa, wa), (fb, wb) in zip(keys, keys[1:]):
        if fa <= f <= fb:
            u = 0 if fb == fa else (f - fa) / (fb - fa)
            names = set(wa) | set(wb)
            return {n: lerp(wa.get(n, 0), wb.get(n, 0), u) for n in names if lerp(wa.get(n, 0), wb.get(n, 0), u) > 1e-4}
    return dict(keys[-1][1])


for f in range(1, NF + 1):
    keyframe_set_for_frame(f)
sc.frame_set(1)

if '--save' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'out', 'demo.blend'))

# ------------------------------------------------------------------ render loop
t_all = time.time()
for f in range(F0, F1 + 1, STEP):
    t0 = time.time()
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('FRAME %d %.1fs' % (f, time.time() - t0), flush=True)
print('DONE engine=%s total=%.1fs' % (ENGINE_USED, time.time() - t_all), flush=True)
