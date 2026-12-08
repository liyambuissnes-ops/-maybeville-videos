"""Maybeville Round people kit (demo). Forward of a character = local -Y, up = +Z, origin = floor."""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

# ---------------------------------------------------------------- materials
_mats = {}


def mat(name, rgb, rough=0.85, emit=0.0, spec=0.2):
    key = (name, tuple(rgb), emit)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if emit > 0:
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = (*rgb, 1)
        e.inputs['Strength'].default_value = emit
        nt.links.new(e.outputs[0], out.inputs[0])
    else:
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        b.inputs['Base Color'].default_value = (*rgb, 1)
        b.inputs['Roughness'].default_value = rough
        for k in ('Specular IOR Level', 'Specular'):
            if k in b.inputs:
                b.inputs[k].default_value = spec
        nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*rgb, 1)
    _mats[key] = m
    return m


def srgb(h):
    """hex string -> linear rgb tuple"""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


# ---------------------------------------------------------------- mesh helpers
def _finish(ob, material, smooth=True, parent=None, loc=(0, 0, 0), coll=None):
    ob.data.materials.append(material)
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    if parent is not None:
        ob.parent = parent
    ob.location = loc
    return ob


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)


def sphere(name, r, material, scale=(1, 1, 1), parent=None, loc=(0, 0, 0), seg=24, rings=14):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _link(ob)
    ob.scale = scale
    return _finish(ob, material, True, parent, loc)


def capsule(name, r, length, material, scale_xy=(1, 1), parent=None, loc=(0, 0, 0), seg=20):
    """capsule hanging DOWN from z=0 to z=-length (end to end, caps included)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = 13  # odd: no ring on the equator
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    shaft = max(length - 2 * r, 0.0)
    for v in bm.verts:
        if v.co.z > 1e-6:
            v.co.z += shaft / 2
        elif v.co.z < -1e-6:
            v.co.z -= shaft / 2
        v.co.z -= length / 2
        v.co.x *= scale_xy[0]
        v.co.y *= scale_xy[1]
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _link(ob)
    return _finish(ob, material, True, parent, loc)


def empty(name, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_size = 0.03
    _link(ob)
    ob.parent = parent
    ob.location = loc
    return ob


def box(name, size, material, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _link(ob)
    ob.rotation_euler = rot
    return _finish(ob, material, False, parent, loc)


# ---------------------------------------------------------------- mouth with shape keys
EXPR = {
    #            hw     curve   open   thick  | eye_open brow_y  brow_rot  brow_in  mouth_dy
    'neutral':   dict(hw=.030, curve=.000, open=.000, th=.0035, eye=1.00, by=0.000, br=0, bi=0.0),
    'happy':     dict(hw=.046, curve=.020, open=.012, th=.0040, eye=0.80, by=0.006, br=6, bi=0.0),
    'smile':     dict(hw=.042, curve=.020, open=.004, th=.0040, eye=0.85, by=0.004, br=5, bi=0.0),
    'softsmile': dict(hw=.030, curve=.009, open=.000, th=.0035, eye=0.90, by=0.002, br=3, bi=0.0),
    'sad':       dict(hw=.028, curve=-.016, open=.000, th=.0038, eye=0.85, by=0.002, br=-16, bi=0.012),
    'surprised': dict(hw=.016, curve=.000, open=.020, th=.0030, eye=1.20, by=0.020, br=0, bi=0.0),
    'worried':   dict(hw=.028, curve=-.010, open=.000, th=.0035, eye=1.05, by=0.012, br=-14, bi=0.010),
    'sleepy':    dict(hw=.022, curve=.002, open=.000, th=.0035, eye=0.10, by=-.004, br=-4, bi=0.0),
}
SEGS = 12


def _mouth_pts(p, s):
    """returns list of (x,z) outline: upper curve left->right then lower curve right->left"""
    up, lo = [], []
    for i in range(SEGS + 1):
        t = -1 + 2 * i / SEGS
        x = p['hw'] * t
        zc = p['curve'] * t * t
        o = p['open'] * (1 - t * t) ** 0.7
        up.append((x * s, (zc + p['th'] + o) * s))
        lo.append((x * s, (zc - p['th'] - o) * s))
    return up + lo[::-1]


def _make_mouth(name, material, scale, parent, loc):
    me = bpy.data.meshes.new(name)
    pts = _mouth_pts(EXPR['neutral'], scale)
    verts = [(x, 0, z) for x, z in pts]
    me.from_pydata(verts, [], [list(range(len(verts)))])
    ob = bpy.data.objects.new(name, me)
    _link(ob)
    ob.parent = parent
    ob.location = loc
    ob.data.materials.append(material)
    ob.shape_key_add(name='Basis')
    for en, p in EXPR.items():
        kb = ob.shape_key_add(name=en)
        for v, (x, z) in zip(kb.data, _mouth_pts(p, scale)):
            v.co = (x, 0, z)
    return ob


# ---------------------------------------------------------------- character
class Char:
    pass


def make_round_char(name, height=1.65, skin='#e9b48f', hair='#3a2418', top='#c0392b', bottom='#34495e',
                    shoes='#5b3b2a', hair_style='bun', hood=False, head_scale=1.0, brow='#2a1a12'):
    """Simple smooth round-headed slim person. Returns Char with .root .joints .mouth .eyes .brows
    Expressions: neutral happy smile softsmile sad surprised worried sleepy (mouth shape keys + eyes + brows)."""
    c = Char()
    c.name = name
    s = height / 1.65
    c.s = s
    M_skin = mat(name + '_skin', srgb(skin), 0.75)
    M_hair = mat(name + '_hair', srgb(hair), 0.7)
    M_top = mat(name + '_top', srgb(top), 0.9)
    M_bot = mat(name + '_bot', srgb(bottom), 0.9)
    M_shoe = mat(name + '_shoe', srgb(shoes), 0.8)
    M_dark = mat(name + '_dark', (0.012, 0.008, 0.008), 0.35)
    M_mouth = mat(name + '_mouth', srgb('#6a2a2a'), 0.6)
    M_brow = mat(name + '_brow', srgb(brow), 0.7)
    M_white = mat('hl', (1, 1, 1), 0.2, emit=2.5)

    leg_up, leg_lo = 0.43 * s, 0.42 * s
    hip_h = 0.86 * s
    tors = 0.50 * s
    arm_up, arm_lo = 0.28 * s, 0.27 * s
    R = 0.133 * s * head_scale  # head radius
    c.dims = dict(leg_up=leg_up, leg_lo=leg_lo, hip_h=hip_h, torso=tors, arm_up=arm_up, arm_lo=arm_lo, R=R)

    root = empty(name + '_root')
    pelvis = empty(name + '_pelvis', root, (0, 0, hip_h))
    spine = empty(name + '_spine', pelvis, (0, 0, 0.05 * s))     # chest pivot (waist)
    neck = empty(name + '_neck', spine, (0, 0, tors - 0.02 * s))
    c.root, c.pelvis, c.spine, c.neck = root, pelvis, spine, neck

    # torso: capsule from just above the pelvis up to shoulder line, slightly wide
    torso = capsule(name + '_torso', 0.088 * s, tors + 0.08 * s, M_top, (1.30, 0.85), spine, (0, 0, tors - 0.005 * s))
    torso.rotation_euler = (0, 0, 0)
    # hip block (pants colour) so the waist reads as separate from the top
    hips = capsule(name + '_hips', 0.083 * s, 0.16 * s, M_bot, (1.30, 0.88), pelvis, (0, 0, 0.09 * s))
    # head
    headj = empty(name + '_head', neck, (0, 0, 0.0))
    head_c = R + 0.035 * s
    sphere(name + '_skull', R, M_skin, (1.0, 0.95, 0.96), headj, (0, 0, head_c), 32, 20)
    # neck cylinder
    capsule(name + '_neckc', 0.03 * s, 0.09 * s, M_skin, (1, 1), neck, (0, 0, 0.03 * s))
    # hair
    if hair_style == 'bun':
        sphere(name + '_hair', R * 1.035, M_hair, (1.0, 1.0, 0.92), headj, (0, R * 0.16, head_c + R * 0.17), 28, 16)
        sphere(name + '_bun', R * 0.40, M_hair, (1, 1, 1), headj, (0, R * 0.75, head_c + R * 0.95), 20, 12)
        sphere(name + '_fringe', R * 0.55, M_hair, (1.5, 0.5, 0.55), headj, (R * 0.05, -R * 0.78, head_c + R * 0.72), 20, 12)
    elif hair_style == 'short':
        sphere(name + '_hair', R * 1.04, M_hair, (1.0, 1.0, 0.90), headj, (0, R * 0.17, head_c + R * 0.2), 28, 16)
        sphere(name + '_fringe', R * 0.60, M_hair, (1.4, 0.5, 0.5), headj, (R * 0.12, -R * 0.80, head_c + R * 0.70), 20, 12)
    # hood (kid)
    if hood:
        sphere(name + '_hood', 0.115 * s, mat(name + '_top', srgb(top), 0.9), (1.35, 0.8, 0.7), neck, (0, 0.045 * s, 0.01 * s), 20, 12)

    # face (placed on the -Y surface of the skull)
    fy = -R * 0.93 * 0.95
    ez, ex = head_c + R * 0.05, R * 0.40
    c.eyes, c.hls = [], []
    ew, eh = R * 0.115, R * 0.15
    for sgn, nm in ((-1, 'R'), (1, 'L')):
        ej = empty(name + '_eye' + nm, headj, (sgn * ex, fy, ez))
        eb = sphere(name + '_eyeball' + nm, 1.0, M_dark, (ew, ew * 0.5, eh), ej, (0, 0, 0), 14, 8)
        hl = sphere(name + '_hl' + nm, 1.0, M_white, (ew * 0.32, ew * 0.2, ew * 0.32), ej, (ew * 0.3, -ew * 0.35, eh * 0.35), 8, 6)
        c.eyes.append(ej); c.hls.append(hl)
        # blush
        sphere(name + '_cheek' + nm, 1.0, mat(name + '_blush', srgb('#e58f84'), 0.9),
               (R * 0.15, R * 0.03, R * 0.09), headj, (sgn * R * 0.58, fy + R * 0.08, ez - R * 0.36), 10, 6)
    c.brows = []
    for sgn, nm in ((-1, 'R'), (1, 'L')):
        bj = empty(name + '_brow' + nm, headj, (sgn * ex, fy + R * 0.01, ez + R * 0.26))
        bm_ = capsule(name + '_browm' + nm, R * 0.032, R * 0.30, M_brow, (1, 0.6), bj, (0, 0, 0))
        bm_.rotation_euler = (0, math.radians(90), 0)
        bm_.location = (0, 0, 0)
        c.brows.append(bj)
    c.mouth = _make_mouth(name + '_mouthm', M_mouth, 1.0 * s * head_scale, headj, (0, fy - 0.001, head_c - R * 0.40))
    c.head = headj
    c.ez = ez
    c.ex = ex
    c.eh = eh

    # arms
    c.arm = {}
    sh_x = 0.125 * s
    for sgn, nm in ((-1, 'R'), (1, 'L')):
        sj = empty(name + '_sh' + nm, spine, (sgn * sh_x, 0, tors - 0.045 * s))
        sj.rotation_mode = 'QUATERNION'
        capsule(name + '_uarm' + nm, 0.038 * s, arm_up + 0.04 * s, M_top, (1, 1), sj, (0, 0, 0.02 * s))
        ej = empty(name + '_elb' + nm, sj, (0, 0, -arm_up))
        ej.rotation_mode = 'QUATERNION'
        capsule(name + '_farm' + nm, 0.034 * s, arm_lo + 0.03 * s, M_top, (1, 1), ej, (0, 0, 0.02 * s))
        sphere(name + '_hand' + nm, 0.04 * s, M_skin, (1, 1, 1.1), ej, (0, 0, -arm_lo - 0.01 * s), 14, 10)
        c.arm[nm] = (sj, ej, sh_x * sgn)
    # legs
    c.leg = {}
    hip_x = 0.058 * s
    for sgn, nm in ((-1, 'R'), (1, 'L')):
        hj = empty(name + '_hip' + nm, pelvis, (sgn * hip_x, 0, 0.0))
        hj.rotation_mode = 'QUATERNION'
        capsule(name + '_thigh' + nm, 0.056 * s, leg_up + 0.05 * s, M_bot, (1, 1), hj, (0, 0, 0.04 * s))
        kj = empty(name + '_knee' + nm, hj, (0, 0, -leg_up))
        kj.rotation_mode = 'QUATERNION'
        capsule(name + '_shin' + nm, 0.045 * s, leg_lo + 0.02 * s, M_bot, (1, 1), kj, (0, 0, 0.03 * s))
        sphere(name + '_shoe' + nm, 0.06 * s, M_shoe, (0.85, 1.7, 0.6), kj, (0, -0.045 * s, -leg_lo + 0.02 * s), 14, 10)
        c.leg[nm] = (hj, kj, hip_x * sgn)
    return c


# ---------------------------------------------------------------- posing
def _key(ob, prop, frame):
    ob.keyframe_insert(prop, frame=frame)


def set_expression(c, frame, expr, eye_scale=None):
    """keyframe the face for `frame`. expr: name or dict name->weight (blended)."""
    if isinstance(expr, str):
        w = {expr: 1.0}
    else:
        w = expr
    tot = sum(w.values()) or 1.0
    P = {k: sum(EXPR[n][k] * v for n, v in w.items()) / tot for k in ('eye', 'by', 'br', 'bi')}
    keys = c.mouth.data.shape_keys.key_blocks
    for n in EXPR:
        keys[n].value = w.get(n, 0.0) / tot
        keys[n].keyframe_insert('value', frame=frame)
    e = P['eye'] if eye_scale is None else eye_scale
    for ej, hl in zip(c.eyes, c.hls):
        ej.scale = (1, 1, max(e, 0.07))
        _key(ej, 'scale', frame)
    for i, bj in enumerate(c.brows):
        sgn = -1 if i == 0 else 1
        bj.location = (sgn * c.ex, bj.location.y, c.ez + c.dims['R'] * 0.26 + P['by'] * c.s)
        bj.rotation_euler = (0, math.radians(-P['br'] * sgn), 0)
        _key(bj, 'location', frame)
        _key(bj, 'rotation_euler', frame)


def look_at_ik(c, limb, side, target_world, pole_world, lengths, frame=None, key=True, w=1.0):
    """two-bone analytic IK. limb 'arm' or 'leg'; side 'L'/'R'. Sets joint quaternions (keyed if key)."""
    j1, j2, _ = (c.arm if limb == 'arm' else c.leg)[side]
    bpy.context.view_layer.update()
    parent = j1.parent
    inv = parent.matrix_world.inverted()
    S = j1.location.copy()
    T = inv @ Vector(target_world)
    P = inv @ Vector(pole_world)
    l1, l2 = lengths
    d = T - S
    dist = max(min(d.length, (l1 + l2) * 0.999), abs(l1 - l2) * 1.001, 1e-4)
    dn = d.normalized()
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - a * a, 0))
    pv = (P - S)
    pv = pv - dn * pv.dot(dn)
    pv = pv.normalized() if pv.length > 1e-6 else Vector((0, -1, 0))
    E = S + dn * a + pv * h
    d1 = (E - S).normalized()
    down = Vector((0, 0, -1))
    q1 = down.rotation_difference(d1)
    j1.rotation_quaternion = q1
    Tt = S + dn * dist
    d2w = (Tt - E).normalized()
    d2 = q1.inverted() @ d2w
    j2.rotation_quaternion = down.rotation_difference(d2)
    if w < 1.0:
        ident = Vector((1, 0, 0, 0))
        from mathutils import Quaternion
        I = Quaternion((1, 0, 0, 0))
        j1.rotation_quaternion = I.slerp(j1.rotation_quaternion, w)
        j2.rotation_quaternion = I.slerp(j2.rotation_quaternion, w)
    if key:
        _key(j1, 'rotation_quaternion', frame)
        _key(j2, 'rotation_quaternion', frame)


def reset_limb_rest(c, frame):
    for d in (c.arm, c.leg):
        for nm, (j1, j2, _) in d.items():
            j1.rotation_quaternion = (1, 0, 0, 0)
            j2.rotation_quaternion = (1, 0, 0, 0)
            _key(j1, 'rotation_quaternion', frame)
            _key(j2, 'rotation_quaternion', frame)


def key_joint(ob, frame, euler_deg=None, loc=None, scale=None):
    if euler_deg is not None:
        ob.rotation_euler = [math.radians(a) for a in euler_deg]
        _key(ob, 'rotation_euler', frame)
    if loc is not None:
        ob.location = loc
        _key(ob, 'location', frame)
    if scale is not None:
        ob.scale = scale
        _key(ob, 'scale', frame)


def idle(c, f, seed=0, breath=1.0, sway=1.0, turn=1.0):
    """idle offsets at frame f: returns dict(breath_scale, head_yaw_deg, head_pitch_deg, sway_x, pelvis_roll_deg, blink)"""
    t = f / 24.0
    ph = seed * 1.7
    br = 1.0 + 0.016 * breath * math.sin(2 * math.pi * t / 3.2 + ph)
    yaw = turn * (2.2 * math.sin(2 * math.pi * t / 2.9 + ph) + 1.2 * math.sin(2 * math.pi * t / 1.3 + 2 * ph))
    pit = turn * 1.2 * math.sin(2 * math.pi * t / 2.3 + ph + 1)
    sw = sway * 0.008 * math.sin(2 * math.pi * t / 2.6 + ph)
    roll = sway * 1.4 * math.sin(2 * math.pi * t / 2.6 + ph)
    return dict(breath=br, yaw=yaw, pitch=pit, sway=sw, roll=roll)


def blink_amount(f, blink_frames, dur=4):
    """1 = open, 0 = closed; blink centered at each frame in blink_frames, lasting dur frames"""
    m = 1.0
    for b in blink_frames:
        d = abs(f - b)
        if d < dur / 2:
            m = min(m, 0.1 + 0.9 * (d / (dur / 2)))
    return m
