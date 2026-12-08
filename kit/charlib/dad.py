"""Maybeville character library: toy-proportioned rigged person from the free CC0 Quaternius
Universal Base Characters (Standard) glTF, with a round head and a PAINTED face texture.
build_person(...) -> dict(arm=armature, body=mesh, head=head object, face_img=image, ...)
Pose helpers: aim_two_bone (analytic IK), rot_local (bend a bone about an armature-space axis),
curl_fingers. All posing is plain bone rotations so it can be keyframed later."""
import os, math
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
UBC = os.path.join(HERE, '..', '..', 'assets', '_downloads', 'quaternius_ubc', 'unpacked',
                   'Universal Base Characters[Standard]', 'Base Characters', 'Godot - UE')


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(h):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in hexc(h))


def pmat(name, h, rough=0.8, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(h), 1); b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Specular IOR Level'].default_value = 0.25
        if sheen:
            b.inputs['Sheen Weight'].default_value = sheen
    except Exception:
        pass
    return m


def tartan_gen(name, base, bands, dims, rough=0.9):
    """tartan on GENERATED coords * object size (sticks to the skin when the body moves)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Sheen Weight'].default_value = 0.3
    except Exception:
        pass
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sc_ = nt.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = dims
    nt.links.new(tc.outputs['Generated'], sc_.inputs[0])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(sc_.outputs[0], sp.inputs[0])
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*lin(base), 1); last = rgb.outputs[0]
    for (h, fq, wd, st) in bands:
        facs = []
        for ax in ('X', 'Z'):
            mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = fq
            fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
            lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = wd
            nt.links.new(sp.outputs[ax], mu.inputs[0]); nt.links.new(mu.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], lt.inputs[0])
            facs.append(lt.outputs[0])
        ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
        nt.links.new(facs[0], ad.inputs[0]); nt.links.new(facs[1], ad.inputs[1])
        ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = st * 0.5; ml.use_clamp = True
        nt.links.new(ad.outputs[0], ml.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        nt.links.new(ml.outputs[0], mx.inputs[0]); nt.links.new(last, mx.inputs[6]); mx.inputs[7].default_value = (*lin(h), 1)
        last = mx.outputs[2]
    nt.links.new(last, b.inputs['Base Color'])
    return m


# ------------------------------------------------------------------ painted face
FACE_W, FACE_H = 1024, 512


def _sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def paint_face(skin='#eab08c', expr='soft', beard=None, brow='#4a2f22', eye='#241713', blush=0.35):
    """returns RGBA float array (H, W, 4) in sRGB. Coordinates: x = lon*cos(lat), y = lat (degrees),
    x=0,y=0 is the face centre, +y up. Expressions: neutral, soft (soft smile), smile, sad, closed."""
    v, u = np.mgrid[0:FACE_H, 0:FACE_W]
    lon = (u / (FACE_W - 1) - 0.5) * 360.0
    lat = (v / (FACE_H - 1) - 0.5) * 180.0     # row 0 = bottom (Blender pixel order)
    X = lon * np.cos(np.radians(lat)); Y = lat
    img = np.ones((FACE_H, FACE_W, 4)); img[..., :3] = hexc(skin)

    def put(alpha, col):
        a = np.clip(alpha, 0, 1)[..., None]
        img[..., :3] = img[..., :3] * (1 - a) + np.array(hexc(col)) * a

    def ell(cx, cy, rx, ry, rot=0.0, soft=0.6):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        dx, dy = X - cx, Y - cy
        xr, yr = dx * c + dy * s, -dx * s + dy * c
        d = np.sqrt((xr / rx) ** 2 + (yr / ry) ** 2)
        return 1 - _sm(1 - soft / max(rx, ry), 1 + soft / max(rx, ry), d)

    def arc(cx, cy, w, curve, th, soft=0.5):
        """parabola band y = cy + curve*(dx/w)^2 for |dx|<w (curve>0 = smile/U, <0 = frown)"""
        dx = X - cx
        yc = cy + curve * (dx / w) ** 2
        band = 1 - _sm(th * 0.5, th * 0.5 + soft, np.abs(Y - yc))
        ends = 1 - _sm(w - soft, w + soft, np.abs(dx))
        return band * ends

    front = np.abs(lon) < 100
    # blush
    for sx in (-1, 1):
        put(ell(sx * 23, -9, 6.5, 4.5, soft=4.0) * blush * front, '#f08a7e')
    if beard:
        bd = ell(0, -27, 40, 27, soft=2.5) * (Y < -6 + 0 * X)
        side = ell(0, -18, 41, 24, soft=2.0) * (np.abs(X) > 30) * (Y < 4)
        put(np.maximum(bd, side) * 0.96 * front, beard)
        put(ell(0, -12.5, 11, 3.6, soft=1.2) * front, beard)           # moustache
        put(ell(0, -21, 9, 4.2, soft=1.2) * 0.7 * front, '#c98a72')     # lip patch so the mouth reads
    # nose: a soft small shade
    put(ell(0, -3.5, 2.6, 1.9, soft=1.5) * 0.45 * front, '#c98468')
    # eyes
    if expr == 'closed':
        for sx in (-1, 1):
            put(arc(sx * 15, 4.5, 4.2, -2.2, 1.3) * front, eye)
    else:
        ey = 5.0
        for sx in (-1, 1):
            put(ell(sx * 15, ey, 3.0, 4.3, soft=0.5) * front, eye)
            put(ell(sx * 15 + 1.0, ey + 1.6, 0.9, 0.9, soft=0.4) * 0.9 * front, '#ffffff')   # tiny shine
    # brows
    tilt = {'sad': 14, 'worried': 14, 'angry': -16}.get(expr, 4)
    for sx in (-1, 1):
        put(ell(sx * 15.5, 15.5 + (1.2 if expr in ('sad', 'worried') else 0), 6.2, 1.5, rot=-sx * tilt, soft=0.5) * front, brow)
    # mouth
    if expr in ('soft', 'smile', 'closed'):
        put(arc(0, -21.5, 6.0 if expr == 'soft' else 8.0, 2.4 if expr == 'soft' else 3.6, 1.3) * front, '#3b1d16')
    elif expr == 'sad':
        put(arc(0, -19, 6.0, -2.6, 1.3) * front, '#3b1d16')
    else:
        put(arc(0, -21, 5.0, 0.3, 1.2) * front, '#3b1d16')
    return img


def face_image(name, **kw):
    im = bpy.data.images.new(name, FACE_W, FACE_H, alpha=False)
    im.pixels.foreach_set(paint_face(**kw).astype(np.float32).ravel())
    im.pack()
    return im


def face_material(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.6
    try:
        b.inputs['Subsurface Weight'].default_value = 0.08
        b.inputs['Specular IOR Level'].default_value = 0.2
    except Exception:
        pass
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    return m, tx


def sphere_uv_mesh(name, r, seg=64, rings=32, keep=None):
    """UV sphere whose UVs are lon/lat around the -Y (front) axis; keep(lon,lat)->bool filters verts"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    if keep:
        dead = [v for v in bm.verts if not keep(math.degrees(math.atan2(v.co.x, -v.co.y)), math.degrees(math.asin(max(-1, min(1, v.co.z / r)))))]
        bmesh.ops.delete(bm, geom=dead, context='VERTS')
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        lons = [math.atan2(l.vert.co.x, -l.vert.co.y) for l in f.loops]
        wrap = max(lons) - min(lons) > math.pi
        for l, lo in zip(f.loops, lons):
            if wrap and lo < 0:
                lo += 2 * math.pi
            la = math.asin(max(-1, min(1, l.vert.co.z / l.vert.co.length)))
            l[uvl].uv = (0.5 + lo / (2 * math.pi), 0.5 + la / math.pi)
        f.smooth = True
    bm.to_mesh(me); bm.free()
    return me


# ------------------------------------------------------------------ build
SKIN_B = ('Head', 'neck_01', 'hand_', 'index', 'middle', 'ring', 'pinky', 'thumb')
SHIRT_B = ('spine', 'clavicle', 'upperarm', 'lowerarm')
PANTS_B = ('pelvis', 'thigh', 'calf')
SHOE_B = ('foot', 'ball')


def _cat(name):
    for c, keys in (('skin', SKIN_B), ('shirt', SHIRT_B), ('pants', PANTS_B), ('shoe', SHOE_B)):
        if any(name.startswith(k) or name == k for k in keys):
            return c
    return 'shirt'


def build_person(name='dad', skin='#eab08c', hair='#3b2a20', beard='#5a3a26', expr='soft',
                 shirt_mat=None, pants='#3d4f6e', shoes='#5b3b28', head_r=0.205, leg_scale=0.86,
                 rolled_sleeves=True):
    sc = bpy.context.scene
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(UBC, 'Superhero_Male_FullBody.gltf'))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    body = next(o for o in new if o.type == 'MESH' and o.name.startswith('SuperHero'))
    eyes = next((o for o in new if o.name.startswith('Eyes')), None)
    bpy.context.view_layer.update()
    hb = arm.data.bones['Head']
    head_w = arm.matrix_world @ hb.head_local
    # face the character towards -Y world
    fs = -1
    if eyes is not None:
        ec = eyes.matrix_world @ (sum((Vector(c) for c in eyes.bound_box), Vector()) / 8)
        fs = 1 if ec.y > head_w.y else -1
    print('FACING', '+Y' if fs > 0 else '-Y')
    for o in new:
        if o not in (arm, body):
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = name; body.name = name + '_body'
    if fs > 0:
        arm.rotation_euler.z += math.pi
    bpy.context.view_layer.update()

    vg = {g.index: g.name for g in body.vertex_groups}
    me = body.data
    # --- delete the realistic head (we put a round painted one on)
    hidx = body.vertex_groups['Head'].index
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.active
    dead = [v for v in bm.verts if v[dl].get(hidx, 0.0) > 0.45]
    bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(me); bm.free()

    # --- toy proportions: shorter legs, chunkier hands and feet (bone scale, then baked into the rest pose)
    pb = arm.pose.bones
    for s in ('l', 'r'):
        pb['thigh_' + s].scale = (1.0, leg_scale, 1.0)
        pb['hand_' + s].scale = (1.22, 1.22, 1.22)
        pb['foot_' + s].scale = (1.18, 1.18, 1.18)
    bpy.context.view_layer.update()
    amod = next(m for m in body.modifiers if m.type == 'ARMATURE')
    with bpy.context.temp_override(object=body, active_object=body):
        bpy.ops.object.modifier_apply(modifier=amod.name)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects:
        o.select_set(o == arm)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')

    # --- per-vertex category from the dominant bone, then soften muscles + thicken limbs
    me = body.data
    cats = []
    gsoft = body.vertex_groups.new(name='_soft')
    la = {s: (arm.data.bones['lowerarm_' + s].head_local.copy(), arm.data.bones['hand_' + s].head_local.copy()) for s in ('l', 'r')}
    inv = body.matrix_world.inverted() @ arm.matrix_world
    for v in me.vertices:
        if not v.groups:
            cats.append('shirt'); continue
        g = max(v.groups, key=lambda x: x.weight)
        bn = vg.get(g.group, '')
        c = _cat(bn)
        if c == 'shirt' and rolled_sleeves and bn.startswith('lowerarm'):
            a0, a1 = (inv @ la[bn[-1]][0]), (inv @ la[bn[-1]][1])
            t = (v.co - a0).dot(a1 - a0) / (a1 - a0).length_squared
            if t > 0.42:
                c = 'skin'
        cats.append(c)
        if c in ('shirt', 'pants'):
            gsoft.add([v.index], 1.0, 'REPLACE')
    sm = body.modifiers.new('soft', 'SMOOTH'); sm.factor = 0.7; sm.iterations = 14; sm.vertex_group = '_soft'
    with bpy.context.temp_override(object=body, active_object=body):
        bpy.ops.object.modifier_apply(modifier='soft')
    dp = body.modifiers.new('puff', 'DISPLACE'); dp.direction = 'NORMAL'; dp.mid_level = 0.0; dp.strength = 0.016; dp.vertex_group = '_soft'
    with bpy.context.temp_override(object=body, active_object=body):
        bpy.ops.object.modifier_apply(modifier='puff')
    am = body.modifiers.new('Armature', 'ARMATURE'); am.object = arm
    body.parent = arm

    # --- materials per face (majority vote of its verts)
    dims = tuple(body.dimensions)
    mats = {
        'skin': pmat(name + '_skin', skin, 0.55),
        'shirt': shirt_mat or tartan_gen(name + '_tartan', '#1f4a2c', [('#14253d', 9.0, 0.38, 1.0), ('#0f2a18', 9.0, 0.12, 1.2), ('#c9b36a', 18.0, 0.045, 0.9), ('#8a2a22', 4.5, 0.03, 0.8)], dims),
        'pants': pmat(name + '_jeans', pants, 0.85, sheen=0.2),
        'shoe': pmat(name + '_shoe', shoes, 0.6),
    }
    me.materials.clear()
    order = ['skin', 'shirt', 'pants', 'shoe']
    for k in order:
        me.materials.append(mats[k])
    for p in me.polygons:
        cs = [cats[i] for i in p.vertices]
        p.material_index = order.index(max(set(cs), key=cs.count))
        p.use_smooth = True

    # --- round head with painted face, ears, hair cap
    bpy.context.view_layer.update()
    hbw = arm.matrix_world @ arm.data.bones['Head'].head_local
    centre = hbw + Vector((0, -0.01, head_r * 0.62))
    img = face_image(name + '_face', skin=skin, expr=expr, beard=beard)
    fmat, ftex = face_material(name + '_facemat', img)
    head = bpy.data.objects.new(name + '_head', sphere_uv_mesh(name + '_head', head_r))
    head.data.materials.append(fmat); sc.collection.objects.link(head)
    head.scale = (1.0, 0.95, 0.97)
    ear_me = sphere_uv_mesh(name + '_ear', 1.0, 16, 8); ear_me.materials.append(mats['skin'])
    for sx in (-1, 1):
        e = bpy.data.objects.new(name + '_ear', ear_me); sc.collection.objects.link(e)
        e.parent = head; e.location = (sx * head_r * 0.97, 0.01, -head_r * 0.08); e.scale = (0.022, 0.045, 0.058)
    pts = [(0, 31), (40, 28), (72, 12), (100, -4), (130, -20), (180, -30)]

    def hair_keep(lo, la_):
        a = abs(lo)
        for (a0, t0), (a1, t1) in zip(pts, pts[1:]):
            if a <= a1:
                return la_ >= t0 + (t1 - t0) * (a - a0) / (a1 - a0)
        return la_ >= pts[-1][1]
    hair_o = bpy.data.objects.new(name + '_hair', sphere_uv_mesh(name + '_hair', head_r * 1.05, 64, 32, keep=hair_keep))
    sc.collection.objects.link(hair_o); hair_o.parent = head
    hair_o.data.materials.append(pmat(name + '_hairmat', hair, 0.7))
    so = hair_o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.012; so.offset = 1.0
    # parent the head to the Head bone, keep its world placement
    head.parent = arm; head.parent_type = 'BONE'; head.parent_bone = 'Head'
    bpy.context.view_layer.update()
    head.matrix_world = Matrix.Translation(centre) @ Matrix.Diagonal((1.0, 0.95, 0.97, 1.0))
    return dict(arm=arm, body=body, head=head, hair=hair_o, face_img=img, face_tex=ftex, mats=mats, head_r=head_r)


# ------------------------------------------------------------------ posing
def _upd():
    bpy.context.view_layer.update()


def to_arm(arm, p):
    return arm.matrix_world.inverted() @ Vector(p)


def rot_local(arm, bone, axis_world, deg):
    """rotate a bone by deg about a WORLD axis given in the rest pose frame (composes with existing rotation)"""
    pbn = arm.pose.bones[bone]; pbn.rotation_mode = 'QUATERNION'
    ax = (arm.matrix_world.inverted().to_3x3() @ Vector(axis_world)).normalized()
    M3 = arm.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, ax)
    q = (M3.inverted() @ R @ M3).to_quaternion()
    pbn.rotation_quaternion = pbn.rotation_quaternion @ q


def aim_bone(arm, bone, target_arm):
    _upd()
    pbn = arm.pose.bones[bone]; pbn.rotation_mode = 'QUATERNION'
    M = pbn.matrix.copy()
    cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    want = (Vector(target_arm) - M.translation).normalized()
    R = cur.rotation_difference(want).to_matrix()
    pbn.matrix = Matrix.Translation(M.translation) @ (R @ M.to_3x3()).to_4x4()
    _upd()


def aim_two_bone(arm, upper, lower, end, target_world, pole_world):
    """analytic two-bone IK: places the end bone's head on target, the middle joint bends towards pole"""
    _upd()
    pb = arm.pose.bones
    S = pb[upper].matrix.translation.copy()
    L1 = (arm.data.bones[lower].head_local - arm.data.bones[upper].head_local).length
    L2 = (arm.data.bones[end].head_local - arm.data.bones[lower].head_local).length
    T = to_arm(arm, target_world); P = to_arm(arm, pole_world)
    d = min((T - S).length, (L1 + L2) * 0.999); dr = (T - S).normalized()
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(L1 * L1 - a * a, 0))
    pv = (P - S); pv = (pv - dr * pv.dot(dr)).normalized()
    E = S + dr * a + pv * h
    aim_bone(arm, upper, E)
    aim_bone(arm, lower, S + dr * d)
    return (T - S).length - d     # >0 = could not reach


def curl_fingers(arm, side, deg=(35, 45, 30), thumb=(15, 25, 20), palm_world=(0, 0, -1)):
    for f in ('index', 'middle', 'ring', 'pinky', 'thumb'):
        ds = thumb if f == 'thumb' else deg
        for i, dgr in enumerate(ds, 1):
            bn = f'{f}_0{i}_{side}'
            if bn not in arm.data.bones:
                continue
            d = (arm.matrix_world.to_3x3() @ arm.data.bones[bn].vector).normalized()
            ax = d.cross(Vector(palm_world)).normalized()
            rot_local(arm, bn, ax, dgr)
