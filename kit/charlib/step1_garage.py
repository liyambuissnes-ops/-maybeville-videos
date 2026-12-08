"""Step 1 of the character library: dad (rigged Quaternius body, round painted head) kneeling by a bike
in a garage. ONE still, Cycles on the GPU.
Run: blender -b --factory-startup -P step1_garage.py      env SAMPLES (default 48)"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import dad as C

T0 = time.time()
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
lin, pmat = C.lin, C.pmat

# ------------------------------------------------------------------ render: Cycles GPU (HIP)
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
DEV = 'CPU'
for t in ('HIP', 'OPTIX', 'CUDA', 'ONEAPI'):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if [d for d in pr.devices if d.type == t]:
            for d in pr.devices:
                d.use = d.type == t
            sc.cycles.device = 'GPU'; DEV = t; break
    except Exception:
        pass
print('DEVICE', DEV)
sc.cycles.samples = int(os.environ.get('SAMPLES', '48'))
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception:
    pass
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    pass

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (*lin('#6b5544'), 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35


# ------------------------------------------------------------------ helpers
def link(ob):
    sc.collection.objects.link(ob); return ob


def box(name, size, m, loc, rot=(0, 0, 0), bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me)); ob.location = loc; ob.rotation_euler = rot
    me.materials.append(m)
    if bevel:
        b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return ob


_CYL = None


def rod(p0, p1, r, m, name='rod'):
    global _CYL
    if _CYL is None:
        _CYL = bpy.data.meshes.new('cyl'); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1, radius2=1, depth=1)
        bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts); bm.to_mesh(_CYL); bm.free()
        for p in _CYL.polygons:
            p.use_smooth = abs(p.normal.z) < 0.5
        _CYL.materials.append(None)
    p0, p1 = Vector(p0), Vector(p1)
    ob = link(bpy.data.objects.new(name, _CYL)); ob.location = p0
    ob.rotation_euler = (p1 - p0).to_track_quat('Z', 'Y').to_euler()
    ob.scale = (r, r, (p1 - p0).length)
    ob.material_slots[0].link = 'OBJECT'; ob.material_slots[0].material = m
    return ob


def torus(name, R, r, m, loc, rot=(math.pi / 2, 0, 0), seg=48):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=10, location=loc, rotation=rot)
    ob = bpy.context.active_object; ob.name = name; ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def cylz(name, r, h, m, loc, rot=(0, 0, 0), seg=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=seg, location=loc, rotation=rot)
    ob = bpy.context.active_object; ob.name = name; ob.data.materials.append(m)
    return ob


def wood(name, c1, c2, scale=6.0, rough=0.6, axis='X'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = axis
    wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 3.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*lin(c1), 1); ramp.color_ramp.elements[1].color = (*lin(c2), 1)
    nt.links.new(wv.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    return m


def concrete():
    m = bpy.data.materials.new('concrete'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.8
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 6.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (*lin('#a89b89'), 1)
    ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (*lin('#c4b8a5'), 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    return m


def pegboard():
    m = bpy.data.materials.new('peg'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.75
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    parts = []
    for ax in ('X', 'Z'):
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 40.0
        fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
        su = nt.nodes.new('ShaderNodeMath'); su.operation = 'SUBTRACT'; su.inputs[1].default_value = 0.5
        sq = nt.nodes.new('ShaderNodeMath'); sq.operation = 'MULTIPLY'
        nt.links.new(sp.outputs[ax], mu.inputs[0]); nt.links.new(mu.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], su.inputs[0])
        nt.links.new(su.outputs[0], sq.inputs[0]); nt.links.new(su.outputs[0], sq.inputs[1]); parts.append(sq.outputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(parts[0], ad.inputs[0]); nt.links.new(parts[1], ad.inputs[1])
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.025
    nt.links.new(ad.outputs[0], lt.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*lin('#b98c5e'), 1); mx.inputs[7].default_value = (*lin('#3a2a1c'), 1)
    nt.links.new(lt.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    return m


def emit(name, h, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(h), 1); e.inputs['Strength'].default_value = s
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m


def area(name, loc, target, energy, size, col, sy=None):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = col
    if sy:
        d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy
    else:
        d.size = size
    o = link(bpy.data.objects.new(name, d)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


# ------------------------------------------------------------------ garage set
M = dict(
    wall=pmat('wall', '#d8c9a8', 0.9), wall2=pmat('wall2', '#a9b99a', 0.9), trim=pmat('trim', '#efe6d2', 0.7),
    metal=pmat('metal', '#a7a9ab', 0.35), dark=pmat('dark', '#2b2a29', 0.6), red=pmat('red', '#b8322a', 0.45),
    yellow=pmat('yellow', '#e2b23a', 0.5), blue=pmat('blue', '#2f5f9e', 0.5), orange=pmat('orange', '#d9752c', 0.6),
    card=pmat('card', '#b48a5a', 0.9), green=pmat('green', '#4c7a4a', 0.6), cream=pmat('cream', '#efe3c8', 0.7),
)
floor = box('floor', (9, 9, 0.02), concrete(), (0, 0, -0.01))
box('wall_back', (6, 0.1, 2.8), M['wall'], (0.3, 1.75, 1.4))
box('wall_left', (0.1, 5, 2.8), M['wall2'], (-1.75, 0, 1.4))
box('ceiling', (6, 6, 0.05), M['trim'], (0.3, 0, 2.8))
box('skirting', (6, 0.03, 0.12), M['trim'], (0.3, 1.69, 0.06))
peg = box('pegboard', (1.9, 0.02, 1.05), pegboard(), (-0.05, 1.69, 1.6))
for x in (-1.0, 0.9):
    box('pegframe', (0.04, 0.03, 1.1), wood('wf', '#8a5e36', '#a8764a'), (x, 1.68, 1.6))
# tools on the pegboard
TY = 1.66
rod((-0.75, TY, 1.25), (-0.75, TY, 1.5), 0.013, wood('hh', '#a0703f', '#c08a52', 12, axis='Z'), 'hammer_h')
box('hammer_head', (0.12, 0.03, 0.035), M['metal'], (-0.75, TY, 1.51))
for i, (x, col) in enumerate(((-0.5, 'red'), (-0.42, 'yellow'), (-0.34, 'blue'), (-0.26, 'green'))):
    rod((x, TY, 1.62), (x, TY, 1.72), 0.014, M[col], 'sd_h'); rod((x, TY, 1.47), (x, TY, 1.62), 0.004, M['metal'], 'sd_s')
for i, (x, L) in enumerate(((-0.05, 0.22), (0.05, 0.19), (0.14, 0.16))):
    box('wrench', (0.025, 0.012, L), M['metal'], (x, TY, 1.62))
    torus('wrench_ring', 0.022, 0.008, M['metal'], (x, TY, 1.62 + L / 2 + 0.015), rot=(math.pi / 2, 0, 0), seg=16)
torus('cord', 0.13, 0.018, M['orange'], (0.5, TY - 0.01, 1.55), seg=40)
torus('cord2', 0.115, 0.018, M['orange'], (0.51, TY - 0.03, 1.53), seg=40)
box('saw', (0.42, 0.01, 0.12), M['metal'], (0.0, TY + 0.005, 1.95)); box('saw_h', (0.11, 0.025, 0.12), M['red'], (0.24, TY, 1.96))
box('tape', (0.07, 0.04, 0.07), M['yellow'], (0.75, TY, 1.85))
box('shelf', (1.9, 0.25, 0.03), wood('sh', '#9a6a3e', '#b9844f'), (-0.05, 1.58, 2.2))
for i in range(8):
    x = -0.85 + i * 0.24
    cylz('can', 0.07 + 0.01 * (i % 2), 0.16 + 0.03 * (i % 3), [M['blue'], M['red'], M['cream'], M['green']][i % 4], (x, 1.58, 2.3 + 0.015 * (i % 3)))
# workbench
WB = wood('bench', '#a0703f', '#c79358', 5)
box('bench_top', (1.5, 0.6, 0.06), WB, (1.75, 1.38, 0.92), bevel=0.01)
for x in (1.05, 2.45):
    for y in (1.12, 1.64):
        box('leg', (0.07, 0.07, 0.9), WB, (x, y, 0.45))
box('bench_shelf', (1.45, 0.55, 0.03), WB, (1.75, 1.38, 0.2))
box('toolbox', (0.42, 0.22, 0.2), M['red'], (1.35, 1.38, 1.05), bevel=0.01); box('tb_handle', (0.2, 0.03, 0.03), M['dark'], (1.35, 1.38, 1.18))
for i in range(3):
    cylz('jar', 0.045, 0.12, M['cream'] if i != 1 else M['yellow'], (1.72 + i * 0.12, 1.5, 1.01))
box('box1', (0.4, 0.4, 0.3), M['card'], (1.4, 1.35, 0.37)); box('box2', (0.35, 0.35, 0.25), M['card'], (1.95, 1.4, 0.34), rot=(0, 0, 0.2))
# desk lamp (warm practical)
rod((2.15, 1.45, 0.95), (2.1, 1.4, 1.3), 0.012, M['dark']); rod((2.1, 1.4, 1.3), (1.95, 1.3, 1.38), 0.012, M['dark'])
cylz('lampshade', 0.07, 0.1, M['green'], (1.92, 1.28, 1.36), rot=(0.4, 0, 0.3))
bulb = cylz('bulb', 0.03, 0.02, emit('bulb', '#ffd08a', 30), (1.91, 1.27, 1.31))
lp = bpy.data.lights.new('lamp', 'POINT'); lp.energy = 25; lp.color = (1, 0.75, 0.45); lp.shadow_soft_size = 0.1
link(bpy.data.objects.new('lamp', lp)).location = (1.9, 1.25, 1.28)
# left wall: window with warm daylight + boxes, broom
box('win_glow', (0.02, 1.0, 0.8), emit('sky', '#ffe2b8', 2.5), (-1.69, 0.2, 1.6))
for z in (1.2, 2.0):
    box('win_frame', (0.05, 1.08, 0.05), M['trim'], (-1.68, 0.2, z))
for y in (-0.3, 0.7, 0.2):
    box('win_frame', (0.05, 0.05, 0.85), M['trim'], (-1.68, y, 1.6))
box('stack1', (0.5, 0.45, 0.4), M['card'], (-1.35, 1.35, 0.2)); box('stack2', (0.42, 0.4, 0.35), M['card'], (-1.33, 1.33, 0.58), rot=(0, 0, 0.15))
rod((-1.55, 0.95, 0.0), (-1.62, 1.05, 1.3), 0.014, wood('br', '#b07c4a', '#c99a62', 10, axis='Z'), 'broom')
box('broom_head', (0.06, 0.3, 0.08), M['yellow'], (-1.55, 0.95, 0.05))
box('spare_tire_hook', (0.02, 0.06, 0.02), M['dark'], (-1.3, 1.68, 1.55))
torus('spare_tire', 0.25, 0.03, M['dark'], (-1.3, 1.66, 1.32), rot=(math.pi / 2, 0, 0))
# ceiling fluorescent fixture
box('fixture', (1.3, 0.16, 0.05), M['trim'], (0.2, 0.3, 2.74))
cylz('tube', 0.02, 1.2, emit('tube', '#fff1dc', 6), (0.2, 0.3, 2.7), rot=(0, math.pi / 2, 0))
area('tube_light', (0.2, 0.3, 2.66), (0.2, 0.3, 0), 160, 1.2, (1.0, 0.92, 0.8), sy=0.2)
area('window_light', (-1.5, 0.1, 1.8), (-0.1, 0.3, 0.8), 220, 1.2, (1.0, 0.85, 0.65))
area('fill', (1.2, -3.2, 1.6), (0, 0.3, 0.8), 140, 3.0, (1.0, 0.82, 0.62))

# ------------------------------------------------------------------ bike (side along X at y = 0)
R = 0.33; XR, XF = -0.36, 0.72
TIRE, RIM, PAINT = pmat('tire', '#1d1c1b', 0.7), M['metal'], pmat('bikepaint', '#2e6fb0', 0.35)
for x in (XR, XF):
    torus('tire', R - 0.025, 0.026, TIRE, (x, 0, R))
    torus('rim', R - 0.055, 0.011, RIM, (x, 0, R))
    cylz('hub', 0.03, 0.09, RIM, (x, 0, R), rot=(math.pi / 2, 0, 0))
    for i in range(18):
        a = 2 * math.pi * i / 18; side = 0.025 if i % 2 else -0.025
        rod((x, side, R), (x + (R - 0.06) * math.cos(a), 0, R + (R - 0.06) * math.sin(a)), 0.0022, RIM, 'spoke')
BB = Vector((0.05, 0, 0.30)); SEAT = Vector((-0.1, 0, 0.78)); HT = Vector((0.56, 0, 0.84)); HB = Vector((0.61, 0, 0.66))
RA = Vector((XR, 0, R)); FA = Vector((XF, 0, R))
for a_, b_, r in ((BB, SEAT, 0.02), (SEAT, HT, 0.02), (BB, HB, 0.022), (HB, HT, 0.025)):
    rod(a_, b_, r, PAINT, 'frame')
for s in (-0.04, 0.04):
    rod(BB + Vector((0, s, 0)), RA + Vector((0, s, 0)), 0.012, PAINT, 'stay'); rod(SEAT + Vector((0, s * 0.5, 0)), RA + Vector((0, s, 0)), 0.012, PAINT, 'stay')
    rod(HB + Vector((0, s * 0.5, 0)), FA + Vector((0, s, 0)), 0.013, PAINT, 'fork')
rod(SEAT, SEAT + Vector((-0.03, 0, 0.12)), 0.012, RIM, 'seatpost')
box('saddle', (0.24, 0.1, 0.05), pmat('saddle', '#3a2a22', 0.55), SEAT + Vector((-0.04, 0, 0.14)), bevel=0.02)
rod(HT, HT + Vector((-0.03, 0, 0.12)), 0.014, RIM, 'stem')
rod(HT + Vector((-0.03, -0.26, 0.12)), HT + Vector((-0.03, 0.26, 0.12)), 0.012, RIM, 'bar')
for s in (-1, 1):
    rod(HT + Vector((-0.03, s * 0.2, 0.12)), HT + Vector((-0.03, s * 0.27, 0.12)), 0.018, pmat('grip', '#2a2a2a', 0.8), 'grip')
cylz('chainring', 0.1, 0.008, RIM, BB + Vector((0, -0.055, 0)), rot=(math.pi / 2, 0, 0), seg=32)
cylz('cog', 0.045, 0.008, RIM, RA + Vector((0, -0.05, 0)), rot=(math.pi / 2, 0, 0))
for dz in (0.1, -0.1):
    rod(BB + Vector((0, -0.058, dz)), RA + Vector((0, -0.058, dz * 0.45)), 0.006, pmat('chain', '#4a4640', 0.4), 'chain')
for s, ang in ((-1, 0.6), (1, 0.6 + math.pi)):
    end = BB + Vector((0.17 * math.cos(ang), s * 0.08, 0.17 * math.sin(ang)))
    rod(BB + Vector((0, s * 0.07, 0)), end, 0.011, M['dark'], 'crank')
    box('pedal', (0.1, 0.07, 0.02), M['dark'], end + Vector((0, s * 0.04, 0)))
box('fender', (0.02, 0.06, 0.02), PAINT, RA + Vector((0, 0, R + 0.04)))
rod(BB + Vector((-0.1, 0.05, 0)), Vector((-0.2, 0.18, 0.0)), 0.009, M['dark'], 'kickstand')
box('bell', (0.03, 0.03, 0.03), M['yellow'], HT + Vector((-0.03, -0.17, 0.15)))

# floor detail in the foreground: open toolbox, wrench, rag, oil stain, spare chain
box('tb2', (0.38, 0.22, 0.16), M['red'], (0.55, -0.55, 0.08), rot=(0, 0, -0.35), bevel=0.01)
box('tb2_tray', (0.36, 0.2, 0.02), M['dark'], (0.55, -0.55, 0.165), rot=(0, 0, -0.35))
for i, c in enumerate(('yellow', 'blue', 'metal')):
    rod((0.45 + i * 0.07, -0.58, 0.17), (0.5 + i * 0.07, -0.5, 0.24), 0.01, M[c], 'tb_tool')
box('floor_wrench', (0.2, 0.03, 0.008), M['metal'], (-0.05, -0.45, 0.005), rot=(0, 0, 0.5))
rag = box('rag', (0.22, 0.18, 0.01), pmat('rag', '#c94a3c', 0.95), (-0.75, -0.25, 0.006), rot=(0, 0, 0.3), bevel=0.004)
# (oil stain removed: read as a flat disc)
cylz('oilcan', 0.05, 0.13, M['green'], (0.85, -0.2, 0.065))
rod((0.85, -0.2, 0.13), (0.92, -0.25, 0.22), 0.006, M['metal'], 'spout')

# ------------------------------------------------------------------ dad
P = C.build_person('dad', expr='soft')
arm = P['arm']
C._upd()
B = arm.data.bones
Lt = (B['calf_l'].head_local - B['thigh_l'].head_local).length
Lc = (B['foot_l'].head_local - B['calf_l'].head_local).length
hip_rest = (arm.matrix_world @ B['thigh_l'].head_local).z
HK = Lt * 0.93 + 0.07
YAW = math.radians(26)
ORG = Vector((-0.6, 0.36, 0))
arm.location = ORG + Vector((0, 0, HK - hip_rest)); arm.rotation_euler.z += YAW
C._upd()
F = (Matrix.Rotation(YAW, 3, 'Z') @ Vector((0, -1, 0)))    # dad forward
Rt = (Matrix.Rotation(YAW, 3, 'Z') @ Vector((-1, 0, 0)))   # dad's right
Z = Vector((0, 0, 1))
Pt = lambda f, r, u: ORG + F * f + Rt * r + Z * u
print('LEGS thigh %.3f calf %.3f hip_rest %.3f HK %.3f' % (Lt, Lc, hip_rest, HK))

# torso lean + head look down
bend = Z.cross(F).normalized()
for bn, d in (('spine_01', 12), ('spine_02', 11), ('spine_03', 7)):
    C.rot_local(arm, bn, bend, d)
C._upd()
# legs: left knee up (foot forward), right knee down (shin back, toes tucked)
C.aim_two_bone(arm, 'thigh_l', 'calf_l', 'foot_l', Pt(Lt * 0.92, -0.13, 0.1), Pt(1.5, -0.2, 0.8))
C.aim_two_bone(arm, 'thigh_r', 'calf_r', 'foot_r', Pt(-Lc * 0.92, 0.12, 0.13), Pt(0.8, 0.12, -0.4))
C.aim_bone(arm, 'foot_l', C.to_arm(arm, Pt(Lt * 0.92 + 0.16, -0.14, 0.0)))
C.aim_bone(arm, 'foot_r', C.to_arm(arm, Pt(-Lc * 0.92 + 0.03, 0.12, 0.0)))
# arms: right hand on the rear tyre, left hand on the chain ring
sh_r = arm.matrix_world @ arm.pose.bones['upperarm_r'].head
sh_l = arm.matrix_world @ arm.pose.bones['upperarm_l'].head
miss_r = C.aim_two_bone(arm, 'upperarm_r', 'lowerarm_r', 'hand_r', Vector((XR + 0.06, 0.07, 2 * R + 0.06)), sh_r + Rt * 0.5 - F * 0.2 - Z * 0.3)
miss_l = C.aim_two_bone(arm, 'upperarm_l', 'lowerarm_l', 'hand_l', Vector((XR - 0.06, 0.09, R + 0.05)), sh_l - Rt * 0.5 - F * 0.2 - Z * 0.3)
print('ARM reach shortfall r %.3f l %.3f' % (miss_r, miss_l))
for s in ('l', 'r'):
    C.curl_fingers(arm, s, deg=(30, 40, 28), thumb=(10, 20, 15))
C.rot_local(arm, 'neck_01', bend, 4); C.rot_local(arm, 'Head', bend, 7)
C._upd()

# ------------------------------------------------------------------ camera
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 35
cam = link(bpy.data.objects.new('cam', cam_d)); sc.camera = cam
cam.location = (0.05, -2.8, 0.9)
head_w = P['head'].matrix_world.translation
look = Vector((-0.14, 0.4, 0.74))
cam.rotation_euler = (look - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (head_w - cam.location).length; cam_d.dof.aperture_fstop = 2.8
print('HEAD at', tuple(round(c, 3) for c in head_w))

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'step1_garage.blend'), compress=True)
t1 = time.time()
sc.render.filepath = os.path.join(OUT, 'step1_garage.png')
bpy.ops.render.render(write_still=True)
print('BUILD %.1fs RENDER %.1fs' % (t1 - T0, time.time() - t1))
