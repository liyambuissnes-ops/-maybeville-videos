"""Maybeville people, built from scratch (no downloads): toy bodies on a custom rig.
  build_person(name, kind, hair, outfit, skin, colors, beard, expr) -> Person
Body = ONE smooth skinned mesh (skin modifier + subsurf) on an armature with spine, neck, head, arms,
legs and 5 fingers (2 joints) per hand. Round head with a 3-layer PAINTED face (faces.py).
Hands (palm + chunky finger segments), shoes, hair and clothing extras are rigid parts parented to bones.
Bone rolls are set so that +X rotation = FLEX (spine/neck/head bend forward, arm raises forward,
elbow bends, thigh lifts forward, knee bends, fingers curl). See pose.py."""
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Quaternion
import faces as F
import mats as MT
import hair as HR

K_SKIN = 0.92          # skin+subsurf: cross-section radius = cage radius * K

# ------------------------------------------------------------------ body kinds (metres, character faces -Y)
# Measured on tinyplanetlab frames (Dec 3): adult head = 1/6.5-1/7 of the height, kid about 1/4.7, toddler 1/4,
# baby 1/3. Egg heads (taller than wide), short necks, natural builds, arms that hang at the sides.
KINDS = {
    #            hip   torso  sh     up    fore  head_a neck  chest(rx,ry)  waist         pelvis        arm r (top,elb,wr)    leg r (top,knee,ankle)   hx    hand  foot
    'man':      (0.93, 0.52, 0.190, 0.29, 0.26, 0.095, 0.09, (.168, .118), (.150, .110), (.155, .110), (.050, .042, .035), (.075, .055, .042),     .090, 1.05, 1.05),
    'woman':    (0.88, 0.48, 0.165, 0.27, 0.24, 0.090, 0.085, (.150, .108), (.125, .095), (.155, .110), (.042, .036, .030), (.070, .050, .038),     .088, .92, .92),
    'teen':     (0.84, 0.45, 0.160, 0.26, 0.23, 0.090, 0.08, (.140, .100), (.125, .092), (.140, .100), (.040, .034, .029), (.065, .048, .037),      .085, .90, .90),
    'kid':      (0.64, 0.36, 0.122, 0.215, 0.19, 0.088, 0.078, (.100, .080), (.096, .078), (.100, .078), (.038, .033, .028), (.054, .044, .035),     .066, .80, .78),
    'toddler':  (0.34, 0.24, 0.090, 0.11, 0.10, 0.080, 0.03, (.095, .080), (.100, .082), (.095, .078), (.028, .025, .022), (.040, .034, .028),      .055, .58, .55),
    'baby':     (0.20, 0.17, 0.070, 0.075, 0.065, 0.072, 0.015, (.075, .068), (.080, .070), (.075, .066), (.024, .022, .019), (.030, .027, .023),   .042, .45, .42),
    'grandpa':  (0.90, 0.52, 0.185, 0.28, 0.25, 0.094, 0.08, (.170, .125), (.165, .130), (.155, .115), (.047, .040, .034), (.070, .053, .041),      .090, 1.0, 1.0),
    'grandma':  (0.84, 0.47, 0.160, 0.26, 0.23, 0.088, 0.075, (.150, .115), (.140, .110), (.158, .115), (.042, .036, .031), (.068, .050, .039),     .088, .90, .90),
}
KINDS = {k: v[:13] + (v[13] * 0.86,) + v[14:] for k, v in KINDS.items()}   # HAND_K: small compact hands (Dec 4 limb check vs controller reel)
# Dec 4 user: "bodies need more thickness" (reels: barrel torsos, thick arms, legs nearly touching). Heads unchanged.
THICK_W, THICK_D, THICK_ARM, THICK_LEG, THICK_HAND = 1.1, 1.48, 1.36, 1.34, 1.12


def _thicken(v):
    (hip, torso, sh, up, fore, ha, neck, ch, wa, pe, ar, lr, hx) = v[:13]
    sh = sh + ch[0] * (THICK_W - 1) + ar[0] * 0.86 * (THICK_ARM - 1)     # arms move out with the wider torso
    t = lambda p: (p[0] * THICK_W, p[1] * THICK_D)
    return (hip, torso, sh, up, fore, ha, neck, t(ch), t(wa), t(pe), tuple(x * THICK_ARM for x in ar),
            tuple(x * THICK_LEG for x in lr), hx * THICK_W, v[13] * THICK_HAND) + v[14:]


KINDS = {k: _thicken(v) for k, v in KINDS.items()}
# Dec 6 user + reference reel DfTKrusR3Vq: "her arms feel too long" -> hanging hands stop at the hip, not mid-thigh
ARM_LEN_K = 0.88
NECK_K = 0.5   # neck radius as a share of the head size (Dec 6: thicker necks)
NOSE_LAT = -11.0   # nose height on the head (Dec 6)
NOSE_DEFAULT = 'none'   # Liyams Dec 6: NO noses (styles kept only as options)
NOSE_STYLES = {'button': (0.11, 0.09, 0.085), 'round': (0.19, 0.15, 0.17), 'drop': (0.12, 0.13, 0.24), 'wide': (0.25, 0.09, 0.10), 'none': (0, 0, 0)}   # unit-head space; pick per person with colors=dict(nose=...)
KINDS = {k: v[:3] + (v[3] * ARM_LEN_K, v[4] * ARM_LEN_K) + v[5:] for k, v in KINDS.items()}
# egg head semi-axes as multiples of head_a (width/2): depth, height
HEAD_SHAPE = {'man': (1.0, 1.16), 'woman': (1.0, 1.16), 'teen': (1.0, 1.15), 'kid': (1.0, 1.13), 'toddler': (1.0, 1.08),
              'baby': (1.0, 0.96), 'grandpa': (1.0, 1.04), 'grandma': (1.0, 1.04)}
HEAD_GROW = 1.3     # round 2: rounder, slightly bigger heads (reel width/height ~0.8)
ARM_GROW = 0.9       # (unused since Dec 4 body study)
ARM_K = 0.86         # Dec 4 limb check: thin even tube arms like the controller reel
HAND_K = 0.86        # small compact hands, short fingers
LEG_GROW = 0.92      # slim legs
SH_GROW = -0.012     # narrower shoulders
SUBSURF_LV = 1       # Dec 4 quality pass: reel bodies are low-poly with smooth shading
FAB_R, FAB_SHEEN, SKIN_R = 0.58, 0.35, 0.55   # soft satin, not chalk
ADULTS = ('man', 'woman', 'teen', 'grandpa', 'grandma')
ROUGH = 1.0   # Dec 4: user likes the rough edges on the reel people (decimate ratio)
ARM_DOWN = math.radians(65)    # build pose: arms 25 deg from vertical (clean weights); pose.relax() brings them to the sides


HEAD_GROW_KIND = {'kid': 1.12, 'toddler': 1.15, 'baby': 1.15}   # match refs/user_backpack.png: kid head ~1/5.5 of height


def head_dims(kind):
    a = KINDS[kind][5] * HEAD_GROW_KIND.get(kind, HEAD_GROW); d, h = HEAD_SHAPE[kind]
    W = 1.1                                  # user Dec 3: heads slightly wider (same height)
    return a * W, a * d, a * h


class Person:
    pass


def _link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob); return ob


def _rbox_mesh(name, sx, sy, sz):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _shoe_mesh(name, w, L, h):
    """sneaker: flat sole line, toe lower and slightly narrower than the heel (front = -Y), crisp edges"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).y) > 0.5], cuts=3)
    for v in bm.verts:
        x, y, z = v.co.x * w, v.co.y * L, v.co.z * h
        t = min(1.0, max(0.0, (-y / L) + 0.1))          # 0 at the heel .. 1 at the toe
        if z > 0:
            z -= h * 0.42 * t ** 1.5                     # toe slopes down
        x *= 1 - 0.12 * t
        v.co = (x, y, z)
    bm.to_mesh(me); bm.free()
    return me


def capsule_mesh(name, r, L, seg=16, rings=8):
    """capsule along local +Y, from y=0 to y=L (rounded ends included)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    for v in bm.verts:
        z = v.co.z; v.co.z = v.co.y; v.co.y = z                     # pole along Y
        v.co.y = v.co.y + (L - r if v.co.y > 0 else r) if L > 2 * r else v.co.y * (L / (2 * r)) + L / 2
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def basis(x, y, z, origin):
    """orthonormal right-handed frame from x and y (z is recomputed as x cross y so nothing is mirrored)"""
    x = Vector(x).normalized(); y = Vector(y); y = (y - x * y.dot(x)).normalized(); z = x.cross(y)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = origin
    return M


def bone_child(ob, arm, bone, Mw):
    """parent ob to a bone and keep the given world matrix"""
    ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = Mw
    return ob


# ------------------------------------------------------------------ joints
def joints(kind):
    (hip, torso, sh, up, fore, head_r, neck, chest, waist, pelvis, ar, lr, hx, hs, fs) = KINDS[kind]
    if kind in ADULTS:
        sh += SH_GROW
    J = {}
    J['P'] = Vector((0, 0, hip + 0.05 * torso))
    J['W'] = Vector((0, 0, hip + torso * 0.36))
    J['C'] = Vector((0, 0, hip + torso * 0.68))
    J['T'] = Vector((0, 0, hip + torso * 0.90))
    J['N'] = Vector((0, 0.005, hip + torso))
    J['NT'] = Vector((0, 0.005, hip + torso + neck))
    for s, sx in (('l', 1), ('r', -1)):
        S = Vector((sx * sh, 0.008, hip + torso * 0.865))
        d = Vector((sx * math.cos(ARM_DOWN), 0, -math.sin(ARM_DOWN)))
        E = S + d * up + Vector((0, 0.004, 0))
        Wr = E + d * fore + Vector((0, -0.01, 0))
        J['S' + s], J['E' + s], J['Wr' + s] = S, E, Wr
        H = Vector((sx * hx, 0, hip))
        A = Vector((sx * hx, 0.01, 0.085 * fs))
        Kn = Vector((sx * hx, -0.008, (hip + A.z) * 0.5))
        J['H' + s], J['K' + s], J['A' + s] = H, Kn, A
        J['B' + s] = A + Vector((0, -0.13 * fs, -0.05 * fs))      # ball of the foot
        J['Toe' + s] = J['B' + s] + Vector((0, -0.06 * fs, 0))
    return J


# ------------------------------------------------------------------ body mesh (skin modifier + subsurf)
def _body_mesh(name, kind, J):
    (hip, torso, sh, up, fore, head_r, neck, chest, waist, pelvis, ar, lr, hx, hs, fs) = KINDS[kind]
    V, E, R = [], [], []

    def add(p, r):
        V.append(tuple(p)); R.append((r[0] / K_SKIN, r[1] / K_SKIN)); return len(V) - 1
    nr = head_r * NECK_K               # Dec 6 Liyams: thicker, sturdier necks (were 0.33 and looked flimsy)
    # reel body study (Dec 4): thick even tube arms for EVERY kind, boxy straight torso (waist ~ chest)
    ar = (ar[0] * ARM_K, ar[0] * ARM_K * 0.9, ar[0] * ARM_K * 0.8)     # Dec 4 thick arms: wrist tapers into the hand (no gap)
    if kind in ADULTS:
        lr = tuple(x * LEG_GROW for x in lr)
        chest = (chest[0] * 0.92, chest[1] * 0.9)
    waist = (chest[0] * 0.96, max(waist[1], chest[1] * 0.95)); pelvis = (max(pelvis[0], chest[0] * 0.95), pelvis[1])
    iP = add(J['P'], pelvis); iW = add(J['W'], waist); iC = add(J['C'], chest)
    iT = add(J['T'], (chest[0] * 0.9, chest[1] * 0.9))
    iN = add(J['N'], (nr, nr)); iNT = add(J['NT'], (nr, nr))
    E += [(iP, iW), (iW, iC), (iC, iT), (iT, iN), (iN, iNT)]
    for s in ('l', 'r'):
        iS = add(J['S' + s] + Vector((0, 0, ar[0] * 0.12)), (ar[0] * 1.12, ar[0] * 1.06))   # rounded shoulder cap on a boxy torso (reels)
        mid = (J['S' + s] + J['E' + s]) * 0.5
        iU = add(mid, (ar[0] * 0.97, ar[0] * 0.97))
        iE = add(J['E' + s], (ar[1] * 0.96, ar[1] * 0.96))
        iWr = add(J['Wr' + s] - (J['E' + s] - J['Wr' + s]).normalized() * ar[2] * 0.35, (ar[2], ar[2] * 0.85))   # ends inside the palm
        E += [(iT, iS), (iS, iU), (iU, iE), (iE, iWr)]
        iH = add(J['H' + s] + Vector((0, 0, 0.01)), (lr[0], lr[0] * 0.98))
        iTh = add((J['H' + s] + J['K' + s]) * 0.5, (lr[0] * 0.88, lr[0] * 0.9))
        iK = add(J['K' + s], (lr[1], lr[1]))
        iCa = add(J['K' + s].lerp(J['A' + s], 0.38) + Vector((0, 0.008, 0)), ((lr[0] + lr[1]) * 0.5, (lr[0] + lr[1]) * 0.52))
        iA = add(J['A' + s] + Vector((0, 0, 0.0)), (lr[2], lr[2]))
        E += [(iP, iH), (iH, iTh), (iTh, iK), (iK, iCa), (iCa, iA)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, E, [])
    ob = _link(bpy.data.objects.new(name, me))
    sk = ob.modifiers.new('skin', 'SKIN'); sk.use_smooth_shade = True; sk.branch_smoothing = 0.6
    sv = me.skin_vertices[0].data
    for i, r in enumerate(R):
        sv[i].radius = r
    sv[iP].use_root = True
    ss = ob.modifiers.new('sub', 'SUBSURF'); ss.levels = SUBSURF_LV; ss.render_levels = SUBSURF_LV   # Dec 4: low-poly reel look (2 = clay blobs)
    bpy.context.view_layer.update()
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier='skin')
        bpy.ops.object.modifier_apply(modifier='sub')
    dm = ob.modifiers.new('rough', 'DECIMATE'); dm.ratio = ROUGH      # faceted low-poly outline like the reel people
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier='rough')
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


# ------------------------------------------------------------------ armature
FING_K = 0.71       # Dec 4: fingers 50% smaller than the old 1.22 hands (0.86 * 0.71 = 0.61)
FINGERS = tuple((f, off * 0.85, (a * FING_K, b * FING_K)) for f, off, (a, b) in (('index', 0.027, (0.03, 0.025)), ('middle', 0.009, (0.033, 0.027)), ('ring', -0.009, (0.031, 0.025)), ('pinky', -0.026, (0.025, 0.02))))


def _hand_frame(J, s):
    sx = 1 if s == 'l' else -1
    d = (J['Wr' + s] - J['E' + s]).normalized()
    p = Vector((-sx, 0, 0)); p = (p - d * p.dot(d)).normalized()          # palm faces the body
    t = p.cross(d).normalized()
    if t.y > 0:
        t = -t                                                         # thumb points forward
    return d, t, p


def _armature(name, kind, J):
    (hip, torso, sh, up, fore, head_r, neck, chest, waist, pelvis, ar, lr, hx, hs, fs) = KINDS[kind]
    ad = bpy.data.armatures.new(name + '_rig'); ad.display_type = 'STICK'
    arm = _link(bpy.data.objects.new(name, ad))
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects:
        o.select_set(o == arm)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    FWD, BACK, UP = Vector((0, -1, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

    def B(n, h, t, parent=None, roll=FWD, connect=False, deform=True):
        b = eb.new(n); b.head = h; b.tail = t
        b.align_roll(roll); b.use_deform = deform
        if parent:
            b.parent = eb[parent]; b.use_connect = connect
        return b
    B('root', Vector((0, 0, 0)), Vector((0, -0.2, 0)), roll=UP, deform=False)
    B('pelvis', J['P'] - Vector((0, 0, 0.07)), J['P'], 'root')
    B('spine_01', J['P'], J['W'], 'pelvis')
    B('spine_02', J['W'], J['C'], 'spine_01', connect=True)
    B('spine_03', J['C'], J['N'], 'spine_02', connect=True)
    B('neck_01', J['N'], J['NT'], 'spine_03', connect=True)
    B('Head', J['NT'], J['NT'] + Vector((0, 0, head_dims(kind)[2] * 1.6)), 'neck_01', connect=True)
    for s, sx in (('l', 1), ('r', -1)):
        B('clavicle_' + s, Vector((sx * 0.025, 0.01, J['S' + s].z)), J['S' + s], 'spine_03', roll=UP)
        B('upperarm_' + s, J['S' + s], J['E' + s], 'clavicle_' + s, connect=True)
        B('lowerarm_' + s, J['E' + s], J['Wr' + s], 'upperarm_' + s, connect=True)
        d, t, p = _hand_frame(J, s)
        pl = 0.075 * hs
        B('hand_' + s, J['Wr' + s], J['Wr' + s] + d * pl, 'lowerarm_' + s, roll=p, connect=True)
        for f, off, (l1, l2) in FINGERS:
            k = J['Wr' + s] + d * pl + t * off * hs
            B(f'{f}_01_{s}', k, k + d * l1 * hs, 'hand_' + s, roll=p)
            B(f'{f}_02_{s}', k + d * l1 * hs, k + d * (l1 + l2) * hs, f'{f}_01_{s}', roll=p, connect=True)
        tb = J['Wr' + s] + d * pl * 0.25 + t * 0.03 * hs + p * 0.012 * hs
        td = (d * 0.55 + t * 0.75 + p * 0.25).normalized()
        B('thumb_01_' + s, tb, tb + td * 0.03 * FING_K * hs, 'hand_' + s, roll=p)
        B('thumb_02_' + s, tb + td * 0.03 * FING_K * hs, tb + td * 0.056 * FING_K * hs, 'thumb_01_' + s, roll=p, connect=True)
        B('thigh_' + s, J['H' + s], J['K' + s], 'pelvis')
        B('calf_' + s, J['K' + s], J['A' + s], 'thigh_' + s, roll=BACK, connect=True)
        B('foot_' + s, J['A' + s], J['B' + s], 'calf_' + s, roll=UP, connect=True)
        B('ball_' + s, J['B' + s], J['Toe' + s], 'foot_' + s, roll=UP, connect=True)
        # Dec 6 (Liyams: "limbs able to twist and turn for my other ai"): Unreal-style TWIST bones. They are children
        # of the limb, so a tool that never touches them still gets a normal limb; in Blender a driver spreads the twist
        # along the limb (no candy-wrapper wrists / shoulders). deform is switched on after skinning (_twist_split).
        S, E, Wr = J['S' + s], J['E' + s], J['Wr' + s]
        B('upperarm_twist_01_' + s, S, S.lerp(E, 0.5), 'upperarm_' + s, deform=False)
        B('lowerarm_twist_01_' + s, E.lerp(Wr, 0.5), Wr, 'lowerarm_' + s, deform=False)
        B('thigh_twist_01_' + s, J['H' + s], J['H' + s].lerp(J['K' + s], 0.5), 'thigh_' + s, deform=False)
        # PROP SOCKET: where a held thing sits (centre of a closed grip, just off the palm). Y = handle axis (across
        # the knuckles, toward the thumb), Z = out of the palm. Parent any prop here and it is in the hand.
        hp = Wr + d * pl * 0.6 + p * 0.036 * hs - t * 0.004 * hs
        B('hand_prop_' + s, hp, hp + t * 0.05 * hs, 'hand_' + s, roll=p, deform=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        # Dec 6: limbs twist FIRST, then bend (YXZ): a palm / knee twist can never swing the bent limb sideways
        pb.rotation_mode = 'YXZ' if pb.name.split('_')[0] in ('upperarm', 'lowerarm', 'hand', 'thigh', 'calf') else 'XYZ'
    for tw, src, k in TWIST_DRIVE:
        for s in ('l', 'r'):
            fc = arm.pose.bones[tw + s].driver_add('rotation_euler', 1); dr = fc.driver
            # swing-twist read of the source bone's local rotation = its pure roll around its length. (Reading the
            # euler Y flickered when an arm is raised high - YXZ gimbal, highfive check Dec 6.)
            dr.type = 'SCRIPTED'; v = dr.variables.new(); v.name = 'tw'; v.type = 'TRANSFORMS'
            v.targets[0].id = arm; v.targets[0].bone_target = src + s
            v.targets[0].transform_type = 'ROT_Y'; v.targets[0].rotation_mode = 'SWING_TWIST_Y'
            v.targets[0].transform_space = 'LOCAL_SPACE'
            dr.expression = f'tw*{k}'                    # simple expression: runs without "Allow Execution"
    return arm


# twist bone, the bone whose Y (twist) it follows, how much.  upper arm / thigh: the shoulder / hip half UNDOES half
# the limb twist (skin there stays put), forearm: the wrist half follows half of the hand's twist (real forearm roll).
TWIST_DRIVE = (('upperarm_twist_01_', 'upperarm_', -0.5), ('lowerarm_twist_01_', 'hand_', 0.5), ('thigh_twist_01_', 'thigh_', -0.5))
# weight ramp along the PARENT bone (t 0 = head, 1 = tail): share of the parent's weight given to the twist bone
TWIST_RAMP = {'upperarm_twist_01_': ('upperarm_', lambda t: 1 - _smooth(0.05, 0.75, t)),
              'lowerarm_twist_01_': ('lowerarm_', lambda t: _smooth(0.2, 0.95, t)),
              'thigh_twist_01_': ('thigh_', lambda t: 1 - _smooth(0.05, 0.75, t))}


def _smooth(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def _twist_split(body, arm):
    """move part of each limb's skin weight onto its twist bone (ramped along the limb), then make them deform"""
    P = np.array([v.co[:] for v in body.data.vertices])
    for tw, (par, ramp) in TWIST_RAMP.items():
        for s in ('l', 'r'):
            g = body.vertex_groups.get(par + s)
            if g is None:
                continue
            b = arm.data.bones[par + s]
            _, t = _seg_dist(P, np.array(b.head_local[:]), np.array(b.tail_local[:]))
            f = ramp(t)
            gt = body.vertex_groups.get(tw + s) or body.vertex_groups.new(name=tw + s)
            for v in body.data.vertices:
                for gg in v.groups:
                    if gg.group == g.index and gg.weight > 0:
                        w = gg.weight; k = float(f[v.index])
                        if k > 0.001:
                            g.add([v.index], w * (1 - k), 'REPLACE'); gt.add([v.index], w * k, 'REPLACE')
                        break
            arm.data.bones[tw + s].use_deform = True


# ------------------------------------------------------------------ weights (distance to bone segments)
BODY_BONES = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head'] + \
    [f'{b}_{s}' for s in ('l', 'r') for b in ('clavicle', 'upperarm', 'lowerarm', 'hand', 'thigh', 'calf', 'foot')]


def _seg_dist(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t


def _weights(body, arm, blend=0.034, write=True):
    P = np.array([v.co[:] for v in body.data.vertices])
    D = []; T = {}
    for bn in BODY_BONES:
        b = arm.data.bones[bn]
        d, t = _seg_dist(P, np.array(b.head_local[:]), np.array(b.tail_local[:]))
        if bn.startswith('clavicle'):
            d = d + 0.03                                    # clavicles only take the shoulder top
        D.append(d); T[bn] = t
    D = np.array(D)                                         # (bones, verts)
    dmin = D.min(axis=0)
    Wt = np.exp(-(D - dmin) / blend)
    Wt[Wt < 0.03] = 0
    top3 = np.argsort(-Wt, axis=0)[:3]
    mask = np.zeros_like(Wt, bool)
    np.put_along_axis(mask, top3, True, axis=0)
    Wt = Wt * mask; Wt /= Wt.sum(axis=0, keepdims=True)
    if write:
        for i, bn in enumerate(BODY_BONES):
            g = body.vertex_groups.new(name=bn)
            idx = np.nonzero(Wt[i] > 0)[0]
            for j in idx:
                g.add([int(j)], float(Wt[i, j]), 'REPLACE')
    return np.array(BODY_BONES)[np.argmax(Wt, axis=0)], T, P


def _heat_weights(body, arm):
    """Blender bone-heat skinning (smooth, free joints) + a weight smooth pass. Returns True if it worked."""
    try:
        vl = bpy.context.view_layer
        for o in vl.objects:
            o.select_set(False)
        body.select_set(True); arm.select_set(True); vl.objects.active = arm
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        g = body.vertex_groups.get('upperarm_l')
        ok = g is not None and any(gg.group == g.index and gg.weight > 0.5 for v in body.data.vertices for gg in v.groups)
        if not ok:
            return False
        vl.objects.active = body
        try:
            with bpy.context.temp_override(object=body, active_object=body, selected_objects=[body]):
                bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
                bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=4, expand=0.0)
                bpy.ops.object.mode_set(mode='OBJECT')
        except Exception as e:
            print('weight smooth skipped', e)
            try:
                bpy.ops.object.mode_set(mode='OBJECT')
            except Exception:
                pass
        return True
    except Exception as e:
        print('heat weights failed, using distance weights', e)
        return False


# ------------------------------------------------------------------ outfits
# top: (style, sleeve 0..1 of the arm), bottom: (style, length 0..1 of the leg); extras
OUTFITS = {
    'tartan_shirt': dict(top='tartan', sleeve=0.62, bottom='jeans', leg=1.0, extras=['collar', 'cuff']),
    'tshirt': dict(top='solid', sleeve=0.34, bottom='jeans', leg=1.0, extras=['print']),
    'tshirt_shorts': dict(top='solid', sleeve=0.34, bottom='solid2', leg=0.45, extras=['print']),
    'sweater': dict(top='knit', sleeve=0.97, bottom='trousers', leg=1.0, extras=['white_collar', 'print']),
    'turtleneck': dict(top='knit', sleeve=0.97, bottom='trousers', leg=1.0, extras=['turtle']),
    'cardigan': dict(top='knit', sleeve=0.97, bottom='trousers', leg=1.0, extras=['cardigan']),
    'pajamas': dict(top='pj', sleeve=0.97, bottom='pj', leg=1.0, extras=['crew']),
    'dress': dict(top='dress', sleeve=0.3, bottom='skin', leg=0.0, extras=['skirt']),
    'overalls': dict(top='solid', sleeve=0.34, bottom='denim', leg=1.0, extras=['bib']),
    'hoodie': dict(top='solid', sleeve=0.97, bottom='jeans', leg=1.0, extras=['hood', 'pocket']),
    'onesie': dict(top='pj', sleeve=0.97, bottom='pj', leg=1.0, extras=[]),
    'swaddle': dict(top='pj', sleeve=1.0, bottom='pj', leg=1.0, extras=['swaddle']),
    'shorts': dict(top='solid', sleeve=0.34, bottom='solid2', leg=0.42, extras=['print']),
    'skirt': dict(top='solid', sleeve=0.5, bottom='skin', leg=0.0, extras=['skirt', 'print']),
    'jacket': dict(top='solid', sleeve=0.99, bottom='jeans', leg=1.0, extras=['zip', 'turtle']),
    'trousers_sweater': dict(top='knit', sleeve=0.97, bottom='trousers', leg=1.0, extras=['white_collar']),
    'puffer': dict(top='puffer', sleeve=0.99, bottom='jeans', leg=1.0, extras=['zip', 'turtle', 'puffer']),   # Dec 4 winter coat
}


def _outfit_mats(name, outfit, colors, dims):
    c = dict(top='#2f6fb0', top2='#f3e6c8', bottom='#3d5578', accent='#e9e2d0', shoe='#5b3b28', sole='#f2ede4')
    c.update(colors or {})
    o = OUTFITS[outfit]
    tops = {
        'tartan': lambda: MT.tartan(c.get('tartan_base', '#1f4a2c'), dims, name + '_top'),
        'solid': lambda: MT.solid(c['top'], FAB_R, FAB_SHEEN),
        'knit': lambda: MT.solid(c['top'], FAB_R, FAB_SHEEN),
        'puffer': lambda: MT.solid(c['top'], 0.42, FAB_SHEEN),    # satin-soft like the reels (0.88 = chalk/clay)
        'pj': lambda: MT.stripes(c.get('pj1', '#f4f0e6'), c.get('pj2', '#8fb3d9'), dims, 14.0, 'Z', 0.45, name + '_pj'),
        'dress': lambda: MT.gingham('#ffffff', c['top'], dims, 12.0, name + '_dress') if c.get('dress_pattern', 'gingham') == 'gingham' else MT.solid(c['top']),
    }
    bottoms = {
        'jeans': lambda: MT.denim(c['bottom'], dims, name + '_jeans'),
        'denim': lambda: MT.denim(c['bottom'], dims, name + '_denim'),
        'trousers': lambda: MT.solid(c['bottom'], FAB_R + 0.05, FAB_SHEEN),
        'solid2': lambda: MT.solid(c['bottom'], FAB_R + 0.05, FAB_SHEEN),
        'pj': lambda: MT.stripes(c.get('pj1', '#f4f0e6'), c.get('pj2', '#8fb3d9'), dims, 14.0, 'Z', 0.45, name + '_pjb'),
        'skin': lambda: None,
    }
    return c, tops[o['top']](), bottoms[o['bottom']]()


def _bisect(body, co, no, sel):
    bm = bmesh.new(); bm.from_mesh(body.data)
    vs = {v for v in bm.verts if sel(v.co)}
    if vs:
        edges = [e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs]
        faces = [f for f in bm.faces if all(v in vs for v in f.verts)]
        bmesh.ops.bisect_plane(bm, geom=list(vs) + edges + faces, plane_co=co, plane_no=no)
    bm.to_mesh(body.data); bm.free()


def _cuts(body, kind, J, o):
    """cut edge loops exactly on the clothing seams so material borders are straight lines"""
    (hip, torso, sh, up, fore, head_r, neck, chest, waist, pelvis, ar, lr, hx, hs, fs) = KINDS[kind]
    waist_z = hip + torso * 0.03
    cw = chest[0] * 1.2
    _bisect(body, (0, 0, waist_z), (0, 0, 1), lambda c: abs(c.x) < cw and hip - 0.12 < c.z < waist_z + 0.12)
    _bisect(body, (0, 0, J['N'].z - 0.005), (0, 0, 1), lambda c: abs(c.x) < cw and c.z > J['T'].z - 0.02)
    if o['leg'] <= 0.0:
        _bisect(body, (0, 0, hip - 0.02), (0, 0, 1), lambda c: abs(c.x) < cw and c.z < waist_z)
    elif o['leg'] < 1.0:
        z = hip - o['leg'] * (hip - J['Al'].z)
        _bisect(body, (0, 0, z), (0, 0, 1), lambda c: abs(c.x) < cw and c.z < hip)
    if 0.0 < o['sleeve'] < 1.0:
        L = o['sleeve'] * (up + fore)
        for s, sx in (('l', 1), ('r', -1)):
            S, E, W = J['S' + s], J['E' + s], J['Wr' + s]
            if L <= up:
                co = S + (E - S) * (L / up); no = (E - S).normalized()
            else:
                co = E + (W - E) * ((L - up) / fore); no = (W - E).normalized()
            _bisect(body, co, no, lambda c, sx=sx: c.x * sx > sh * 0.8)
    ex = o['extras']
    if 'cardigan' in ex:
        for sx in (-1, 1):
            _bisect(body, (sx * chest[0] * 0.13, 0, 0), (1, 0, 0), lambda c: c.y < 0 and waist_z - 0.02 < c.z < J['N'].z and abs(c.x) < cw)
    if 'pocket' in ex:
        for z in (waist_z + 0.01, waist_z + torso * 0.26):
            _bisect(body, (0, 0, z), (0, 0, 1), lambda c: c.y < 0 and abs(c.x) < cw and waist_z - 0.02 < c.z < J['C'].z)
        for sx in (-1, 1):
            _bisect(body, (sx * chest[0] * 0.55, 0, 0), (1, 0, 0), lambda c: c.y < 0 and waist_z - 0.02 < c.z < J['C'].z and abs(c.x) < cw)
    if 'bib' in ex:
        _bisect(body, (0, 0, J['T'].z - 0.01), (0, 0, 1), lambda c: c.y < 0 and abs(c.x) < cw)
        for sx in (-1, 1):
            _bisect(body, (sx * chest[0] * 0.6, 0, 0), (1, 0, 0), lambda c: c.y < 0 and waist_z - 0.02 < c.z < J['T'].z and abs(c.x) < cw)


# ------------------------------------------------------------------ build
def build_person(name='dad', kind='man', hair='short', outfit='tartan_shirt', skin='#d48850', colors=None,
                 hair_col='#3b2a20', beard=None, stubble=False, freckles=False, wrinkles=False, expr='soft',
                 loc=(0, 0, 0), yaw_deg=0.0, coll=None, glasses=False, wear=()):
    sc = bpy.context.scene
    J = joints(kind)
    (hip, torso, sh, up, fore, head_r, neck, chest, waist, pelvis, ar, lr, hx, hs, fs) = KINDS[kind]
    arm = _armature(name, kind, J)
    body = _body_mesh(name + '_body', kind, J)
    _cuts(body, kind, J, OUTFITS[outfit])
    heat = _heat_weights(body, arm)                       # free, smooth joints (user Dec 4: joints looked stiff)
    dom, T, Pv = _weights(body, arm, write=not heat)
    if heat:
        am = next(m for m in body.modifiers if m.type == 'ARMATURE')
    else:
        am = body.modifiers.new('rig', 'ARMATURE'); am.object = arm
        body.parent = arm
    _twist_split(body, arm)                               # Dec 6: twist bones take their share (garments copy these)
    am.use_deform_preserve_volume = True                  # joints keep their thickness when they bend
    print('SKIN', 'heat' if heat else 'distance')
    dims = tuple(body.dimensions)
    o = OUTFITS[outfit]
    c, mtop, mbot = _outfit_mats(name, outfit, colors, dims)
    mskin = MT.solid(skin, SKIN_R)
    maccent = MT.solid(c['accent'], 0.85, 0.2)
    me = body.data
    for m in (mskin, mtop, mbot or mskin, maccent):
        me.materials.append(m)
    # ---- per-FACE slot (clean straight seams): 0 skin, 1 top, 2 bottom, 3 accent
    waist_z = hip + torso * 0.03
    npoly = len(me.polygons)
    cen = np.zeros((npoly, 3)); me.polygons.foreach_get('center', cen.ravel())
    fdom = []
    for p in me.polygons:
        vs = [dom[i] for i in p.vertices]; fdom.append(max(set(vs), key=vs.count))
    X, Y, Z = cen[:, 0], cen[:, 1], cen[:, 2]
    slot = np.zeros(npoly, int)

    def arm_t(c, s):
        Sv, Ev, Wv = J['S' + s], J['E' + s], J['Wr' + s]
        c = Vector(c)
        d1, t1 = _seg_dist(np.array([c[:]]), np.array(Sv[:]), np.array(Ev[:]))
        d2, t2 = _seg_dist(np.array([c[:]]), np.array(Ev[:]), np.array(Wv[:]))
        return (t1[0] * up) / (up + fore) if d1[0] < d2[0] else (up + t2[0] * fore) / (up + fore)
    ankle_z = J['Al'].z
    for i, bn in enumerate(fdom):
        if bn.startswith(('upperarm', 'lowerarm', 'hand')):
            slot[i] = 1 if arm_t(cen[i], bn[-1]) <= o['sleeve'] else 0
        elif Z[i] >= J['N'].z + 0.012:
            slot[i] = 0                                   # neck above the collar line is skin (clean neckline; raised for the thicker Dec 6 necks)
        elif bn in ('neck_01', 'Head'):
            slot[i] = 1
        elif Z[i] >= waist_z:
            slot[i] = 1
        else:
            tt = (hip - Z[i]) / (hip - ankle_z)
            slot[i] = (2 if mbot is not None else 1) if tt <= o['leg'] else 0
            if mbot is None and Z[i] >= hip - 0.02:
                slot[i] = 1
    ex = o['extras']
    torso_f = np.array([not b.startswith(('upperarm', 'lowerarm', 'hand')) for b in fdom])
    if 'bib' in ex:
        bib = (Y < 0.0) & (Z > waist_z) & (Z < J['T'].z - 0.01) & (np.abs(X) < chest[0] * 0.6)
        strap = (Z >= waist_z) & (np.abs(np.abs(X) - chest[0] * 0.45) < chest[0] * 0.11) & (Z < J['T'].z + 0.04)
        slot[(bib | strap) & torso_f] = 2
    if 'pocket' in ex:
        slot[(Y < -0.02) & (Z > waist_z + 0.01) & (Z < waist_z + torso * 0.26) & (np.abs(X) < chest[0] * 0.55) & torso_f] = 3
    if 'cardigan' in ex:
        slot[(Y < 0.0) & (Z > waist_z) & (Z < J['N'].z - 0.01) & (np.abs(X) < chest[0] * 0.13) & torso_f] = 3
    me.polygons.foreach_set('material_index', slot.astype(np.int32))
    # ---- REAL GARMENTS (Dec 4, user: painted-on clothes looked like body paint): the top and the trousers are
    # separate loose shells cut from the body, pushed out, with thickness -> visible hems, cuffs, collar edge.
    sc_ = torso / 0.52
    TOP_OFF = {'knit': 0.011, 'puffer': 0.024}.get(o['top'], 0.008) * sc_     # puffer: big puffy shell
    BOT_OFF = 0.009 * sc_
    per_garments = []
    for sid, off, nm in ((1, TOP_OFF, '_top'), (2, BOT_OFF, '_bottom'), (3, TOP_OFF, '_accent')):
        if not any(int(x) == sid for x in slot):
            continue
        g = body.copy(); g.data = body.data.copy(); g.name = name + nm
        _link(g, coll)
        bm = bmesh.new(); bm.from_mesh(g.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != sid], context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bm.normal_update()
        zmin = min(v.co.z for v in bm.verts) if bm.verts else 0
        for v in bm.verts:
            k = off
            for s_ in ('l', 'r'):
                dS = (v.co - J['S' + s_]).length
                if dS < 0.09 * sc_ + 0.03:
                    k += off * 0.35 * (1 - dS / (0.09 * sc_ + 0.03))     # slight shoulder cap
            if sid == 1 and v.co.z < zmin + 0.05 * sc_:
                k += off * 0.25                                         # hem sits just over the hips
            if sid == 2 and v.co.z < 0.2 * sc_:
                k += off * 0.25                                         # trouser hem
            v.co = v.co + v.normal * k
        bm.to_mesh(g.data); bm.free()
        for p in g.data.polygons:
            p.use_smooth = True
        g['smooth_cloth'] = True                                        # reel clothes are smooth (Dec 4 edge study)
        try:
            g.data.set_sharp_from_angle(angle=math.radians(14))         # Dec 4 low-poly facets; crisp hems / cuffs / collar edge, no soft clay rims
        except Exception:
            pass
        so = g.modifiers.new('cloth', 'SOLIDIFY'); so.thickness = 0.004 * sc_; so.offset = -1.0; so.use_rim = True; so.use_even_offset = True; so.use_quality_normals = True
        g.modifiers.move(len(g.modifiers) - 1, 0)
        g.parent = arm
        per_garments.append(g)
    Pv = np.array([v.co[:] for v in me.vertices])
    X, Y, Z = Pv[:, 0], Pv[:, 1], Pv[:, 2]          # vertex coords again (used for button / print placement)
    from mathutils.bvhtree import BVHTree
    _bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p_.vertices) for p_ in me.polygons])

    def _front_y(x0, z0):          # front surface y of the (low-poly) body at (x0, z0): ray cast, not vertex search
        hit = _bvh.ray_cast(Vector((x0, -2.0, z0)), Vector((0, 1, 0)))
        return hit[0].y if hit[0] is not None else -chest[1]

    per = Person(); per.name = name; per.kind = kind; per.arm = arm; per.body = body; per.J = J
    per.head_r = head_r; per.parts = []

    def part(ob, bone, Mw):
        _link(ob, coll); bone_child(ob, arm, bone, Mw); per.parts.append(ob); return ob

    # ---- head + painted face
    # Egg head: a UNIT sphere (lon/lat UVs, slightly narrower jaw, flatter face) scaled by the head semi-axes,
    # so hair / ears / glasses are built in unit space and follow the egg shape.
    ha, hb, hc = head_dims(kind)
    centre = J['NT'] + Vector((0, -0.006, hc * 0.6))
    base = F.paint_base(skin, beard=beard if stubble else None, stubble=stubble, freckles=freckles, wrinkles=wrinkles)   # real beard is modelled below
    fmat, per.face = F.face_material(name + '_face', base)
    F.set_expr(per.face, expr)
    hm = HR.sphere_uv_mesh(name + '_head', 1.0, 12, 8)     # LOW-POLY: rough faceted outline like tinyplanetlab
    HR.shape_mesh(hm, face=False)
    for p_ in hm.polygons:
        p_.use_smooth = True
    hm.materials.append(fmat)
    head = part(bpy.data.objects.new(name + '_head', hm), 'Head', Matrix.Translation(centre) @ Matrix.Diagonal((ha, hb, hc, 1.0)))
    per.head = head
    ear_me = HR.sphere_uv_mesh(name + '_ear', 1.0, 10, 6); ear_me.materials.append(mskin)
    for p_ in ear_me.polygons:
        p_.use_smooth = True
    for sx in (-1, 1):
        e = _link(bpy.data.objects.new(name + '_ear', ear_me), coll); e.parent = head
        e.location = (sx * 1.07, 0.06, -0.08); e.scale = (0.09, 0.2, 0.25)    # ears poke out through the hair (reels)
        per.parts.append(e)
    # tiny modelled button nose (Dec 6, Liyams): small soft bump between eyes (lat -2) and mouth (lat -31)
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([v.co for v in hm.vertices], [list(p_.vertices) for p_ in hm.polygons])
    nl = math.radians(NOSE_LAT)
    hit = bvh.ray_cast(Vector((0, -3.0, math.sin(nl))), Vector((0, 1, 0)))[0] or Vector((0, -0.95, math.sin(nl)))
    style = c.get('nose', NOSE_DEFAULT)
    sz = NOSE_STYLES.get(style, NOSE_STYLES['button'])
    if style != 'none':
        nose_me = HR.sphere_uv_mesh(name + '_nose', 1.0, 10, 7); nose_me.materials.append(mskin)
        if style == 'drop':                                   # little teardrop: narrow at the bridge, round at the tip
            for v in nose_me.vertices:
                k = 1.0 - 0.45 * max(0.0, v.co.z)
                v.co.x *= k; v.co.y *= k
        for p_ in nose_me.polygons:
            p_.use_smooth = True
        nz = _link(bpy.data.objects.new(name + '_nose', nose_me), coll); nz.parent = head
        nz.location = hit + Vector((0, sz[1] * 0.45, 0)); nz.scale = sz
        per.parts.append(nz)
    if hair:
        for h in HR.build(hair, name, 1.0, hair_col, c):
            _link(h, coll); h.parent = head; per.parts.append(h)
    if beard and not stubble:
        for bd in HR.beard(name + '_beard', (hair_col if beard in (True, 'hair') else beard), c.get('beard_style', 'full')):
            _link(bd, coll); bd.parent = head; per.parts.append(bd)
    if False and glasses:   # moved to wear.py (round frames + bridge + arms)
        gm = MT.solid('#3a2b22', 0.4)
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.012, major_segments=24, minor_segments=6)
            g = bpy.context.active_object; g.data.materials.append(gm)
            for coll_ in list(g.users_collection):
                coll_.objects.unlink(g)
            _link(g, coll); g.parent = head
            g.location = (sx * 0.3, -0.97, 0.0); g.rotation_euler = (math.pi / 2, 0, 0)
            per.parts.append(g)
    # ---- hands: palm + chunky finger segments (rigid on finger bones)
    for s in ('l', 'r'):
        d, t, p = _hand_frame(J, s)
        pl = 0.075 * hs
        pm = _rbox_mesh(name + '_palm', 0.074 * hs, pl * 1.1, 0.034 * hs)
        bv = None
        palm = bpy.data.objects.new(name + '_palm_' + s, pm); pm.materials.append(mskin)
        bv = palm.modifiers.new('r', 'BEVEL'); bv.width = 0.01 * hs; bv.segments = 1
        part(palm, 'hand_' + s, basis(t, d, p, J['Wr' + s] + d * pl * 0.5))
        for f, off, (l1, l2) in FINGERS:
            for j, (L, bn) in enumerate(((l1, f'{f}_01_{s}'), (l2, f'{f}_02_{s}'))):
                b = arm.data.bones[bn]
                r = 0.0128 * FING_K * hs * (0.9 if f == 'pinky' else 1.0)       # thick separate fingers (reel hands)
                fm = capsule_mesh(name + '_fing', r, L * hs + r * 0.9, seg=6, rings=4); fm.materials.append(mskin)
                part(bpy.data.objects.new(f'{name}_{bn}', fm), bn, basis(t, d, p, b.head_local - d * r * 0.45) @ Matrix.Diagonal((1.08, 1.0, 0.8, 1.0)))
        for bn, L in (('thumb_01_' + s, 0.03 * FING_K), ('thumb_02_' + s, 0.026 * FING_K)):
            b = arm.data.bones[bn]; td = (b.tail_local - b.head_local).normalized()
            tx = td.cross(p).normalized(); tz = tx.cross(td).normalized()
            r = 0.015 * FING_K * hs
            fm = capsule_mesh(name + '_thumb', r, L * hs + r * 0.9, seg=6, rings=4); fm.materials.append(mskin)
            part(bpy.data.objects.new(f'{name}_{bn}', fm), bn, basis(tx, td, tz, b.head_local - td * r * 0.45))
        # cuff (sleeve end) hides the wrist seam on long sleeves
        if False:   # cuffs read as bracelets (Dec 3 check) - disabled
            frac = min(o['sleeve'], 1.0)
            if frac > 0.9:
                at = J['Wr' + s] + (J['E' + s] - J['Wr' + s]).normalized() * ar[2] * 0.6
                bn = 'lowerarm_' + s
            else:
                at = J['S' + s] + (J['Wr' + s] - J['S' + s]) * frac
                bn = 'lowerarm_' + s if frac > up / (up + fore) else 'upperarm_' + s
            ax = (J['Wr' + s] - J['E' + s]).normalized()
            bpy.ops.mesh.primitive_torus_add(major_radius=ar[2] * (1.08 if frac > 0.9 else 1.25), minor_radius=ar[2] * 0.22, major_segments=24, minor_segments=8)
            cu = bpy.context.active_object
            for coll_ in list(cu.users_collection):
                coll_.objects.unlink(cu)
            cu.data.materials.append(mtop)
            for pp in cu.data.polygons:
                pp.use_smooth = True
            zz = ax; xx = zz.orthogonal().normalized(); yy = zz.cross(xx)
            part(cu, bn, basis(xx, yy, zz, at))
    # ---- shoes (rigid on the foot): colors['shoes'] = sneaker | kid | dark | slippers | socks | booties
    stype = c.get('shoes', 'booties' if kind == 'baby' else ('kid' if kind in ('kid', 'toddler') else 'sneaker'))
    if stype == 'dark':
        c['shoe'], c['sole'] = c.get('shoe_dark', '#2b2522'), '#1d1815'
    elif stype == 'slippers':
        c['shoe'], c['sole'] = c.get('slipper', '#9b6f8f'), '#e9dccb'
    shoe_m = MT.solid(c['shoe'], FAB_R, FAB_SHEEN * 0.5); sole_m = MT.solid(c['sole'], 0.7)
    for s in ('l', 'r'):
        A = J['A' + s]; Ln = 0.2 * fs
        if stype in ('socks', 'booties') or kind == 'baby':
            sm = _shoe_mesh(name + '_sock', 0.09 * fs, Ln * 1.0, 0.07 * fs); sm.materials.append(MT.solid(c.get('sock', '#f4efe6'), 0.9))   # sock/bootie shaped like a foot, not a ball
            so_ = bpy.data.objects.new(name + '_sock_' + s, sm); bb_ = so_.modifiers.new('r', 'BEVEL'); bb_.width = 0.02 * fs; bb_.segments = 3
            part(so_, 'foot_' + s, Matrix.Translation(Vector((A.x, A.y - Ln * 0.3, 0.035 * fs))))
            continue
        hh = {'slippers': 0.05, 'dark': 0.07}.get(stype, 0.08)          # Dec 4: taller, rounder (slabs read as clay)
        sm = _shoe_mesh(name + '_shoe', 0.098 * fs, Ln * 1.12, hh * fs); sm.materials.append(shoe_m)   # low sneaker, not a clay blob
        sh_ob = bpy.data.objects.new(name + '_shoe_' + s, sm)
        ssd = sh_ob.modifiers.new('r', 'BEVEL'); ssd.width = 0.034 * fs; ssd.segments = 4; ssd.limit_method = 'NONE'
        part(sh_ob, 'foot_' + s, Matrix.Translation(Vector((A.x, A.y - Ln * 0.33, (0.022 + hh * 0.5) * fs))))
        so = _rbox_mesh(name + '_sole', 0.11 * fs, Ln * 1.08, 0.022 * fs); so.materials.append(sole_m)
        so_ob = bpy.data.objects.new(name + '_sole_' + s, so)
        bvl = so_ob.modifiers.new('b', 'BEVEL'); bvl.width = 0.008 * fs; bvl.segments = 2
        part(so_ob, 'foot_' + s, Matrix.Translation(Vector((A.x, A.y - Ln * 0.27, 0.012 * fs))))
    # ---- clothing extras
    def ring(R, r, mat_, bone, at, axis=Vector((0, 0, 1)), sy=1.0, h=None):
        bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=32, minor_segments=8)
        ob = bpy.context.active_object
        for coll_ in list(ob.users_collection):
            coll_.objects.unlink(ob)
        ob.data.materials.append(mat_)
        for pp in ob.data.polygons:
            pp.use_smooth = True
        zz = axis.normalized(); xx = Vector((1, 0, 0)); yy = zz.cross(xx)
        M = basis(xx, yy, zz, at) @ Matrix.Diagonal((1, sy, 1 if h is None else h, 1))
        return part(ob, bone, M)
    if 'collar' in ex:
        ring(nr_ := max(ar[0] * 0.78 * 1.25, KINDS[kind][5] * NECK_K * 1.2), ar[0] * 0.3, mtop, 'spine_03', J['N'] + Vector((0, -0.006, -0.005)), sy=0.95, h=1.4)
    if 'zip' in ex:   # outdoor jacket: zip line + pocket flaps
        zm = MT.solid('#d8d2c6', 0.6)
        nseg = 8; hseg = (J['N'].z - waist_z - 0.02) / nseg      # short pieces that follow the curved front (thick bodies)
        for k_ in range(nseg):
            zc = waist_z + hseg * (k_ + 0.5)
            zb = bpy.data.objects.new(name + '_zip', _rbox_mesh(name + '_zip', 0.008, 0.006, hseg * 1.04)); zb.data.materials.append(zm)
            part(zb, 'spine_02' if zc < J['C'].z else 'spine_03', Matrix.Translation(Vector((0, _front_y(0.0, zc) - TOP_OFF - 0.004, zc))))
    if c.get('backpack'):   # school bag on the back, straps over the shoulders
        bm_ = MT.solid(c.get('bag', '#2a4fa8'), 0.8)
        bag = bpy.data.objects.new(name + '_backpack', _rbox_mesh(name + '_bag', chest[0] * 2.1, chest[1] * 1.3, torso * 0.62)); bag.data.materials.append(bm_)
        bv_ = bag.modifiers.new('b', 'BEVEL'); bv_.width = 0.02; bv_.segments = 2
        part(bag, 'spine_02', Matrix.Translation(Vector((0, chest[1] + TOP_OFF + chest[1] * 0.65, J['C'].z - torso * 0.08))))
        for sx in (-1, 1):
            st_ = bpy.data.objects.new(name + '_strap', _rbox_mesh(name + '_strap', 0.03, 0.012, torso * 0.5)); st_.data.materials.append(bm_)
            part(st_, 'spine_03', Matrix.Translation(Vector((sx * chest[0] * 0.55, -chest[1] - TOP_OFF - 0.008, J['C'].z))))
    if 'white_collar' in ex:   # white shirt collar under the sweater (backpack / watermelon frames)
        nrad = KINDS[kind][5] * NECK_K
        ring(nrad * 1.25 + TOP_OFF, nrad * 0.45, MT.solid(c.get('collar', '#f2ede2'), 0.85), 'spine_03', J['N'] + Vector((0, -0.004, 0.006)), h=1.7)
    if 'crew' in ex:
        ring(max(ar[0] * 0.78 * 1.18, KINDS[kind][5] * NECK_K * 1.15), ar[0] * 0.17, mtop, 'spine_03', J['N'] + Vector((0, -0.004, -0.004)))
    if 'turtle' in ex:
        cm = capsule_mesh(name + '_turtle', max(ar[0] * 0.78 * 1.3, KINDS[kind][5] * NECK_K * 1.4), neck + 0.05); cm.materials.append(mtop)
        tn = bpy.data.objects.new(name + '_turtle', cm)
        part(tn, 'neck_01', basis(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), J['N'] - Vector((0, 0, 0.055))))
    if 'cardigan' in ex:
        bm_ = MT.solid('#d9c9a3', 0.5)
        for k in range(4):
            z = waist_z + 0.03 + k * (J['T'].z - waist_z - 0.06) / 3
            sel = (np.abs(Z - z) < 0.012) & (np.abs(X - chest[0] * 0.16) < 0.012) & (Y < 0)
            yy = _front_y(chest[0] * 0.16, z)
            bt = bpy.data.objects.new(name + '_button', HR.sphere_uv_mesh(name + '_btn', 0.009 * hs / 0.9, 12, 6))
            bt.data.materials.append(bm_); bt.scale = (1, 0.5, 1)
            part(bt, 'spine_02' if z < J['C'].z else 'spine_03', Matrix.Translation(Vector((chest[0] * 0.16, yy - TOP_OFF - 0.008, z))) @ Matrix.Diagonal((1, 0.5, 1, 1)))
    if c.get('band') and o['sleeve'] > 0.9:   # Dec 4 reel study: contrast rib bands at hem + cuffs (boy's light-blue sweater)
        bmat = MT.solid(c['band'], FAB_R, FAB_SHEEN)
        ring((waist[0] + waist[1]) * 0.5 + TOP_OFF * 1.6, 0.012 * sc_, bmat, 'spine_01', Vector((0, 0, waist_z + 0.012)), sy=waist[1] / waist[0], h=1.6)
        for s_ in ('l', 'r'):
            ax_ = (J['Wr' + s_] - J['E' + s_]).normalized()
            ring(ar[2] * 1.02 + TOP_OFF * 1.4, 0.009 * sc_, bmat, 'lowerarm_twist_01_' + s_, J['Wr' + s_] - ax_ * 0.022, axis=ax_, h=1.8)
    if c.get('belt'):   # contrast waistband (mom's red band in the 'text you back' reel)
        ring((waist[0] + waist[1]) * 0.5 + TOP_OFF * 2.2, 0.016 * sc_, MT.solid(c['belt'], FAB_R, FAB_SHEEN), 'spine_01', Vector((0, 0, waist_z + 0.01)), sy=waist[1] / waist[0], h=1.3)
    if 'cardigan' in ex:   # button placket: darker strip down the front
        pm_ = MT.solid(c.get('placket', c['top']), FAB_R - 0.05, FAB_SHEEN)
        nseg = 7; hseg = (J['T'].z - waist_z) / nseg          # thick bodies (Dec 4): short pieces that follow the curved front
        for k_ in range(nseg):
            zc = waist_z + hseg * (k_ + 0.5)
            sel = (np.abs(X - chest[0] * 0.16) < 0.015) & (Y < 0) & (np.abs(Z - zc) < hseg * 0.6)
            yy = _front_y(chest[0] * 0.16, zc)
            pk = bpy.data.objects.new(name + '_placket', _rbox_mesh(name + '_placket', 0.028 * sc_, 0.006, hseg * 1.04))
            pk.data.materials.append(pm_)
            part(pk, 'spine_02', Matrix.Translation(Vector((chest[0] * 0.16, yy - TOP_OFF - 0.003, zc))))
    if 'hood' in ex:
        hood = ring(ar[0] * 1.55, ar[0] * 0.55, mtop, 'spine_03', J['N'] + Vector((0, 0.035, -0.01)), axis=Vector((0, -0.35, 1)), sy=0.85, h=1.0)
        sm_ = MT.solid('#f2efe8', 0.7)
        for sx in (-1, 1):
            st = capsule_mesh(name + '_string', 0.004, 0.09); st.materials.append(sm_)
            part(bpy.data.objects.new(name + '_string', st), 'spine_03', basis(Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, -1, 0)), Vector((sx * 0.03, _front_y(sx * 0.03, J['N'].z - 0.065) - TOP_OFF - 0.004, J['N'].z - 0.02))))
    if 'print' in ex and c.get('print', 'star' if o['top'] != 'knit' else 'none') != 'none':
        motif = c.get('print', 'star' if o['top'] != 'knit' else 'none')
        dec = _decal(name, motif, c)
        z = J['C'].z + 0.01
        sel = (np.abs(Z - z) < 0.015) & (np.abs(X) < 0.02) & (Y < 0)
        yy = _front_y(0.0, z)
        part(dec, 'spine_03', basis(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), Vector((0, yy - TOP_OFF - 0.008, z))) @ Matrix.Diagonal((chest[0] * 0.38, chest[0] * 0.38, 1, 1)))
    if 'skirt' in ex:
        _skirt(per, name, J, waist_z, hip, pelvis, lr, (MT.solid(c['bottom'], 0.85) if outfit == 'skirt' else mtop), coll)
    if 'swaddle' in ex:
        sw = capsule_mesh(name + '_swaddle', chest[0] * 1.35, hip + torso * 0.95); sw.materials.append(MT.stripes(c.get('pj1', '#f6f1e7'), c.get('pj2', '#e9a7a0'), None, 30.0, 'Z', 0.5, name + '_swaddle'))
        swo = bpy.data.objects.new(name + '_swaddle', sw)
        part(swo, 'spine_01', basis(Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), Vector((0, 0, 0.0))) @ Matrix.Diagonal((1, 1, 0.86, 1)))
        body.hide_render = True
        for pp in per.parts:
            if '_palm' in pp.name or '_01_' in pp.name or '_02_' in pp.name or '_sock' in pp.name:
                pp.hide_render = True
    if 'puffer' in ex or wear or glasses:
        import wear as WR
        ctx = dict(locals()); ctx.update(ARM_K=ARM_K, _link=_link)
        if 'puffer' in ex:
            WR.puffer(per, ctx, mtop)
        WR.add(per, list(wear) + (['glasses'] if glasses else []), c, ctx)
    # ---- place in the world
    arm.location = loc; arm.rotation_euler = (0, 0, math.radians(yaw_deg))
    if coll is not None:
        for ob in (arm, body):
            for cc in list(ob.users_collection):
                cc.objects.unlink(ob)
            coll.objects.link(ob)
    bpy.context.view_layer.update()
    return per


def _decal(name, motif, c):
    n = 256
    v, u = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    rgba = np.zeros((n, n, 4))
    col = np.array(MT.hexc(c.get('print_col', '#f4c542')))
    if motif == 'star':
        ang = np.arctan2(v, u); rr = np.sqrt(u * u + v * v)
        k = 0.5 + 0.5 * np.cos(5 * (ang - math.pi / 2))
        edge = 0.42 + 0.5 * k ** 3
        a = np.clip((edge - rr) * 30, 0, 1)
    elif motif == 'planet':
        rr = np.sqrt(u * u + v * v); a = np.clip((0.55 - rr) * 30, 0, 1)
        ringv = np.abs((v + 0.35 * u) * 3.2) < 0.18
        ringm = ringv & (np.abs(u) < 0.95) & ~((rr < 0.55) & (v + 0.35 * u > 0))
        a = np.maximum(a, ringm * 1.0)
        rgba[..., :3] = col
        rgba[ringm, :3] = MT.hexc(c.get('print_col2', '#f2efe8'))
    else:   # heart
        x, y = u * 1.2, v * 1.2 + 0.25
        a = np.clip(((x * x + y * y - 0.5) ** 3 - x * x * y ** 3 < 0) * 1.0, 0, 1)
    if motif != 'planet':
        rgba[..., :3] = col
    rgba[..., 3] = a
    m = MT.image_mat(name + '_print', rgba, n, n, 0.8)
    try:
        m.blend_method = 'HASHED'
    except Exception:
        pass
    me = bpy.data.meshes.new(name + '_decal'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new(); [setattr(uvl.data[i], 'uv', uvv) for i, uvv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
    me.materials.append(m)
    return bpy.data.objects.new(name + '_print', me)


def _skirt(per, name, J, waist_z, hip, pelvis, lr, mat_, coll):
    """flared skirt, skinned to pelvis + thighs so it follows the legs"""
    me = bpy.data.meshes.new(name + '_skirt'); bm = bmesh.new()
    top_z, bot_z = waist_z + 0.01, J['Kl'].z - 0.02
    r0 = (pelvis[0] * 1.03, pelvis[1] * 1.08); r1 = (pelvis[0] * 1.55, pelvis[1] * 1.6)
    rings = 6; seg = 32; vs = []
    for i in range(rings + 1):
        t = i / rings; z = top_z + (bot_z - top_z) * t
        rx = r0[0] + (r1[0] - r0[0]) * t ** 0.8; ry = r0[1] + (r1[1] - r0[1]) * t ** 0.8
        vs.append([bm.verts.new((rx * math.cos(a), ry * math.sin(a), z)) for a in [2 * math.pi * k / seg for k in range(seg)]])
    for i in range(rings):
        for k in range(seg):
            bm.faces.new((vs[i][k], vs[i][(k + 1) % seg], vs[i + 1][(k + 1) % seg], vs[i + 1][k]))
    bm.to_mesh(me); bm.free()
    me.materials.append(mat_)
    for p in me.polygons:
        p.use_smooth = True
    ob = _link(bpy.data.objects.new(name + '_skirt', me), coll)
    so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.008; so.offset = 1
    gp = ob.vertex_groups.new(name='pelvis'); gl = ob.vertex_groups.new(name='thigh_l'); gr = ob.vertex_groups.new(name='thigh_r')
    for v in me.vertices:
        t = (top_z - v.co.z) / (top_z - bot_z)
        wl = t * 0.75 * (0.5 + 0.5 * max(-1, min(1, v.co.x / (r1[0] * 0.6))))
        wr = t * 0.75 * (0.5 - 0.5 * max(-1, min(1, v.co.x / (r1[0] * 0.6))))
        gp.add([v.index], 1 - wl - wr, 'REPLACE'); gl.add([v.index], wl, 'REPLACE'); gr.add([v.index], wr, 'REPLACE')
    am = ob.modifiers.new('rig', 'ARMATURE'); am.object = per.arm
    ob.parent = per.arm
    per.parts.append(ob)
