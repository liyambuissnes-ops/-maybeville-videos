"""REMAKE of the littlenostalgiahub dad's-whistle reel (quality test). Cycles on the GPU.
Shot 1 (f1-60): high angle down the fair alley, dad + kid, crowd walking.  Shot 2 (f61-120): close-up of dad whistling, notes rise.
Run:  blender -b -P scene.py -- main START END [STEP]     env SAMPLES (default 64)"""
import sys, os, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'round'))
import bpy, bmesh
from mathutils import Vector, Quaternion, Euler
from common import mat, srgb, box, rbox, sphere, capsule, empty, mat_pattern

a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['main', '1', '120']
F0, F1 = int(a[1]), int(a[2])
STEP = int(a[3]) if len(a) > 3 else 1
OUT = os.path.join(HERE, 'out', 'frames'); os.makedirs(OUT, exist_ok=True)
NF = 120
sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
random.seed(7)
ss = lambda a_, b_, x: (lambda t: t * t * (3 - 2 * t))(min(max((x - a_) / (b_ - a_), 0.0), 1.0))
lerp = lambda a_, b_, t: a_ + (b_ - a_) * t
FONT = 'C:/Windows/Fonts/georgiab.ttf'

# ------------------------------------------------------------------ Cycles on the GPU
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
DEV = 'CPU'
for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try:
        pr.compute_device_type = t; pr.get_devices()
        gp = [d for d in pr.devices if d.type == t]
        if gp:
            for d in pr.devices:
                d.use = d.type == t
            sc.cycles.device = 'GPU'; DEV = t
            break
    except Exception:
        pass
print('DEVICE', DEV)
sc.cycles.samples = int(os.environ.get('SAMPLES', '64'))
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception:
    pass
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 4
sc.cycles.use_adaptive_sampling = True
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, NF
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.05
except Exception:
    pass

# sky: physical sky, low warm sun
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes['Background']
SUN_EL, SUN_AZ = 24.0, 215.0   # warm afternoon sun, behind-left of the camera, soft not harsh
try:
    sky = nt.nodes.new('ShaderNodeTexSky')
    for typ in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING'):
        try:
            sky.sky_type = typ; break
        except Exception:
            pass
    sky.sun_elevation = math.radians(SUN_EL); sky.sun_rotation = math.radians(SUN_AZ)
    for k, v in (('altitude', 300), ('air_density', 1.4), ('dust_density', 3.0), ('sun_disc', False)):
        try:
            setattr(sky, k, v)
        except Exception:
            pass
    # warm the sky light: the reel's ambient is golden, not blue
    tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = 1.0; tint.inputs[7].default_value = (1.0, 0.66, 0.42, 1)
    nt.links.new(sky.outputs[0], tint.inputs[6]); nt.links.new(tint.outputs[2], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.6
except Exception as ex:
    print('SKY fallback', ex); bg.inputs['Color'].default_value = (0.9, 0.6, 0.4, 1)
sun_d = bpy.data.lights.new('sun', 'SUN'); sun_d.energy = 3.2; sun_d.color = (1.0, 0.78, 0.55); sun_d.angle = math.radians(6)
sun = bpy.data.objects.new('sun', sun_d); sc.collection.objects.link(sun)
sun.rotation_euler = Euler((math.radians(90 - SUN_EL), 0, math.radians(SUN_AZ - 90)))
# big soft warm fill from the camera side (bounce light, keeps faces and shadows gentle)
fl = bpy.data.lights.new('fill', 'AREA'); fl.energy = 450; fl.size = 6; fl.color = (1.0, 0.74, 0.5)
flo = bpy.data.objects.new('fill', fl); sc.collection.objects.link(flo); flo.location = (2.5, -6, 4.5)
flo.rotation_euler = (Vector((0, 2, 1)) - flo.location).to_track_quat('-Z', 'Y').to_euler()
try:
    flo.visible_glossy = False
except Exception:
    pass


# ------------------------------------------------------------------ helpers
def shared(name, r, seg=10, rings=6):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def inst(me, name, loc, parent=None, scale=None):
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.parent = parent; ob.location = loc
    if scale:
        ob.scale = scale
    return ob


def cyl(name, r, h, material, parent=None, loc=(0, 0, 0), seg=28, r2=None, smooth=True):
    """cylinder standing on loc (bottom at loc.z), optional taper to r2 at the top"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts:
        v.co.z += h / 2
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    ob.data.materials.append(material); ob.parent = parent; ob.location = loc
    if smooth:
        for p in me.polygons:
            p.use_smooth = abs(p.normal.z) < 0.5
        m = ob.modifiers.new('bev', 'BEVEL'); m.width = min(r, h) * 0.18; m.segments = 3; m.limit_method = 'ANGLE'
    return ob


def text(body, size, material, loc, parent=None, rot=(math.radians(90), 0, 0)):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size; cu.extrude = 0.006
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new('t', cu); sc.collection.objects.link(ob); ob.data.materials.append(material)
    ob.parent = parent; ob.location = loc; ob.rotation_euler = rot
    return ob


def wire(points, radius, material):
    cu = bpy.data.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 1
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    ob = bpy.data.objects.new('w', cu); sc.collection.objects.link(ob); ob.data.materials.append(material)
    return ob


def sag(p0, p1, n, droop):
    return [tuple(Vector(p0).lerp(Vector(p1), i / n) - Vector((0, 0, droop * 4 * (i / n) * (1 - i / n)))) for i in range(n + 1)]


def tartan(name, base, bands, rough=0.85, scale=1.0):
    """layered tartan: bands = [(rgb, freq, width, strength)], applied on object X and Z"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt_ = m.node_tree
    b = nt_.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    tc = nt_.nodes.new('ShaderNodeTexCoord'); sp = nt_.nodes.new('ShaderNodeSeparateXYZ')
    nt_.links.new(tc.outputs['Object'], sp.inputs[0])
    last = None
    col_node = nt_.nodes.new('ShaderNodeRGB'); col_node.outputs[0].default_value = (*base, 1); last = col_node.outputs[0]
    for (rgb, fq, wd, st) in bands:
        facs = []
        for ax in ('X', 'Z'):
            mu = nt_.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = fq * scale
            fr = nt_.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
            lt = nt_.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = wd
            nt_.links.new(sp.outputs[ax], mu.inputs[0]); nt_.links.new(mu.outputs[0], fr.inputs[0]); nt_.links.new(fr.outputs[0], lt.inputs[0])
            facs.append(lt.outputs[0])
        ad = nt_.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
        nt_.links.new(facs[0], ad.inputs[0]); nt_.links.new(facs[1], ad.inputs[1])
        ml = nt_.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = st * 0.5; ml.use_clamp = True
        nt_.links.new(ad.outputs[0], ml.inputs[0])
        mx = nt_.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        nt_.links.new(ml.outputs[0], mx.inputs[0]); nt_.links.new(last, mx.inputs[6]); mx.inputs[7].default_value = (*rgb, 1)
        last = mx.outputs[2]
    nt_.links.new(last, b.inputs['Base Color'])
    return m


def stripes(name, c1, c2, freq, axis='X', rough=0.8):
    return mat_pattern(name, srgb(c1), srgb(c2), 'stripes', scale=freq, axis=axis, rough=rough)


_DISC = None


def _disc_mesh():
    """unit disc in the XZ plane (faces -Y), ringed so it can bend onto a curved head"""
    global _DISC
    if _DISC is None:
        me = bpy.data.meshes.new('disc'); bm = bmesh.new()
        center = bm.verts.new((0, 0, 0)); rings = []
        SEG, RINGS = 24, 4
        for r in range(1, RINGS + 1):
            rings.append([bm.verts.new((math.cos(2 * math.pi * i / SEG) * r / RINGS, 0, math.sin(2 * math.pi * i / SEG) * r / RINGS)) for i in range(SEG)])
        for i in range(SEG):
            bm.faces.new((center, rings[0][(i + 1) % SEG], rings[0][i]))
        for r in range(RINGS - 1):
            for i in range(SEG):
                bm.faces.new((rings[r][i], rings[r][(i + 1) % SEG], rings[r + 1][(i + 1) % SEG], rings[r + 1][i]))
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        _DISC = me
    return _DISC


def decal(name, material, parent, loc, scale, target, rot=0.0):
    ob = bpy.data.objects.new(name, _disc_mesh().copy()); sc.collection.objects.link(ob)
    ob.data.materials.append(material); ob.parent = parent; ob.location = loc; ob.scale = scale
    ob.rotation_euler = (0, math.radians(rot), 0)
    sw = ob.modifiers.new('wrap', 'SHRINKWRAP'); sw.target = target
    sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'OUTSIDE_SURFACE'; sw.offset = 0.0007
    try:
        ob.visible_shadow = False
    except Exception:
        pass
    return ob


# ------------------------------------------------------------------ peg-doll people (reel look)
class P:
    pass


def peg(name, h, skin, hair, top_mat, pants, shoes, kid=False, hat=None):
    """wooden-toy figure: ball head on a cylinder body, cylinder arms with cuffs, dot eyes. Forward = -Y."""
    c = P(); s = h / 1.75; c.s = s
    Ms, Mh, Mp, Msh = mat(name + 'sk', srgb(skin), 0.6), mat(name + 'h', srgb(hair), 0.7), mat(name + 'p', srgb(pants), 0.85), mat(name + 'sh', srgb(shoes), 0.6)
    Mdark = mat('eye', srgb('#151010'), 0.4)
    hs = 1.25 if kid else 1.0
    leg_l = (0.42 if kid else 0.78) * s
    body_h = (0.62 if kid else 0.66) * s
    br = 0.2 * s
    c.root = empty(name + 'root')
    c.pelvis = empty(name + 'pel', c.root, (0, 0, leg_l)); c.pz = leg_l
    c.legs = []
    for sg in (-1, 1):
        hj = empty(name + 'hip', c.pelvis, (sg * 0.085 * s, 0, 0)); hj.rotation_mode = 'QUATERNION'
        cyl(name + 'leg', 0.075 * s, leg_l, Mp, hj, (0, 0, -leg_l))
        rbox(name + 'shoe', (0.15 * s, 0.24 * s, 0.09 * s), Msh, hj, (0, -0.04 * s, -leg_l + 0.04 * s), 0.035 * s)
        c.legs.append(hj)
    c.body = empty(name + 'body', c.pelvis, (0, 0, 0))
    cyl(name + 'torso', br, body_h, top_mat, c.body, (0, 0, 0), 36)
    sphere(name + 'shoulder', br, top_mat, (1, 1, 0.42), c.body, (0, 0, body_h), 32, 14)
    c.neck = empty(name + 'neck', c.body, (0, 0, body_h + 0.04 * s))
    cyl(name + 'neckc', 0.06 * s, 0.09 * s, Ms, c.neck, (0, 0, -0.03 * s))
    R = 0.2 * s * hs; c.R = R
    c.head = empty(name + 'head', c.neck, (0, 0, 0.05 * s))
    hc = R * 0.95
    skull = sphere(name + 'skull', R, Ms, (1, 0.97, 1.0), c.head, (0, 0, hc), 48, 28)
    # hair: cap over the top/back + a short swoop at the front
    sphere(name + 'hair', R * 1.04, Mh, (1.0, 1.0, 0.62), c.head, (0, R * 0.12, hc + R * 0.5), 32, 16)
    sphere(name + 'swoop', R * 0.7, Mh, (1.25, 0.55, 0.32), c.head, (R * 0.12, -R * 0.62, hc + R * 0.74), 24, 12)
    # face: dot eyes, dash brows, small mouth (shape changes per frame)
    # face = flat STICKERS wrapped onto the head (shrinkwrap), nothing sticks out (user, Dec 3)
    fy = -R * 1.05
    c.eyes = []
    for sg in (-1, 1):
        c.eyes.append(decal(name + 'eye', Mdark, c.head, (sg * R * 0.33, fy, hc + R * 0.06), (R * 0.065, 1, R * 0.09), skull))
        decal(name + 'brow', Mdark, c.head, (sg * R * 0.35, fy, hc + R * 0.31), (R * 0.1, 1, R * 0.018), skull, rot=0)
    c.mouth = decal(name + 'mouth', mat('mouth', srgb('#3a1814'), 0.5), c.head, (0, fy, hc - R * 0.3), (R * 0.1, 1, R * 0.028), skull)
    c.arms = []
    for sg in (-1, 1):
        sj = empty(name + 'sh', c.body, (sg * (br + 0.045 * s), 0, body_h - 0.06 * s)); sj.rotation_mode = 'QUATERNION'
        al = (0.5 if kid else 0.6) * s
        cyl(name + 'arm', 0.058 * s, al, top_mat, sj, (0, 0, -al))
        cyl(name + 'cuff', 0.062 * s, 0.05 * s, top_mat, sj, (0, 0, -al))
        sphere(name + 'hand', 0.05 * s, Ms, (0.85, 1, 1.15), sj, (0, 0, -al - 0.04 * s), 14, 10)
        c.arms.append(sj)
    if hat:
        cyl(name + 'hatb', R * 1.15, 0.02 * s, mat(name + 'hat', srgb(hat), 0.7), c.head, (0, 0, hc + R * 0.62))
        cyl(name + 'hatt', R * 0.72, R * 0.55, mat(name + 'hat', srgb(hat), 0.7), c.head, (0, 0, hc + R * 0.62))
    return c


def walk(c, f, speed, ph, amp=24):
    t = f / 24.0
    sw = math.sin(t * speed * 7 + ph)
    for i, hj in enumerate(c.legs):
        hj.rotation_quaternion = Quaternion((1, 0, 0), math.radians(amp * sw * (1 if i else -1)))
        hj.keyframe_insert('rotation_quaternion', frame=f)
    for i, sj in enumerate(c.arms):
        sj.rotation_quaternion = Quaternion((0, 1, 0), math.radians(6 * (1 if i else -1))) @ Quaternion((1, 0, 0), math.radians(-amp * 0.7 * sw * (1 if i else -1)))
        sj.keyframe_insert('rotation_quaternion', frame=f)
    # body: dips when the legs are apart, rises when they pass; small roll + twist with each step
    c.pelvis.location = (0, 0, c.pz + 0.022 * c.s * (1 - abs(sw)))
    c.pelvis.keyframe_insert('location', frame=f)
    c.body.rotation_euler = (math.radians(2.5), math.radians(2.5 * sw), math.radians(4 * sw))
    c.body.keyframe_insert('rotation_euler', frame=f)
    return abs(sw)


def point_arm(c, i, target, f):
    """aim arm i (0 = character's right/-X, 1 = left/+X) so the hand points at a world target"""
    bpy.context.view_layer.update()
    sj = c.arms[i]
    d = Vector(target) - sj.matrix_world.translation
    loc = sj.parent.matrix_world.to_3x3().inverted() @ d
    sj.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(loc.normalized())
    sj.keyframe_insert('rotation_quaternion', frame=f)


# ------------------------------------------------------------------ ground: dirt + straw bits
gm = bpy.data.materials.new('dirt'); gm.use_nodes = True; g = gm.node_tree; gb = g.nodes['Principled BSDF']
gb.inputs['Roughness'].default_value = 0.95
n1 = g.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.2; n1.inputs['Detail'].default_value = 10
cr = g.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (*srgb('#7d4527'), 1); cr.color_ramp.elements[1].color = (*srgb('#b06b3e'), 1)
g.links.new(n1.outputs['Fac'], cr.inputs[0]); g.links.new(cr.outputs[0], gb.inputs['Base Color'])
bp = g.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
n2 = g.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 60
g.links.new(n2.outputs['Fac'], bp.inputs['Height']); g.links.new(bp.outputs[0], gb.inputs['Normal'])
gme = bpy.data.meshes.new('ground'); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30); bm.to_mesh(gme); bm.free()
ground = bpy.data.objects.new('ground', gme); sc.collection.objects.link(ground); ground.location = (0, 12, 0)
gme.materials.append(gm)
# straw: hair particles instancing a thin stick
stm = bpy.data.meshes.new('straw'); bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x * 0.09, v.co.y * 0.012, v.co.z * 0.006))) for v in bm.verts]
bm.to_mesh(stm); bm.free()
straw = bpy.data.objects.new('strawob', stm); sc.collection.objects.link(straw); straw.location = (0, -50, -5)
stm.materials.append(mat('straw', srgb('#d6b876'), 0.85))
ps = ground.modifiers.new('straw', 'PARTICLE_SYSTEM').particle_system
pst = ps.settings; pst.type = 'HAIR'; pst.count = 600; pst.hair_length = 1.0; pst.render_type = 'OBJECT'
pst.instance_object = straw; pst.use_rotations = True; pst.rotation_mode = 'NOR'; pst.phase_factor_random = 2.0
pst.rotation_factor_random = 0.06; pst.particle_size = 0.45; pst.size_random = 0.7
try:
    pst.use_advanced_hair = True
except Exception:
    pass

# dense straw on the walking area (the reel's ground is covered in it)
sme = bpy.data.meshes.new('strawpatch'); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1); bm.to_mesh(sme); bm.free()
patch = bpy.data.objects.new('strawpatch', sme); sc.collection.objects.link(patch)
patch.location = (0.4, 4.0, 0.002); patch.scale = (3.2, 8.0, 1); patch.hide_render = False
sme.materials.append(gm)
ps2 = patch.modifiers.new('straw2', 'PARTICLE_SYSTEM').particle_system
ps2.settings = pst.copy(); ps2.settings.count = 5500
patch.show_instancer_for_render = False

# ------------------------------------------------------------------ tents (left side), signs, bulbs
M_wood = mat('wood', srgb('#6e4a30'), 0.7); M_wood2 = mat('wood2', srgb('#4a3020'), 0.7)
M_cream = mat('cream', srgb('#efe2c4'), 0.8)
M_bulb = mat('bulb', srgb('#ffd08a'), emit=8)
BULB = shared('bulb', 0.03); BULB.materials.append(M_bulb)
M_wire = mat('wirem', srgb('#1e1814'), 0.6)
TENTS = [(-1.2, 'BALLOONS', '#b8322c', '#efe2c4', '#7c1f1c'), (1.4, 'RING TOSS', '#b8322c', '#efe2c4', '#7c1f1c'),
         (4.0, 'CORN DOGS', '#2f6b4f', '#efe2c4', '#1f3f3a'), (6.6, 'LEMONADE', '#c79a2e', '#efe2c4', '#5a3c1c'),
         (9.2, 'TICKETS', '#b8322c', '#efe2c4', '#1f3f3a'), (11.8, 'POPCORN', '#2f6b4f', '#efe2c4', '#7c1f1c')]
PRIZE = ['#e74c3c', '#f1c40f', '#3498db', '#2ecc71', '#9b59b6', '#ff8fb1']
for i, (y, sign, c1, c2, board) in enumerate(TENTS):
    r_ = empty('tent', None, (-2.4, y, 0)); r_.rotation_euler = (0, 0, math.radians(90))  # front faces +X
    sm = stripes('st%d' % i, c1, c2, 3.2, 'X')
    box('back', (2.4, 0.05, 2.3), sm, (0, 0.9, 1.15), r_)
    for sx in (-1, 1):
        box('side', (0.05, 1.8, 2.3), stripes('sts%d' % i, c1, c2, 3.2, 'Y'), (sx * 1.2, 0, 1.15), r_)
        cyl('post', 0.05, 2.9, M_wood, r_, (sx * 1.18, -0.9, 0))
    # peaked striped roof
    rme = bpy.data.meshes.new('roof')
    rme.from_pydata([(-1.3, -1.0, 2.3), (1.3, -1.0, 2.3), (1.3, 1.0, 2.3), (-1.3, 1.0, 2.3), (-1.3, 0, 3.0), (1.3, 0, 3.0)], [],
                    [(0, 1, 5, 4), (3, 2, 5, 4), (0, 3, 4), (1, 2, 5)])
    ro = bpy.data.objects.new('roof', rme); sc.collection.objects.link(ro); ro.parent = r_
    rme.materials.append(sm); ro.modifiers.new('sol', 'SOLIDIFY').thickness = 0.03
    # scalloped valance + bulbs
    for k in range(12):
        sphere('val', 0.11, sm if k % 2 else M_cream, (1, 0.25, 0.9), r_, (-1.1 + k * 0.2, -1.02, 2.22), 12, 8)
    for k in range(11):
        inst(BULB, 'b', (-1.0 + k * 0.2, -1.06, 2.08), r_)
    for sx in (-1, 1):
        for k in range(6):
            inst(BULB, 'b', (sx * 1.13, -0.95, 0.6 + k * 0.28), r_)
    # counter + prizes
    rbox('counter', (2.3, 0.4, 0.9), mat('cnt%d' % i, srgb(c1), 0.8), r_, (0, -0.7, 0.45), 0.02)
    box('ctop', (2.4, 0.5, 0.05), M_wood, (0, -0.7, 0.92), r_)
    for row in range(3):
        z = 1.05 + row * 0.38
        box('shelf', (2.2, 0.3, 0.03), M_wood2, (0, 0.7, z), r_)
        for k in range(9):
            pm = mat('pz%d' % ((k + row + i) % 6), srgb(PRIZE[(k + row + i) % 6]), 0.7)
            x = -0.96 + k * 0.24
            if (k + row) % 2:
                sphere('pz', 0.08, pm, (1, 0.9, 1.1), r_, (x, 0.68, z + 0.1), 12, 8)
                sphere('pzh', 0.06, pm, (1, 1, 1), r_, (x, 0.66, z + 0.23), 12, 8)
            else:
                cyl('btl', 0.035, 0.2, pm, r_, (x, 0.68, z))
    # hanging sign board with serif text
    box('board', (1.6, 0.05, 0.42), mat('bd%d' % i, srgb(board), 0.6), (0, -1.08, 2.62), r_)
    box('bframe', (1.68, 0.04, 0.5), mat('gold', srgb('#b8913c'), 0.4), (0, -1.06, 2.62), r_)
    text(sign, 0.21 if len(sign) < 9 else 0.18, M_cream, (0, -1.115, 2.6), r_)
    ld = bpy.data.lights.new('tl', 'POINT'); ld.energy = 40; ld.color = (1, 0.7, 0.4); ld.shadow_soft_size = 0.5
    lo = bpy.data.objects.new('tl', ld); sc.collection.objects.link(lo); lo.parent = r_; lo.location = (0, -0.2, 1.9)

# string lights across the alley + right-side poles
for y in (6.0, 9.0, 12.0):
    cyl('lpole', 0.05, 3.6, M_wood, None, (2.6, y, 0))
    for p0, p1 in (((-1.25, y, 2.95), (2.6, y + 1.5, 3.5)), ((2.6, y, 3.5), (-1.25, y + 3.0, 2.95))):
        pts = sag(p0, p1, 18, 0.35); wire(pts, 0.006, M_wire)
        for p in pts[1:-1]:
            inst(BULB, 'sb', Vector(p) - Vector((0, 0, 0.05)))

# background: hills with low-poly trees, red ferris wheel, far tents
M_hill = mat('hill', srgb('#5d6b3a'), 0.9)
for x, y, r in ((-12, 26, 9), (0, 30, 11), (12, 27, 10), (24, 30, 9)):
    sphere('hill', r, M_hill, (1.4, 0.8, 0.45), None, (x, y, -1.5), 28, 14)
for k in range(26):
    x = random.uniform(-14, 22); y = random.uniform(18, 26)
    tm = mat('tree%d' % (k % 3), srgb(('#2f5a33', '#3d6b3a', '#24482c')[k % 3]), 0.85)
    cyl('trunk', 0.12, 0.8, M_wood2, None, (x, y, 0), 8, smooth=False)
    t_ = sphere('crown', random.uniform(1.0, 1.7), tm, (1, 1, 1.25), None, (x, y, 2.0), 8, 6)
    for p in t_.data.polygons:
        p.use_smooth = False
FW = empty('fw', None, (7.5, 17, 6.5))
M_red = mat('fwred', srgb('#b8322c'), 0.5)
ring = wire([(5 * math.cos(t_), 0, 5 * math.sin(t_)) for t_ in [2 * math.pi * i / 64 for i in range(65)]], 0.09, M_red); ring.parent = FW
ring2 = wire([(4.6 * math.cos(t_), 0.3, 4.6 * math.sin(t_)) for t_ in [2 * math.pi * i / 64 for i in range(65)]], 0.06, M_red); ring2.parent = FW
for i in range(16):
    t_ = 2 * math.pi * i / 16
    wire([(0, 0, 0), (5 * math.cos(t_), 0, 5 * math.sin(t_))], 0.035, M_red).parent = FW
    inst(BULB, 'fb', (5 * math.cos(t_), -0.1, 5 * math.sin(t_)), FW, (2.2, 2.2, 2.2))
    rbox('cab', (0.6, 0.5, 0.55), mat('cab%d' % (i % 3), srgb(('#e8d6a8', '#b8322c', '#2f6b4f')[i % 3]), 0.6), FW,
         (5 * math.cos(t_), 0, 5 * math.sin(t_) - 0.45), 0.1)
for lg in (-1, 1):
    wire([(7.5 + lg * 2.8, 17, 0), (7.5, 17, 6.5)], 0.12, M_red)

# ------------------------------------------------------------------ people
TAR_DAD = tartan('tartan', srgb('#2d5a6a'), [(srgb('#2f6b45'), 3.0, 0.45, 1.6), (srgb('#173040'), 6.0, 0.18, 1.6),
                                             (srgb('#e8e2cc'), 3.0, 0.035, 2.0), (srgb('#c9b25a'), 1.5, 0.02, 1.6)], scale=2.6)
dad = peg('dad', 1.8, '#d9a07a', '#4a2e1e', TAR_DAD, '#4a3a2e', '#2a201a')
kid = peg('kid', 1.05, '#e8b48e', '#5a3420', mat('kidtop', srgb('#3f5f8a'), 0.85), '#2f3f5a', '#e8e2d8', kid=True)
dad.root.location = (0.0, 1.9, 0); kid.root.location = (0.62, 1.85, 0)   # walk side by side toward camera, holding hands
crowd = []
CC = ['#2f6b45', '#7c2f3a', '#2d4a6a', '#c79a2e', '#5a3c6a', '#8a8a8a', '#2f6b45', '#a0522d', '#3d6b8a', '#6a2f2f', '#4a6a3a', '#b5651d']
for i in range(20):
    x = random.choice((random.uniform(-1.1, -0.3), random.uniform(0.7, 2.4)))
    y = random.uniform(4.0, 16)   # background only: behind the main pair, so they stay soft in the blur
    if abs(x - 0.1) < 0.6 and abs(y - 1.0) < 1.2:
        y += 2.5
    tm = tartan('ct%d' % i, srgb(CC[i % len(CC)]), [(srgb('#e8e2cc'), 3, 0.05, 1.5)]) if i % 4 == 1 else mat('cm%d' % i, srgb(CC[i % len(CC)]), 0.85)
    c = peg('c%d' % i, random.uniform(1.6, 1.85) if i % 5 else 1.05, random.choice(('#d9a07a', '#a8714f', '#f0c8a4', '#7a4a32')),
            random.choice(('#2b1a12', '#5a3420', '#1c1c1c', '#8a6a3a')), tm, random.choice(('#2f3f5a', '#3a3a3a', '#4a3a2e')),
            '#2a201a', kid=(i % 5 == 0), hat=('#3a2a1e' if i % 6 == 2 else None))
    d = random.choice((1, -1))
    c.root.location = (x, y, 0); c.root.rotation_euler = (0, 0, math.radians(180 if d > 0 else 0))
    crowd.append((c, Vector((x, y, 0)), d, random.uniform(0.35, 0.6), random.uniform(0, 6), i % 3 != 0))

# music notes (glowing, shot 2)
M_note = mat('note', srgb('#fff4dc'), emit=6)
notes = []
for i in range(2):
    n0 = empty('note')
    sphere('nh', 0.05, M_note, (1.3, 0.35, 0.95), n0, (0, 0, 0), 14, 8).rotation_euler = (0, math.radians(-25), 0)
    box('ns', (0.013, 0.01, 0.18), M_note, (0.055, 0, 0.09), n0)
    box('nf', (0.07, 0.01, 0.025), M_note, (0.085, 0, 0.17), n0, (0, math.radians(30), 0))
    n0.scale = (0, 0, 0); notes.append(n0)

# ------------------------------------------------------------------ cameras
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.dof.use_dof = True
focus = empty('focus')
cd.dof.focus_object = focus


def aim(p, t):
    cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()


MOUTH = {'neutral': (0.1, 1, 0.028), 'o': (0.05, 1, 0.06), 'smile': (0.14, 1, 0.03)}   # x R


def set_mouth(c, kind, f):
    m_ = MOUTH[kind]; c.mouth.scale = (m_[0] * c.R, 1, m_[2] * c.R); c.mouth.keyframe_insert('scale', frame=f)


def frame_set(f):
    t = f / 24.0
    sc.frame_set(f)
    shot2 = f > 60
    # ---- MAIN PAIR (the effort goes here). Shot 1: stroll toward camera holding hands. Shot 2: dad stops, whistles.
    walk_u = min(f, 60) / 24.0                      # walking time (stops at the cut)
    dad.root.location = (0.0, 1.9 - 0.22 * walk_u, 0); dad.root.keyframe_insert('location', frame=f)
    kid.root.location = (0.62, 1.85 - 0.22 * walk_u, 0); kid.root.keyframe_insert('location', frame=f)
    if not shot2:
        walk(dad, f, 0.72, 0.0, amp=17)
        walk(kid, f, 1.0, 1.3, amp=22)
        # dad looks around the fair, then glances down at the kid
        look_kid = ss(34, 46, f)
        dad.head.rotation_euler = (math.radians(lerp(2 + 2 * math.sin(t * 2), 16, look_kid)), math.radians(2 * math.sin(t * 1.5)),
                                   math.radians(lerp(-18 * math.sin(t * 1.1), 22, look_kid)))
    else:
        u2 = (f - 61) / 24.0
        for hj in dad.legs:
            hj.rotation_quaternion = Quaternion((1, 0, 0, 0)); hj.keyframe_insert('rotation_quaternion', frame=f)
        dad.pelvis.location = (0, 0, dad.pz); dad.pelvis.keyframe_insert('location', frame=f)
        dad.body.rotation_euler = (0, math.radians(1.2 * math.sin(u2 * 1.6)), math.radians(2 * math.sin(u2 * 0.9)))
        dad.body.keyframe_insert('rotation_euler', frame=f)
        nod = sum(math.exp(-((f - c0) / 3.0) ** 2) for c0 in (73, 89))
        dad.head.rotation_euler = (math.radians(-3 + 1.5 * math.sin(u2 * 2) + 5 * nod), math.radians(3 * math.sin(u2 * 1.2)),
                                   math.radians(6 + 4 * math.sin(u2 * 0.8)))
        for i, sj in enumerate(dad.arms):
            sg = 1 if i else -1
            sj.rotation_quaternion = Quaternion((0, 1, 0), math.radians(5 * sg)) @ Quaternion((1, 0, 0), math.radians(2 * math.sin(u2 * 2 + i)))
            sj.keyframe_insert('rotation_quaternion', frame=f)
        for hj in kid.legs:
            hj.rotation_quaternion = Quaternion((1, 0, 0, 0)); hj.keyframe_insert('rotation_quaternion', frame=f)
    dad.head.keyframe_insert('rotation_euler', frame=f)
    # hands held: dad's left (+X) hand meets the kid's right (-X) hand
    bpy.context.view_layer.update()
    dsh = dad.arms[1].matrix_world.translation.copy(); ksh = kid.arms[0].matrix_world.translation.copy()
    dd = ksh - dsh
    M = dsh + dd.normalized() * min(0.62 * dad.s, max(dd.length - 0.3 * kid.s * 1.6, 0.2))
    point_arm(dad, 1, M, f)
    point_arm(kid, 0, M, f)
    dad.body.scale = (1, 1, 1 + 0.01 * math.sin(t * 2)); dad.body.keyframe_insert('scale', frame=f)
    whistle = ss(66, 70, f) * (1 - ss(108, 114, f))
    set_mouth(dad, 'o' if whistle > 0.5 else 'neutral', f)
    blink = any(abs(f - b) < 2 for b in (30, 92))
    for e in dad.eyes:
        e.scale = (dad.R * 0.065, 1, dad.R * (0.012 if blink else 0.09)); e.keyframe_insert('scale', frame=f)
    # kid: looks around at the fair, then up at dad (dad is on the kid's -X side); free arm swings (holding arm set above)
    up = ss(20, 34, f)
    kid.head.rotation_euler = (math.radians(lerp(-4, -24, up)), 0, math.radians(lerp(25 * math.sin(t * 1.4), -28, up)))
    kid.head.keyframe_insert('rotation_euler', frame=f)
    if shot2:
        kid.arms[1].rotation_quaternion = Quaternion((0, 1, 0), math.radians(8)) @ Quaternion((1, 0, 0), math.radians(4 * math.sin(t * 2)))
        kid.arms[1].keyframe_insert('rotation_quaternion', frame=f)
    # crowd
    for c, p0, d, sp, ph, walking in crowd:
        if walking:
            c.root.location = p0 + Vector((0, d * sp * t, 0)); c.root.keyframe_insert('location', frame=f)
            walk(c, f, sp * 2.2, ph)
        else:
            c.head.rotation_euler = (0, 0, math.radians(15 * math.sin(t * 0.8 + ph))); c.head.keyframe_insert('rotation_euler', frame=f)
    # notes rise from the mouth in shot 2 (two notes: high, then low)
    for i, f0 in enumerate((72, 88)):
        u = (f - f0) / 28.0
        s_ = 0.0
        if 0 <= u <= 1 and shot2:
            s_ = min(1, (f - f0) / 4) * (1 - ss(0.75, 1, u)) * (0.7 if i == 0 else 0.6)
            hp = dad.head.matrix_world @ Vector((dad.R * 1.0, 0.0, dad.R * 0.4))   # beside the head, same depth (in focus)
            notes[i].location = hp + Vector((0.06 * u + 0.03 * math.sin(u * 6), -0.04, (0.12 if i == 0 else 0.0) + 0.22 * u))
        notes[i].scale = (s_, s_, s_); notes[i].keyframe_insert('scale', frame=f); notes[i].keyframe_insert('location', frame=f)
    FW.rotation_euler = (0, math.radians(-3 * t), 0); FW.keyframe_insert('rotation_euler', frame=f)
    # cameras
    if not shot2:
        u = ss(1, 60, f)
        p = Vector((1.0, -2.1, 3.5)).lerp(Vector((0.95, -1.9, 3.35)), u)
        yp = 1.9 - 0.22 * walk_u
        aim(p, (0.3, yp + 0.7, 0.6)); cd.lens = 30; cd.dof.aperture_fstop = 0.7   # pair sharp, crowd soft
        focus.location = (0.3, yp, 0.9)
    else:
        u = ss(61, 120, f)
        hp = Vector((0.0, 1.9 - 0.22 * 2.5, 1.62))
        p = (hp + Vector((0.45, -1.6, 0.24))).lerp(hp + Vector((0.4, -1.5, 0.22)), u)
        aim(p, hp + Vector((0.0, 0, -0.2))); cd.lens = 42; cd.dof.aperture_fstop = 1.8
        focus.location = hp + Vector((0, -0.3, 0))
    for o, k in ((cam, 'location'), (cam, 'rotation_euler'), (focus, 'location')):
        o.keyframe_insert(k, frame=f)
    cd.keyframe_insert('lens', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f)


for f in range(1, NF + 1):
    frame_set(f)
sc.frame_set(1)
t_all = time.time()
for f in range(F0, F1 + 1, STEP):
    t0 = time.time(); sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('FRAME %d %.1fs' % (f, time.time() - t0), flush=True)
print('DONE device=%s total=%.1fs' % (DEV, time.time() - t_all), flush=True)
