"""Bedtime pack (Dec 11, 2026, video 011): props + moves around a bed at night. Story props as `BT.<fn>`, moves as beats.
props : flashlight3 (real spot beam, on/off keys), note3 (taped handwritten note), bunny3 (plush)
moves : sit_up_in_bed (awake, leaning on pillows), look_under_bed (both knees, chest low, flashlight into the gap, back up),
        thumbs_up, flashlight_on
helper: drape_blanket (a real blanket mesh lying over whoever is in the bed: no more box on top of a child), hands_on_edge"""
import math
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import geo as G, mats as MT, pose as PO, motions as MO

MOVES_BEDTIME = ['shine', 'sit_up_in_bed', 'look_under_bed', 'thumbs_up', 'flashlight_on']
WARM = (1.0, 0.74, 0.42)
Z = Vector((0, 0, 1))


# ------------------------------------------------------------------------------------------------ props
def flashlight3(name='flashlight', loc=(0, 0, 0), rot=0, coll=None, col='#c4322a', power=60.0, angle=50.0, bounce=0.1, on=True):
    """hand torch, long axis +Z, light leaves at +Z. Grip it with style 'bottle' (beam = thumb side of the fist)."""
    R = G.root(name, loc, rot, coll)
    body = MT.matte(col, 0.7, 0.02); dark = MT.matte('#2b2a29', 0.8, 0.02)
    G.cyl(R, 'fl_body', 0.0165, 0.125, body, (0, 0, 0), seg=18)
    G.cyl(R, 'fl_cap', 0.0175, 0.014, dark, (0, 0, -0.002), seg=18)
    G.cyl(R, 'fl_neck', 0.0165, 0.025, body, (0, 0, 0.1245), r2=0.028, seg=18)
    G.cyl(R, 'fl_head', 0.0285, 0.028, dark, (0, 0, 0.1495), seg=18)
    G.box(R, 'fl_switch', (0.009, 0.006, 0.018), dark, (0, -0.0175, 0.095), bevel=0.002)
    lens = MT.emission('#ffe2ab', 9.0, name=name + '_lens')
    G.cyl(R, 'fl_lens', 0.024, 0.003, lens, (0, 0, 0.1765), seg=18)
    d = bpy.data.lights.new(name + '_beam', 'SPOT'); d.energy = power; d.color = WARM
    d.spot_size = math.radians(angle); d.spot_blend = 0.55; d.shadow_soft_size = 0.018
    sp = bpy.data.objects.new(name + '_beam', d); G.coll_link(sp, coll)
    sp.parent = R; sp.location = (0, 0, 0.186); sp.rotation_euler = (math.pi, 0, 0)
    b = bpy.data.lights.new(name + '_bounce', 'POINT'); b.energy = power * bounce; b.color = WARM; b.shadow_soft_size = 0.06
    bo = bpy.data.objects.new(name + '_bounce', b); G.coll_link(bo, coll); bo.parent = R; bo.location = (0, 0, 0.30)   # the lit floor glows back at her face
    R['power'] = power; R['bounce'] = bounce; R['lens'] = lens.name
    if not on:
        flashlight_on(None, 1, R, on=False)
    return R


def _lens_sockets(light):
    for nd in bpy.data.materials[light['lens']].node_tree.nodes:
        for k in ('Strength', 'Emission Strength'):
            if k in nd.inputs:
                yield nd.inputs[k]


def flashlight_on(per, f0, light, on=True):
    """click the torch on / off at f0 (beam + lens, no fade). per is only there so it works as a beat."""
    for f, v in ((f0 - 1, not on), (f0, on)):
        for o in light.children:
            if o.type == 'LIGHT':
                o.data.energy = (light['power'] * (light['bounce'] if o.data.type == 'POINT' else 1.0)) if v else 0.0
                o.data.keyframe_insert('energy', frame=f)
        for s in _lens_sockets(light):
            s.default_value = 9.0 if v else 0.05
            s.keyframe_insert('default_value', frame=f)


def beam_dust(name='dust', loc=(0, 0, 0), rot=0, coll=None, size=(0.7, 0.7, 0.5), n=220, r=0.0018, seed=11, drift=0.05, frames=240):
    """dust motes hanging in a box of air (loc = its centre), drifting slowly. Plain matte specks: they show up only where the
    flashlight beam hits them, so no volume and no extra render time. 4 meshes that float at different speeds."""
    import random
    rnd = random.Random(seed); R = G.root(name, loc, rot, coll); mt = MT.solid('#fff3dc', 0.9)
    oct_ = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    tri = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    for k in range(4):
        vs, fs = [], []
        for _ in range(n // 4):
            p = [rnd.uniform(-0.5, 0.5) * s for s in size]; q = r * rnd.uniform(0.6, 1.5); o = len(vs)
            vs += [tuple(p[i] + v[i] * q for i in range(3)) for v in oct_]; fs += [tuple(i + o for i in t) for t in tri]
        me = bpy.data.meshes.new('%s_motes%d' % (name, k)); me.from_pydata(vs, [], fs); me.materials.append(mt)
        ob = bpy.data.objects.new(me.name, me); G.coll_link(ob, coll); ob.parent = R
        d = [rnd.uniform(-1, 1) for _ in range(3)]; ph = rnd.uniform(0, 6.28)
        for f in range(1, frames + 1, 12):
            t = f / 24.0
            ob.location = (drift * (d[0] * t * 0.3 + 0.3 * math.sin(t * 0.9 + ph)), drift * (d[1] * t * 0.3 + 0.3 * math.cos(t * 0.7 + ph)),
                           drift * (0.25 * t + 0.2 * math.sin(t * 1.1 + ph)) - drift * 0.6)
            ob.keyframe_insert('location', frame=f)
    return R


def note3(name='note', loc=(0, 0, 0), rot=0, coll=None, lines=('no monsters.', 'thank you, mom.'), date='', w=0.17, h=0.12,
          paper='#f6edd2', ink='#2a3550'):
    """a paper note, face -Y, top +Z, two strips of tape on the top corners, handwriting + a small date"""
    R = G.root(name, loc, rot, coll); im = MT.solid(ink, 0.9)
    G.box(R, 'note_paper', (w, 0.0012, h), MT.matte(paper, 0.9, 0.02), (0, 0, 0))
    for k in range(5):
        G.box(R, 'note_rule', (w * 0.9, 0.0004, 0.0006), MT.solid('#b9cbd8', 0.9), (0, -0.0008, h * (0.22 - 0.14 * k)))
    font = 'C:/Windows/Fonts/segoepr.ttf'
    for i, t in enumerate(lines):
        G.text(R, t, 0.0175 * w / 0.17, im, (0, -0.0011, h * (0.13 - 0.25 * i)), font=font, extrude=0.0002)
    if date:
        G.text(R, date, 0.0095 * w / 0.17, im, (w * 0.22, -0.0011, -h * 0.4), font=font, extrude=0.0002)
    for sx in (-1, 1):
        G.box(R, 'note_tape', (0.05, 0.0006, 0.016), MT.matte('#d9c48e', 0.6, 0.02), (sx * w * 0.45, -0.0014, h * 0.46),
              rot=(0, math.radians(38 * sx), 0))
    return R


def bunny3(name='bunny', loc=(0, 0, 0), rot=0, coll=None, col='#e9dcc8', inner='#e2a9a0', s=1.0):
    """plush bunny sitting on its base point, faces -Y, 0.3 m tall with the ears"""
    R = G.root(name, loc, rot, coll)
    m = MT.matte(col, 0.92, 0.04); pk = MT.matte(inner, 0.9); dk = MT.matte('#2b2522', 0.6)

    def b(n, r, p, sc=(1, 1, 1), mt=m, tilt=0.0):
        return G.ball(R, 'bunny_' + n, r * s, mt, tuple(x * s for x in p), scale=sc, seg=16, rings=10, rot=(0, tilt, 0))
    b('body', 0.062, (0, 0, 0.062), (1, 0.85, 1.05)); b('head', 0.052, (0, -0.008, 0.155), (1.05, 0.95, 0.95))
    b('belly', 0.04, (0, -0.032, 0.06), (1, 0.6, 1.1), MT.matte('#fbf5ea', 0.92))
    for sx in (-1, 1):
        t = math.radians(10 * sx)
        b('ear', 0.05, (sx * 0.028, 0.0, 0.235), (0.34, 0.22, 1.1), tilt=t)
        b('ear_in', 0.04, (sx * 0.028, -0.008, 0.234), (0.24, 0.12, 1.05), pk, t)
        b('foot', 0.027, (sx * 0.037, -0.052, 0.022), (0.9, 1.4, 0.75)); b('paw', 0.02, (sx * 0.05, -0.034, 0.095), (0.8, 0.9, 1.4))
        b('eye', 0.0065, (sx * 0.02, -0.054, 0.162), (1, 0.5, 1.2), dk)
    b('nose', 0.006, (0, -0.058, 0.147), (1.4, 0.6, 0.9), pk)
    return R


# ------------------------------------------------------------------------------------------------ blanket
def drape_blanket(people, f, foot, head, w, top, name='blanket', mat=None, fold=None, fold_len=0.13, drop=0.2, gap=0.012,
                  thick=0.022, soft=0.05, over=0.06, coll=None):
    """blanket laid over whoever is in the bed at frame f (make it AFTER the bed pose is keyed).
    foot, head = (x, y) of the two ends of the covered strip (middle of the bed); w = mattress width; top = mattress z.
    The cloth rests on the body, falls to the mattress beside it and hangs `drop` over both sides. fold = a second
    material for the turned-back strip at the head end. Returns the mesh object."""
    import scene_check as SCK
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    trees = []
    for per in people:
        vs, polys = [], []
        for ob in SCK.person_objs(per):
            ev = ob.evaluated_get(dg); me = ev.to_mesh(); o = len(vs); mw = ev.matrix_world
            vs += [mw @ v.co for v in me.vertices]; polys += [tuple(i + o for i in p.vertices) for p in me.polygons]
            ev.to_mesh_clear()
        trees.append(BVHTree.FromPolygons(vs, polys))
    A, B = Vector((foot[0], foot[1], 0)), Vector((head[0], head[1], 0)); d = B - A; L = d.length; d.normalize()
    s = Vector((d.y, -d.x, 0)); st = 0.025
    nu, nv = int(L / st) + 1, int(w / st) + 1
    H = [[top + 0.012 for _ in range(nv)] for _ in range(nu)]
    for i in range(nu):
        for j in range(nv):
            p = A + d * (L * i / (nu - 1)) + s * (w * (j / (nv - 1) - 0.5))
            for t in trees:
                hit = t.ray_cast(Vector((p.x, p.y, top + 1.2)), Vector((0, 0, -1)), 1.3)[0]
                if hit is not None:
                    H[i][j] = max(H[i][j], hit.z + gap)
    r = max(1, int(soft / st)); disk = [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1) if a * a + b * b <= r * r]

    def g(M, i, j):
        return M[min(max(i, 0), nu - 1)][min(max(j, 0), nv - 1)]
    D = [[max(g(H, i + a, j + b) for a, b in disk) for j in range(nv)] for i in range(nu)]     # cloth bridges the dips
    for _ in range(3):                                                                          # ... and bends softly
        D = [[max(H[i][j], sum(g(D, i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9) for j in range(nv)]
             for i in range(nu)]
    side = [(over * 0.6, 0.004), (over, 0.02), (over + 0.008, drop * 0.5), (over + 0.014, drop)]   # out past the edge, down
    verts, faces = [], []
    for i in range(nu):
        c = A + d * (L * i / (nu - 1)); row = []
        for o_, dz in reversed(side):
            row.append(c - s * (w / 2 + o_) + Z * (min(D[i][0], top + 0.05) - dz))
        row += [c + s * (w * (j / (nv - 1) - 0.5)) + Z * D[i][j] for j in range(nv)]
        for o_, dz in side:
            row.append(c + s * (w / 2 + o_) + Z * (min(D[i][-1], top + 0.05) - dz))
        verts += row
    nc = nv + 2 * len(side)
    for i in range(nu - 1):
        for j in range(nc - 1):
            faces.append((i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if sum(p.normal.z * p.area for p in me.polygons) < 0:
        me.flip_normals()
    me.materials.append(mat or MT.weave('#e9c46a', 160.0, bump=0.15)); me.materials.append(fold or me.materials[0])
    nf = int(fold_len / st)
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 1 if p.index // (nc - 1) >= nu - 1 - nf else 0
    ob = bpy.data.objects.new(name, me); G.coll_link(ob, coll)
    ob['foot'], ob['head'] = tuple(A + Z * top), tuple(B + Z * top)
    so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = thick; so.offset = 1.0                 # grows away from the body
    sb = ob.modifiers.new('soft', 'SUBSURF'); sb.levels = sb.render_levels = 1
    return ob


# ------------------------------------------------------------------------------------------------ moves
def sit_up_in_bed(per, f0, f1, bed_top, yaw=0.0, prop=44.0, look=None, breath=1.0, knees=8.0):
    """awake in bed, hips on the mattress at bed_top, back leaning on the pillows (prop = degrees up from flat).
    Head towards +Y of yaw. look = a world point for the eyes."""
    PO.rest_head(per)
    Rz = Matrix.Rotation(math.radians(yaw), 3, 'Z'); hip = per.arm.data.bones['thigh_l'].head_local.z
    loc = Vector(bed_top) + Z * 0.1 - (Rz @ Vector((0, hip, 0)))
    for f in range(f0, f1 + 1, 6):
        MO._root_key(per, f, loc=loc, rot=(math.radians(-90), 0, math.radians(yaw)))
        br = math.sin(2 * math.pi * f / MO.FPS / 3.6) * 1.2 * breath
        for b, k in (('spine_01', 0.42), ('spine_02', 0.33), ('spine_03', 0.25)):
            PO.setr(per, b, x=prop * k + br * k, frame=f)
        for s in 'lr':
            PO.setr(per, 'thigh_' + s, x=knees, z=(-2 if s == 'l' else 2), frame=f)
            PO.setr(per, 'calf_' + s, x=knees * 1.6, frame=f); PO.setr(per, 'foot_' + s, x=-25, frame=f)
    if look is not None:
        bpy.context.scene.frame_set(f0); PO.upd()
        _face_dir(per, f0, Vector(look) - per.arm.matrix_world @ PO.pb(per, 'Head').head)


def hands_on_edge(per, blanket, f0, f1, half=0.07, up=0.012, frame=None, sides='lr'):
    """both hands lie on the head-end edge of a drape_blanket, fingers over the cloth (call it after the blanket exists)"""
    sc = bpy.context.scene; sc.frame_set(frame or f0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    ev = blanket.evaluated_get(dg); Mi = ev.matrix_world.inverted(); A, B = Vector(blanket['foot']), Vector(blanket['head'])
    d = (B - A).normalized(); s = Vector((d.y, -d.x, 0)); hs = MO._hsc(per, 'l'); pts = {}
    for k, sx in (('l', 1), ('r', -1)):
        q = B - d * 0.02 + s * (half * sx * (1 if (per.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))).dot(s) > 0 else -1))
        hit, loc, _n, _i = ev.ray_cast(Mi @ (q + Z * 3), Vector((0, 0, -1)))
        pts[k] = (loc if hit else q) + Z * (up + 0.02 * hs) + d * 0.02
    for f in range(f0, f1 + 1, 3):
        sc.frame_set(f); PO.upd()
        for k, sx in (('l', 1), ('r', -1)):
            if k not in sides:
                continue
            out = s * (1 if (pts[k] - B).dot(s) > 0 else -1)
            MO._put(per, k, f, wrist=pts[k], F=(-d * 0.8 - out * 0.35 - Z * 0.45).normalized(), P=-Z - d * 0.4,
                    pole=pts[k] + out * 0.7 - Z * 0.35 - d * 0.25)
            PO.curl(per, k, 0.4, 0.25, frame=f)


def _face_dir(per, f, d, roll=0.0):
    """turn neck + head so the face points along world direction d, whatever the chest is doing (measured on the chest bone)"""
    PO.setr(per, 'neck_01', 0, 0, 0); PO.setr(per, 'Head', 0, 0, 0); PO.upd()
    M = per.arm.matrix_world.to_3x3() @ PO.pb(per, 'Head').matrix.to_3x3()
    M0 = per.arm.data.bones['Head'].matrix_local.to_3x3()                      # rest pose: face = -Y of the rig
    q = M0 @ (M.inverted() @ Vector(d).normalized())
    y = math.degrees(math.atan2(q.x, -q.y)); x = -math.degrees(math.atan2(q.z, math.hypot(q.x, q.y)))
    y = max(-66, min(66, y)); x = max(-30, min(34, x))
    PO.setr(per, 'neck_01', x=x * 0.45, y=y * 0.45, z=roll * 0.4, frame=f)
    PO.setr(per, 'Head', x=x * 0.55, y=y * 0.55, z=roll * 0.6, frame=f)


def _knees(per, f, c, yaw, k, foot=-54):
    """both knees on the floor. c = floor point under the hips when upright; k 0 = upright, 1 = sat back, chest low"""
    B = per.arm.data.bones; Rz = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    Lt = (B['calf_l'].head_local - B['thigh_l'].head_local).length; hip = B['thigh_l'].head_local
    a = 4 + 30 * k; P = 2 + 42 * k; sp = 2 + 34 * k
    ar = math.radians(a); kr = 0.08 * hip.z / 0.88
    back = Lt * (math.sin(ar) - math.sin(math.radians(4)))
    H = Vector((c[0], c[1], Lt * math.cos(ar) + kr)) + Rz @ Vector((0, back, 0))
    R = Rz @ Matrix.Rotation(math.radians(P), 3, 'X')
    MO._root_key(per, f, loc=H - R @ Vector((0, hip.y, hip.z)), rot=(math.radians(P), 0, math.radians(yaw)))
    for b, q in (('spine_01', 0.36), ('spine_02', 0.36), ('spine_03', 0.28)):
        PO.setr(per, b, x=sp * q, y=0, z=0, frame=f)
    for s, sx in (('l', 1), ('r', -1)):
        PO.setr(per, 'thigh_' + s, x=P + a, y=0, z=sx * 5, frame=f); PO.setr(per, 'calf_' + s, x=89 + a, y=0, z=0, frame=f)
        PO.setr(per, 'foot_' + s, x=foot, y=0, z=0, frame=f)


def look_under_bed(per, f0, gap, light, f1=None, up_at=None, up_dur=22, down_dur=1, side='l', at=None, look_up=None,
                   face_k=0.9, sweep=0.12, brace=None, brace_n=None, wait=0):
    """she is on both knees, chest low, the free hand on the bed rail, the flashlight (hand `side`) shining into the gap, and
    (up_at) comes back up on her knees and looks at `look_up`. gap = point on the floor under the bed she searches.
    down_dur > 1: starts upright on her knees and goes down first. face_k: how much her face stays turned towards the
    flashlight side (the camera side) while she looks; 0 = straight into the gap. brace = a point her free hand leans on
    (the bed rail; brace_n = the surface's outward direction); none: the hand stays on her thigh (her arm does not reach the floor)."""
    sc = bpy.context.scene; until = f1 or sc.frame_end
    yaw = math.degrees(per.arm.rotation_euler.z); c = Vector(at) if at else per.arm.location.copy()
    Rz = Matrix.Rotation(math.radians(yaw), 3, 'Z'); sx = 1 if side == 'l' else -1
    fw = Rz @ Vector((0, -1, 0)); out = Rz @ Vector((sx, 0, 0))                # out = towards the flashlight side
    o = 'r' if side == 'l' else 'l'; gap = Vector(gap); hs = MO._hsc(per, o)
    MO.hold_item(per, side, light, 'bottle')
    for f in range(min(f0, 1) if down_dur <= 1 else f0, until + 1):    # going down: earlier frames belong to other moves
        k = 1.0 if down_dur <= 1 else MO.ss(f0 + wait, f0 + wait + down_dur, f)   # wait: upright on her knees first
        if up_at:
            k *= 1.0 - MO.ss(up_at, up_at + up_dur, f)
        sc.frame_set(f); _knees(per, f, c, yaw, k); PO.upd()
        hd = per.arm.matrix_world @ PO.pb(per, 'Head').head
        low = ((gap + Z * 0.1 - hd).normalized() + out * face_k).normalized()
        tgt = low if look_up is None else low.lerp((Vector(look_up) - hd).normalized(), 1 - k)
        _face_dir(per, f, tgt, roll=-9 * k * sx)
        PO.upd()
        # flashlight: low and forward while searching, at her lap when up; it always points into the gap
        S = (c + fw * 0.40 + out * 0.21 + Z * 0.17).lerp(c + fw * 0.22 + out * 0.2 + Z * 0.53, 1 - k)
        sw = math.sin(2 * math.pi * f / 66.0) * sweep * k
        # Liyams Dec 11: once she is up the torch points at the floor ahead (along the forearm), not back into the gap (bent wrist)
        T_ = (gap + out * sw - S).normalized().lerp((fw * 0.55 - Z * 0.8 + out * 0.1).normalized(), 1 - k).normalized()
        MO._put(per, side, f, sock=S, T=T_, P=-out, pole=c - fw * 0.1 + out * 0.75 + Z * 0.55)
        # other hand: palm on the floor -> on her thigh
        hip = (per.arm.matrix_world @ PO.pb(per, 'thigh_' + o).head); kn = (per.arm.matrix_world @ PO.pb(per, 'calf_' + o).head)
        q1 = hip + fw * 0.13 - out * 0.02 + Z * 0.05; F1 = (fw - Z * 0.3).normalized(); P1 = -Z        # resting flat on the thigh (Dec 11: was bent back)
        if brace is None:
            MO._put(per, o, f, wrist=q1, F=F1, P=P1, pole=c - out * 0.8 + Z * 0.5)
        else:
            n = Vector(brace_n or -fw).normalized(); F0 = (Z.cross(n) * (1 if Z.cross(n).dot(out) < 0 else -1) + Z * 0.35).normalized()
            q0 = Vector(brace) + n * 0.017 * hs - F0 * 0.05 * hs
            F, Pq = MO._turn(o, F1, P1, F0, -n, k)
            MO._put(per, o, f, wrist=q1.lerp(q0, k) + n * 0.06 * math.sin(math.pi * k), F=F, P=Pq, pole=hd - out * 0.6 - Z * 0.5)
        PO.curl(per, o, 0.08 + 0.2 * (1 - k), 0.05, frame=f)
    PO.grip(per, side, 'power', frame=min(f0, 1))


def shine(per, f0, f1, light, keys, side='r', look=0.8, look_until=None):
    """standing: the flashlight in hand `side` at chest height, pointing at keys = [(frame, (x, y, z)), ...] (eased between
    keys). look = how much her face follows the beam, until look_until (then other moves own the head)."""
    sc = bpy.context.scene; sx = 1 if side == 'l' else -1; lu = look_until or f1
    MO.hold_item(per, side, light, 'bottle')
    ks = sorted((int(f), Vector(p)) for f, p in keys)

    def tgt(f):
        if f <= ks[0][0]:
            return ks[0][1]
        for (fa, pa), (fb, pb) in zip(ks, ks[1:]):
            if f <= fb:
                return pa.lerp(pb, MO.ss(fa, fb, f))
        return ks[-1][1]
    for f in range(f0, f1 + 1):
        sc.frame_set(f); PO.upd()
        M = per.arm.matrix_world.to_3x3(); Sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
        fw = M @ Vector((0, -1, 0)); sd = M @ Vector((sx, 0, 0)); t = tgt(f)
        d = t - Sh; d.z = 0; d = d.normalized() if d.length > 1e-4 else fw
        S = Sh + (fw * 0.6 + d * 0.4).normalized() * 0.30 - Z * 0.17 - sd * 0.03
        MO._put(per, side, f, sock=S, T=(t - S).normalized(), P=-sd, pole=Sh + sd * 0.45 - Z * 0.6)
        if look and f <= lu:
            hd = per.arm.matrix_world @ PO.pb(per, 'Head').head
            _face_dir(per, f, fw.lerp((t - hd).normalized(), look))
    PO.grip(per, side, 'power', frame=f0)


def thumbs_up(per, f0, side='r', f1=None, dur=10, out=0.34, up=0.02, toward=None):
    """raise a fist with the thumb up in front of the shoulder and keep it there until f1.
    toward = world point the arm reaches towards (the person who should see it)"""
    sc = bpy.context.scene; until = f1 or sc.frame_end; sx = 1 if side == 'l' else -1
    sc.frame_set(f0); PO.upd()
    H0 = (per.arm.matrix_world @ PO.pb(per, 'hand_' + side).head).copy()
    hb = per.arm.matrix_world.to_3x3() @ PO.pb(per, 'hand_' + side).matrix.to_3x3()
    F0, P0 = hb @ Vector((0, 1, 0)), hb @ Vector((0, 0, 1))
    for f in range(f0, until + 1):
        sc.frame_set(f); PO.upd()
        M = per.arm.matrix_world.to_3x3(); S = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
        fw = M @ Vector((0, -1, 0)); sd = M @ Vector((sx, 0, 0))
        if toward is not None:
            fw = Vector(toward) - S
        fw.z = 0; fw.normalize()
        t = MO.ss(f0, f0 + dur, f); bump = 0.018 * math.sin(math.pi * min(1, max(0, (f - f0 - dur) / 8)))
        P = H0.lerp(S + fw * out + Z * (up + bump) + sd * 0.02, t) + fw * 0.05 * math.sin(math.pi * t)
        F1 = (fw * 0.8 - sd * 0.45); F1.z = 0; F1.normalize()
        F, Pq = MO._turn(side, F0, P0, F1, MO._basis(side, F=F1, T=Z)[2], t)
        MO._put(per, side, f, wrist=P, F=F, P=Pq, pole=S + sd * 0.45 - Z * 0.6)
    for f in range(f0, until + 1):                                             # every frame: an earlier move may have keyed them
        k = 0.2 + 0.8 * MO.ss(f0, f0 + dur - 2, f)
        for fn in ('index', 'middle', 'ring', 'pinky'):
            PO.setr(per, '%s_01_%s' % (fn, side), x=88 * k, frame=f); PO.setr(per, '%s_02_%s' % (fn, side), x=95 * k, frame=f)
        PO.setr(per, 'thumb_01_' + side, x=6 - 10 * k, z=0, frame=f); PO.setr(per, 'thumb_02_' + side, x=4, frame=f)


def tuck_in(ctx, who, mat, fold=None, foot_off=0.06, neck_off=0.15, hands=False):
    """story helper (call from per_frame at f == 1): drape a blanket over `who` lying / sitting in the grow_bedroom bed"""
    b = ctx['spec']['bed']; per = ctx['cast'][who]
    neck = (per.arm.matrix_world @ PO.pb(per, 'neck_01').head).y
    bl = drape_blanket([per], 1, (b['x'], b['foot_y'] + foot_off), (b['x'], neck - neck_off), b['w'], b['top'], mat=mat,
                       fold=fold or MT.weave('#f4efe4', 160.0, bump=0.15))
    if hands:
        hands_on_edge(per, bl, 1, ctx['NF'])
    return bl


def swing(name, keys):
    """key a hinge empty's z rotation: keys = [(frame, degrees), ...] (eased by Blender's bezier keys)"""
    ob = bpy.data.objects[name]
    for f, d in keys:
        ob.rotation_euler.z = math.radians(d); ob.keyframe_insert('rotation_euler', index=2, frame=f)
