"""Maybeville Reel-style DEMO (5 s): dad's two-note whistle at a fair at sunset. Copy of the littlenostalgiahub look,
built with the Round kit (kit/round/common.py).
Run:  blender -b -P scene.py -- main START END [STEP]     frames -> out/frames/f_NNNN.png (540x960, 24 fps)"""
import sys, os, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'round'))
import bpy, bmesh
from mathutils import Vector, Quaternion
import common as C
from common import mat, srgb, box, rbox, sphere, capsule, empty, mat_pattern

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['main', '1', '120']
F0, F1 = int(a[1]), int(a[2])
STEP = int(a[3]) if len(a) > 3 else 1
OUT = os.path.join(HERE, 'out', 'frames')
os.makedirs(OUT, exist_ok=True)
NF = 120
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
random.seed(12)
ss = lambda a_, b_, x: (lambda t: t * t * (3 - 2 * t))(min(max((x - a_) / (b_ - a_), 0.0), 1.0))
lerp = lambda a_, b_, t: a_ + (b_ - a_) * t
FONT_SERIF = 'C:/Windows/Fonts/georgiab.ttf'

# ------------------------------------------------------------------ render
for nm in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try:
        sc.render.engine = nm
        break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, NF
sc.render.image_settings.file_format = 'PNG'
for k, v in (('taa_render_samples', 48), ('use_gtao', True), ('use_shadows', True), ('shadow_ray_count', 2)):
    if hasattr(sc.eevee, k):
        try:
            setattr(sc.eevee, k, v)
        except Exception:
            pass
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    pass

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.72, 0.6, 0.55, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.75

# bloom (soft glow on bulbs, sky and highlights) - compositor, works on Blender 4.x and 5.x
BLOOM = 'off'
try:
    sc.render.use_compositing = True
    if hasattr(sc, 'compositing_node_group'):          # Blender 5.x
        ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        sc.compositing_node_group = ng
        rl = ng.nodes.new('CompositorNodeRLayers'); go = ng.nodes.new('NodeGroupOutput')
    else:                                               # Blender 4.x
        sc.use_nodes = True; ng = sc.node_tree
        rl = ng.nodes['Render Layers']; go = ng.nodes['Composite']
    gl = ng.nodes.new('CompositorNodeGlare')
    for k, v in (('glare_type', 'BLOOM'), ('quality', 'HIGH'), ('threshold', 0.8), ('size', 7)):
        try:
            setattr(gl, k, v)
        except Exception:
            pass
    for k, v in (('Type', 'Bloom'), ('Threshold', 0.8), ('Strength', 0.55), ('Size', 0.6)):
        if k in gl.inputs:
            try:
                gl.inputs[k].default_value = v
            except Exception:
                pass
    ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
    # colour grade: a bit more saturation and contrast (the reels look rich, not milky)
    last = gl.outputs['Image']
    try:
        hs = ng.nodes.new('CompositorNodeHueSat')
        if 'Saturation' in hs.inputs:
            hs.inputs['Saturation'].default_value = 1.08
        ng.links.new(last, hs.inputs['Image']); last = hs.outputs['Image']
        bc = ng.nodes.new('CompositorNodeBrightContrast')
        if 'Contrast' in bc.inputs:
            bc.inputs['Contrast'].default_value = 5
        ng.links.new(last, bc.inputs['Image']); last = bc.outputs['Image']
    except Exception as ex:
        print('GRADE failed:', ex)
    ng.links.new(last, go.inputs[0])
    BLOOM = 'on'
except Exception as ex:
    print('BLOOM failed:', ex)
print('BLOOM', BLOOM)


def shared_sphere(name, r, seg=10, rings=6):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def inst(me, name, loc, parent=None, scale=None):
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.parent = parent; ob.location = loc
    if scale:
        ob.scale = scale
    return ob


def text(body, size, material, loc, parent=None, rot=(math.radians(90), 0, 0), extrude=0.008):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    try:
        cu.font = bpy.data.fonts.load(FONT_SERIF, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new('txt', cu); sc.collection.objects.link(ob)
    ob.data.materials.append(material); ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    return ob


def wire(points, radius, material):
    cu = bpy.data.curves.new('wire', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 1
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    ob = bpy.data.objects.new('wire', cu); sc.collection.objects.link(ob); ob.data.materials.append(material)
    return ob


def sag(p0, p1, n, droop):
    return [tuple(Vector(p0).lerp(Vector(p1), i / n) - Vector((0, 0, droop * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)]


# ------------------------------------------------------------------ materials
M_bulb = mat('bulb', srgb('#ffd38a'), emit=9.0)
M_wire = mat('wirem', srgb('#2a211c'), 0.6)
M_cream = mat('cream', srgb('#f1e4c8'), 0.8)
M_wood = mat('woodc', srgb('#8a5a3a'), 0.75)
M_wood2 = mat('woodd', srgb('#5e3b26'), 0.75)
M_pole = mat('pole', srgb('#6b4a35'), 0.7)

# ground: dirt with soft colour variation + darker trodden path
gm = bpy.data.materials.new('dirt'); gm.use_nodes = True
nt = gm.node_tree; bsdf = nt.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value = 0.95
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8
cr = nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (*srgb('#c4a07c'), 1); cr.color_ramp.elements[1].color = (*srgb('#e4cdaa'), 1)
nt.links.new(nz.outputs['Fac'], cr.inputs[0]); nt.links.new(cr.outputs[0], bsdf.inputs['Base Color'])
bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.25
nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 40
nt.links.new(nz2.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs[0], bsdf.inputs['Normal'])
box('ground', (40, 60, 0.02), gm, (0, 15, -0.01))

# sky backdrop: sunset gradient (emission), hills, ferris wheel
skm = bpy.data.materials.new('sky'); skm.use_nodes = True
nt = skm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.8
tc = nt.nodes.new('ShaderNodeTexCoord'); sp_ = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB')
# golden-hour sky: hot gold at the horizon -> peach -> soft rose -> calm blue-lilac at the top
rp.color_ramp.elements[0].color = (*srgb('#ffd27a'), 1); rp.color_ramp.elements[1].color = (*srgb('#8fa3d6'), 1)
for pos, hx in ((0.30, '#ffb36e'), (0.52, '#f59a7e'), (0.74, '#c995b8')):
    rp.color_ramp.elements.new(pos).color = (*srgb(hx), 1)
nt.links.new(tc.outputs['Generated'], sp_.inputs[0]); nt.links.new(sp_.outputs['Z'], rp.inputs[0])
nt.links.new(rp.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], o_.inputs[0])
box('sky', (90, 0.2, 24), skm, (0, 45, 11))   # spans z -1..23 so the gold/peach band fills the visible sky
box('skytop', (90, 0.2, 40), mat('skytop', srgb('#8fa3d6'), emit=1.8), (0, 45.05, 42))
# low sun disk with a big soft glow, soft clouds, haze cards (fake depth, no volumes)
sphere('sun', 2.2, mat('sund', srgb('#fff2c4'), emit=12), (1, 0.05, 1), None, (-6, 44, 5.5), 32, 16)
haze_m = bpy.data.materials.new('haze'); haze_m.use_nodes = True
hn = haze_m.node_tree
for n in list(hn.nodes):
    hn.nodes.remove(n)
ho = hn.nodes.new('ShaderNodeOutputMaterial'); he = hn.nodes.new('ShaderNodeEmission'); ht = hn.nodes.new('ShaderNodeBsdfTransparent')
hm_ = hn.nodes.new('ShaderNodeMixShader'); htc = hn.nodes.new('ShaderNodeTexCoord'); hsp = hn.nodes.new('ShaderNodeSeparateXYZ')
hr = hn.nodes.new('ShaderNodeMapRange'); hr.inputs['From Min'].default_value = 0.0; hr.inputs['From Max'].default_value = 0.6
hr.inputs['To Min'].default_value = 0.2; hr.inputs['To Max'].default_value = 0.0
he.inputs['Color'].default_value = (*srgb('#ffb877'), 1); he.inputs['Strength'].default_value = 1.0
hn.links.new(htc.outputs['Generated'], hsp.inputs[0]); hn.links.new(hsp.outputs['Z'], hr.inputs['Value'])
hn.links.new(hr.outputs[0], hm_.inputs[0]); hn.links.new(ht.outputs[0], hm_.inputs[1]); hn.links.new(he.outputs[0], hm_.inputs[2])
hn.links.new(hm_.outputs[0], ho.inputs[0])
for k_, v_ in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
    try:
        setattr(haze_m, k_, v_)
    except Exception:
        pass
for hy, hw_ in ((24, 34), (36, 70)):
    hz = box('hazecard', (hw_, 0.01, 8), haze_m, (0, hy, 3.5))
    hz.visible_shadow = False
cm = mat('cloud', srgb('#ffcaa0'), emit=1.9)
for (x, z, sx) in ((-14, 7.5, 5), (-3, 9.5, 6), (11, 8.0, 6), (20, 10.5, 4)):
    for j in range(3):
        sphere('cloud', 1.0, cm, (sx * (0.6 + 0.2 * j), 0.1, 0.45 + 0.15 * j), None, (x + j * sx * 0.4, 43, z + j * 0.3), 20, 10)
M_hill = mat('hill', srgb('#4f5a3c'), 0.9)
M_hill2 = mat('hill2', srgb('#6b6a45'), 0.9)
for i, (x, r) in enumerate(((-14, 9), (-3, 7), (9, 10), (20, 8))):
    sphere('hill', r, M_hill if i % 2 else M_hill2, (1.4, 0.3, 0.35), None, (x, 38, -0.5), 24, 12)
# ferris wheel (slowly turning, bulbs on the rim)
FW = empty('ferris', None, (7.5, 26, 6.2))
fwm = mat('fw', srgb('#e8dcc6'), 0.6)
tor = bpy.data.meshes.new('ring'); bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=False, segments=48, radius=5.0); bm.to_mesh(tor); bm.free()
ring = bpy.data.objects.new('ring', tor); sc.collection.objects.link(ring); ring.parent = FW
ring.rotation_euler = (math.radians(90), 0, 0)
sk = ring.modifiers.new('sk', 'SKIN') if False else None
rcu = wire([(5 * math.cos(t_), 0, 5 * math.sin(t_)) for t_ in [2 * math.pi * i / 48 for i in range(49)]], 0.06, fwm)
rcu.parent = FW
BULB_S = shared_sphere('bulbm', 0.035)
BULB_S.materials.append(M_bulb)
BULB_B = shared_sphere('bulbbig', 0.11)
BULB_B.materials.append(M_bulb)
for i in range(16):
    t_ = 2 * math.pi * i / 16
    wire([(0, 0, 0), (5 * math.cos(t_), 0, 5 * math.sin(t_))], 0.03, fwm).parent = FW
    inst(BULB_B, 'fwb', (5 * math.cos(t_), -0.1, 5 * math.sin(t_)), FW)
    cab = rbox('cab', (0.6, 0.5, 0.5), mat('cab%d' % (i % 3), srgb(('#d9534f', '#f0ad4e', '#5bc0de')[i % 3]), 0.7),
               FW, (5 * math.cos(t_), 0, 5 * math.sin(t_) - 0.4), 0.1)
for lg in (-1, 1):
    wire([(7.5 + lg * 2.5, 26, 0), (7.5, 26, 6.2)], 0.12, fwm)
ring.hide_render = True

# ------------------------------------------------------------------ stalls
STALLS = [  # side, y, sign, main colour, prizes colour set
    (-1, 2.4, 'RING TOSS', '#c8352d'), (1, 3.0, 'CORN DOGS', '#d9772b'),
    (-1, 5.4, 'DUCK POND', '#2f7fb5'), (1, 6.2, 'LEMONADE', '#e0b33a'),
    (-1, 8.6, 'POPCORN', '#c8352d'), (1, 9.4, 'COTTON CANDY', '#d96a9a'),
]
PRIZE_COLS = ['#e74c3c', '#f1c40f', '#3498db', '#2ecc71', '#9b59b6', '#ff8fb1', '#f39c12']
stall_lights = []
for si, (side, y, sign, col) in enumerate(STALLS):
    root = empty('stall%d' % si, None, (side * 2.05, y, 0))
    root.rotation_euler = (0, 0, math.radians(90 if side < 0 else -90))
    stripes = mat_pattern('stripe%d' % si, srgb(col), srgb('#f3e7cf'), 'stripes', scale=2.6, axis='X', rough=0.85)
    box('back', (2.3, 0.06, 2.2), stripes, (0, 0.65, 1.1), root)
    for sx in (-1, 1):
        box('side', (0.06, 1.3, 2.2), stripes, (sx * 1.15, 0.0, 1.1), root)
        capsule('post', 0.05, 2.6, M_cream, (1, 1), root, (sx * 1.12, -0.68, 2.6))
    rbox('counter', (2.3, 0.38, 0.95), M_wood, root, (0, -0.48, 0.475), 0.02)
    box('counterTop', (2.4, 0.46, 0.05), M_wood2, (0, -0.48, 0.97), root)
    box('band', (2.31, 0.02, 0.25), mat('band%d' % si, srgb(col), 0.8), (0, -0.675, 0.62), root)
    aw = box('awning', (2.5, 1.0, 0.05), stripes, (0, -0.75, 2.42), root, (math.radians(-18), 0, 0))
    for k in range(11):   # scalloped edge
        sphere('scal', 0.115, stripes if k % 2 else M_cream, (1, 0.3, 0.8), root, (-1.15 + k * 0.23, -1.23, 2.24), 12, 8)
    for k in range(10):   # bulbs along the edge
        inst(BULB_S, 'eb', (-1.1 + k * 0.245, -1.27, 2.12), root, (1.3, 1.3, 1.3))
    box('signb', (1.7, 0.06, 0.42), M_cream, (0, -0.62, 2.88), root)
    box('signf', (1.78, 0.05, 0.5), M_wood2, (0, -0.6, 2.88), root)
    text(sign, 0.24 if len(sign) < 10 else 0.19, mat('signt%d' % si, srgb(col), 0.6), (0, -0.66, 2.86), root)
    for k in range(5):
        inst(BULB_S, 'sb', (-0.8 + k * 0.4, -0.66, 3.12), root, (1.5, 1.5, 1.5))
    # prize shelves
    for r_ in range(3):
        z = 1.05 + r_ * 0.42
        box('shelf', (2.1, 0.25, 0.03), M_wood2, (0, 0.5, z), root)
        for k in range(8):
            pc = mat('pz%d' % (k % 7), srgb(PRIZE_COLS[(k + r_ + si) % 7]), 0.7)
            x = -0.92 + k * 0.265
            kind = (k + r_ + si) % 3
            if kind == 0:   # plush bear
                sphere('pb', 0.085, pc, (1, 0.9, 1.05), root, (x, 0.48, z + 0.1), 12, 8)
                sphere('ph', 0.065, pc, (1, 1, 1), root, (x, 0.46, z + 0.24), 12, 8)
                for ex_ in (-1, 1):
                    sphere('pe', 0.025, pc, (1, 1, 1), root, (x + ex_ * 0.05, 0.46, z + 0.3), 8, 6)
            elif kind == 1:  # bottle
                capsule('bt', 0.035, 0.2, pc, (1, 1), root, (x, 0.48, z + 0.21))
            else:            # ball
                sphere('bl', 0.07, pc, (1, 1, 1), root, (x, 0.48, z + 0.08), 12, 8)
    # counter props
    for k in range(4):
        capsule('cup', 0.04, 0.12, mat('cupm', srgb('#f6f1e6'), 0.6), (1, 1), root, (-0.6 + k * 0.35, -0.48, 1.12))
    ld = bpy.data.lights.new('stl', 'POINT'); ld.energy = 60; ld.color = (1.0, 0.72, 0.42); ld.shadow_soft_size = 0.4
    lo = bpy.data.objects.new('stl', ld); sc.collection.objects.link(lo); lo.parent = root; lo.location = (0, -0.3, 2.0)
    stall_lights.append(lo)

# string lights across the alley (zigzag), poles, bunting
for k, y in enumerate((0.6, 3.6, 6.6, 9.6, 12.6)):
    for sx in (-1, 1):
        capsule('lpole', 0.045, 3.4, M_pole, (1, 1), None, (sx * 1.55, y, 3.4))
bulbs = []
for k in range(4):
    y0 = 0.6 + k * 3
    for (p0, p1) in (((-1.55, y0, 3.3), (1.55, y0 + 1.5, 3.3)), ((1.55, y0 + 1.5, 3.3), (-1.55, y0 + 3, 3.3))):
        pts = sag(p0, p1, 14, 0.38)
        wire(pts, 0.005, M_wire)
        for p in pts[1:-1]:
            bulbs.append(inst(BULB_S, 'sl', Vector(p) - Vector((0, 0, 0.05)), None, (1.2, 1.2, 1.4)))
FLAG = bpy.data.meshes.new('flag')
FLAG.from_pydata([(-0.09, 0, 0), (0.09, 0, 0), (0, 0, -0.2)], [], [(0, 1, 2)])
flag_mats = [mat('fl%d' % i, srgb(h), 0.8) for i, h in enumerate(('#e74c3c', '#f1c40f', '#3498db', '#f3e7cf', '#2ecc71'))]
for k in range(4):
    y0 = 2.1 + k * 3
    pts = sag((-1.55, y0, 2.75), (1.55, y0, 2.75), 12, 0.25)
    wire(pts, 0.004, M_wire)
    for i, p in enumerate(pts[1:-1]):
        f_ = bpy.data.objects.new('flag', FLAG.copy()); sc.collection.objects.link(f_)
        f_.data.materials.append(flag_mats[(i + k) % 5]); f_.location = p
        f_.rotation_euler = (0, 0, math.radians(90))

# street props: hay bales, barrel, trash can, popcorn box on the ground
M_hay = mat_pattern('hay', srgb('#d6b25e'), srgb('#b8933f'), 'stripes', scale=9, axis='Z', rough=0.95)
for (x, y) in ((-1.35, 1.2), (-1.4, 4.3), (1.35, 7.8)):
    rbox('hay', (0.6, 0.4, 0.38), M_hay, None, (x, y, 0.19), 0.05)
capsule('barrel', 0.22, 0.6, M_wood, (1, 1), None, (1.32, 1.4, 0.6))
capsule('trash', 0.2, 0.7, mat('trash', srgb('#3d6b4f'), 0.6), (1, 1), None, (-1.32, 6.9, 0.7))
box('popc', (0.08, 0.08, 0.12), mat_pattern('popm', srgb('#e74c3c'), srgb('#ffffff'), 'stripes', 40, axis='X'), (0.9, 0.7, 0.06))

# ------------------------------------------------------------------ people
dad = C.make_round_char('dad', 1.82, skin='#d9a27c', hair='#3a2418', top='#3f6b4a', bottom='#5a3e2b', shoes='#3a2a22',
                        hair_style='short', top_pattern='plaid', pattern_color='#d8d0a8', collar=None)
kid = C.make_round_char('kid', 1.12, skin='#efc29c', hair='#8a3f1f', top='#c8402e', bottom='#3f5f8a', shoes='#f2eee6',
                        hair_style='short', head_scale=1.32)
DAD_P = Vector((-0.12, 1.65, 0))
KID_P = Vector((0.62, 1.5, 0))
dad.root.location = DAD_P; kid.root.location = KID_P

CROWD_COLS = [('#2f7fb5', '#3a3a48'), ('#e0b33a', '#5a6a7a'), ('#8e44ad', '#2c3e50'), ('#16a085', '#7f6a5a'),
              ('#d35400', '#34495e'), ('#c0392b', '#566573'), ('#7f8c8d', '#2c3e50'), ('#f39c12', '#4a4a4a'),
              ('#27ae60', '#5d4037'), ('#e84393', '#3d3d5c'), ('#6c5ce7', '#555555'), ('#fd79a8', '#2d3436')]
SKINS = ['#e8b08c', '#c98b62', '#f0c8a4', '#a8714f', '#dca37a']
HAIRS = ['#2b1a12', '#6b3e22', '#c9a15a', '#1c1c1c', '#8a3f1f', '#9e9e9e']
crowd = []
spots = [(-0.9, 4.2, 'walk', 1), (0.7, 5.0, 'stand', 0), (-0.5, 6.4, 'walk', -1), (1.1, 7.2, 'stall', 0), (-1.0, 8.1, 'stall', 0),
         (0.2, 9.0, 'walk', 1), (-0.2, 10.5, 'stand', 0), (0.9, 11.2, 'walk', -1), (-0.8, 12.4, 'walk', 1), (0.4, 13.5, 'stand', 0),
         (-1.3, 3.2, 'stall', 0), (1.2, 4.0, 'stall', 0)]
for i, (x, y, mode, dirn) in enumerate(spots):
    h = random.choice((1.6, 1.7, 1.78, 1.2, 1.65))
    top, bot = CROWD_COLS[i % len(CROWD_COLS)]
    c = C.make_round_char('p%d' % i, h, skin=random.choice(SKINS), hair=random.choice(HAIRS), top=top, bottom=bot,
                          shoes=random.choice(('#f2eee6', '#3a2a22', '#555555')),
                          hair_style=random.choice(('short', 'bun', 'long')), head_scale=1.25 if h < 1.3 else 1.0,
                          top_pattern='plaid' if i % 5 == 3 else None)
    yaw = {'walk': 180 if dirn > 0 else 0, 'stand': random.choice((150, 200, 20)), 'stall': -90 if x < 0 else 90}[mode]
    if mode == 'stall':
        yaw = 90 if x < 0 else -90
    c.root.location = (x, y, 0); c.root.rotation_euler = (0, 0, math.radians(yaw))
    C.set_expression(c, 1, random.choice(('smile', 'softsmile', 'happy', 'neutral')))
    crowd.append((c, Vector((x, y, 0)), mode, dirn, random.uniform(0, 6)))
# a crowd kid with a balloon
bk = crowd[1][0]
bal = sphere('balloon', 0.16, mat('ball', srgb('#e74c3c'), 0.3, spec=0.6), (1, 1, 1.15), None, (0.95, 5.0, 2.05), 18, 12)
wire([(0.95, 5.0, 1.87), (0.85, 5.02, 1.0)], 0.003, mat('str', srgb('#eeeeee'), 0.5))

# music notes (two)
M_note = mat('note', srgb('#fff3d6'), emit=3.0)
notes = []
for i in range(2):
    n0 = empty('note%d' % i)
    sphere('nh', 0.045, M_note, (1.3, 0.4, 0.95), n0, (0, 0, 0), 14, 8).rotation_euler = (0, math.radians(-25), 0)
    box('ns', (0.012, 0.01, 0.16), M_note, (0.05, 0, 0.08), n0)
    box('nf', (0.06, 0.01, 0.02), M_note, (0.075, 0, 0.15), n0, (0, math.radians(30), 0))
    n0.scale = (0, 0, 0)
    notes.append(n0)

# ------------------------------------------------------------------ light & camera
def light(name, kind, e, col, loc, aim, size=1.0, angle=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = e; ld.color = col
    if kind == 'AREA':
        ld.size = size
    if angle is not None:
        ld.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob
# golden hour: low sun BEHIND the scene (rim light + long shadows toward camera), warm soft front fill, cool sky fill
light('sun', 'SUN', 7.0, (1.0, 0.62, 0.32), (-3, 20, 3.0), (0, 0, 0), angle=2.5)
light('key', 'AREA', 280, (1.0, 0.84, 0.68), (1.8, -2.2, 2.4), (0, 1.6, 1.1), size=3)
light('fill', 'AREA', 120, (0.72, 0.78, 1.0), (-2.0, -1.8, 1.6), (0, 1.6, 1.0), size=3)

cd = bpy.data.cameras.new('cam'); cd.lens = 35
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
focus = empty('focus', None, (0.15, 1.6, 1.2)); cd.dof.focus_object = focus
CAM_T = Vector((0.18, 1.6, 1.35))
CAM_A = Vector((0.35, -1.75, 1.1))
CAM_B = CAM_A.lerp(CAM_T, 0.08)


def aim_cam(p):
    cam.location = p
    cam.rotation_euler = (CAM_T - p).to_track_quat('-Z', 'Y').to_euler()


# ------------------------------------------------------------------ animation
def expr_at(f, keys):
    for (fa, wa), (fb, wb) in zip(keys, keys[1:]):
        if fa <= f <= fb:
            u = 0 if fb == fa else ss(fa, fb, f)
            names = set(wa) | set(wb)
            return {n: lerp(wa.get(n, 0), wb.get(n, 0), u) for n in names if lerp(wa.get(n, 0), wb.get(n, 0), u) > 1e-4}
    return dict(keys[-1][1])


I = Quaternion((1, 0, 0, 0))


def rest_arm(c, nm, f, out_deg=7, fwd_deg=0):
    sj, ej, _ = c.arm[nm]
    sgn = 1 if nm == 'L' else -1
    sj.rotation_quaternion = Quaternion((0, 1, 0), math.radians(-out_deg * sgn)) @ Quaternion((1, 0, 0), math.radians(fwd_deg))
    ej.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-8))
    sj.keyframe_insert('rotation_quaternion', frame=f); ej.keyframe_insert('rotation_quaternion', frame=f)


def rest_legs(c, f):
    for nm in ('L', 'R'):
        hj, kj, _ = c.leg[nm]
        hj.rotation_quaternion = I; kj.rotation_quaternion = I
        hj.keyframe_insert('rotation_quaternion', frame=f); kj.keyframe_insert('rotation_quaternion', frame=f)


def head_world(c, local):
    return c.head.matrix_world @ Vector(local)


HAND = Vector((0.28, 1.5, 0.86))   # where dad's and kid's hands meet


def frame_set(f):
    t = f / 24.0
    sc.frame_set(f)
    # ---------------- DAD
    d = dad
    idl = C.idle(d, f, seed=2)
    d.pelvis.location = (idl['sway'], 0, d.dims['hip_h']); d.pelvis.keyframe_insert('location', frame=f)
    d.spine.scale = (1, 1, idl['breath']); d.spine.keyframe_insert('scale', frame=f)
    look_kid = ss(70, 84, f)
    scan = (1 - ss(26, 36, f)) * 28 * math.sin(t * 2.4)
    d.head.rotation_euler = (math.radians(lerp(-4 + idl['pitch'], 16, look_kid)), 0,
                             math.radians(lerp(scan + idl['yaw'], 30, look_kid)))
    d.head.keyframe_insert('rotation_euler', frame=f)
    dk = [(1, {'worried': 1}), (26, {'worried': 0.6, 'neutral': 0.4}), (34, {'whistle': 1}), (60, {'whistle': 1}),
          (70, {'smile': 1}), (84, {'laugh': 1}), (120, {'smile': 0.7, 'laugh': 0.3})]
    C.set_expression(d, f, expr_at(f, dk), eye_scale=None if f > 30 else None)
    rest_legs(d, f)
    # left hand holds the kid's hand
    bpy.context.view_layer.update()
    shL = d.arm['L'][0].matrix_world.translation
    C.look_at_ik(d, 'arm', 'L', HAND, shL + Vector((0.4, 0.15, -0.2)), (d.dims['arm_up'], d.dims['arm_lo']), f)
    # right hand: up to the mouth for the whistle
    r = ss(24, 34, f) * (1 - ss(60, 70, f))
    if r < 0.01:
        rest_arm(d, 'R', f)
    else:
        R_ = d.dims['R']
        mouth = head_world(d, (0.0, -R_ * 0.88 - 0.05, R_ + 0.06 * d.s - R_ * 0.40 - 0.09 * d.s))
        shR = d.arm['R'][0].matrix_world.translation
        C.look_at_ik(d, 'arm', 'R', mouth, shR + Vector((-0.5, -0.1, -0.5)), (d.dims['arm_up'], d.dims['arm_lo']), f, w=r)
    # ---------------- KID
    k = kid
    ik_ = C.idle(k, f, seed=5, breath=1.2)
    k.pelvis.location = (ik_['sway'], 0, k.dims['hip_h']); k.pelvis.keyframe_insert('location', frame=f)
    k.spine.scale = (1, 1, ik_['breath']); k.spine.keyframe_insert('scale', frame=f)
    up = ss(42, 54, f)
    k.head.rotation_euler = (math.radians(lerp(-2, -26, up) + ik_['pitch']), 0,
                             math.radians(lerp(35 + 10 * math.sin(t * 1.3), -32, up)))
    k.head.keyframe_insert('rotation_euler', frame=f)
    tw = C.talk_weight(f, [(88, 112)])
    kk = [(1, {'surprised': 0.6, 'smile': 0.4}), (40, {'smile': 1}), (54, {'joy': 1}), (84, {'laugh': 1}), (120, {'laugh': 1})]
    e = expr_at(f, kk)
    if tw > 0:
        e = {n: v * (1 - tw) for n, v in e.items()}; e['talk'] = tw
    C.set_expression(k, f, e, eye_scale=C.blink_amount(f, [22]) * 1.0 if f < 50 else None)
    rest_legs(k, f)
    bpy.context.view_layer.update()
    shKR = k.arm['R'][0].matrix_world.translation
    C.look_at_ik(k, 'arm', 'R', HAND + Vector((0.02, -0.01, 0.0)), shKR + Vector((0.3, -0.2, -0.4)), (k.dims['arm_up'], k.dims['arm_lo']), f)
    rest_arm(k, 'L', f, 10, 5 * math.sin(t * 2))
    # ---------------- notes: pop at f40 and f52, float up-right, fade
    R_ = d.dims['R']
    base = head_world(d, (-R_ * 0.9, -R_ * 1.1, R_ * 1.0))
    for i, f0 in enumerate((40, 52)):
        u = (f - f0) / 30.0
        if 0 <= u <= 1:
            pop = min(1.0, (f - f0) / 5.0) * (1 + 0.25 * math.sin(min(1, (f - f0) / 8) * math.pi))
            sc_ = pop * (1 - ss(0.7, 1.0, u)) * 1.4
            notes[i].location = base + Vector((-0.12 * u + 0.05 * math.sin(u * 7), -0.05, 0.45 * u + i * 0.04))
        else:
            sc_ = 0
        notes[i].scale = (sc_, sc_, sc_)
        notes[i].keyframe_insert('scale', frame=f); notes[i].keyframe_insert('location', frame=f)
    # ---------------- crowd
    for c, p0, mode, dirn, ph in crowd:
        if mode == 'walk':
            sp = 0.55
            c.root.location = p0 + Vector((0, dirn * sp * t, 0.012 * abs(math.sin(t * 6 + ph))))
            c.root.keyframe_insert('location', frame=f)
            sw = math.sin(t * 6 + ph)
            for nm, sg in (('L', 1), ('R', -1)):
                hj, kj, _ = c.leg[nm]
                hj.rotation_quaternion = Quaternion((1, 0, 0), math.radians(22 * sw * sg))
                kj.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-max(0, -sw * sg) * 30))
                hj.keyframe_insert('rotation_quaternion', frame=f); kj.keyframe_insert('rotation_quaternion', frame=f)
                rest_arm(c, nm, f, 6, -18 * sw * sg)
        else:
            idc = C.idle(c, f, seed=int(ph * 10))
            c.head.rotation_euler = (math.radians(idc['pitch']), 0, math.radians(idc['yaw'] * 2))
            c.head.keyframe_insert('rotation_euler', frame=f)
            for nm in ('L', 'R'):
                rest_arm(c, nm, f, 6, 0)
    # ---------------- lights twinkle, balloon bob, ferris wheel, camera push
    for i, b in enumerate(bulbs):
        s_ = 1.2 * (0.85 + 0.15 * math.sin(t * 3 + i * 1.7))
        b.scale = (s_, s_, s_ * 1.15); b.keyframe_insert('scale', frame=f)
    bal.location = (0.95 + 0.03 * math.sin(t * 1.5), 5.0, 2.05 + 0.03 * math.sin(t * 2.1)); bal.keyframe_insert('location', frame=f)
    FW.rotation_euler = (0, math.radians(-4 * t), 0); FW.keyframe_insert('rotation_euler', frame=f)
    aim_cam(CAM_A.lerp(CAM_B, ss(1, NF, f)))
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)


for f in range(1, NF + 1):
    frame_set(f)
sc.frame_set(1)

t_all = time.time()
for f in range(F0, F1 + 1, STEP):
    t0 = time.time()
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('FRAME %d %.1fs' % (f, time.time() - t0), flush=True)
print('DONE total=%.1fs' % (time.time() - t_all), flush=True)
