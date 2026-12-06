"""Hair styles as smooth caps + simple solids, in HEAD-LOCAL space (head sphere radius r, front = -Y, back = +Y).
build(style, name, r, colour, colors) -> list of (unlinked) objects to parent to the head.
Styles: short, buzz, receding, bowl, bob, bun, pigtails, ponytail, curly, long, bald_fringe, baby"""
import math, random
import bpy, bmesh
from mathutils import Vector
import mats as MT

STYLES = ('short', 'buzz', 'receding', 'bowl', 'bob', 'bun', 'pigtails', 'ponytail', 'curly', 'long', 'bald_fringe', 'baby',
          'side_swept', 'spiky', 'perm', 'braids', 'afro', 'afro_puffs')


def sphere_uv_mesh(name, r, seg=64, rings=32, keep=None, thr=None):
    """UV sphere whose UVs are lon/lat around the -Y (front) axis.
    keep(lon,lat)->bool deletes verts (stair-step edge); thr(lon)->lat cuts on a SMOOTH line (hairlines)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    if thr:
        def ll(co):
            return math.degrees(math.atan2(co.x, -co.y)), math.degrees(math.asin(max(-1, min(1, co.z / r))))
        below = {v: ll(v.co)[1] < thr(ll(v.co)[0]) for v in bm.verts}
        dead = []
        for v in bm.verts:
            if not below[v]:
                continue
            if any(not below[o] for f in v.link_faces for o in f.verts):
                lo = ll(v.co)[0]; la = math.radians(thr(lo)); L = math.radians(lo)
                v.co = Vector((math.sin(L) * math.cos(la), -math.cos(L) * math.cos(la), math.sin(la))) * r
            else:
                dead.append(v)
        bmesh.ops.delete(bm, geom=dead, context='VERTS')
        bmesh.ops.dissolve_degenerate(bm, dist=r * 0.004, edges=bm.edges)
    if keep:
        dead = [v for v in bm.verts if not keep(math.degrees(math.atan2(v.co.x, -v.co.y)),
                                                math.degrees(math.asin(max(-1, min(1, v.co.z / r)))))]
        bmesh.ops.delete(bm, geom=dead, context='VERTS')
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        lons = [math.atan2(l.vert.co.x, -l.vert.co.y) for l in f.loops]
        wrap = max(lons) - min(lons) > math.pi
        for l, lo in zip(f.loops, lons):
            if wrap and lo < 0:
                lo += 2 * math.pi
            la = math.asin(max(-1, min(1, l.vert.co.z / max(l.vert.co.length, 1e-9))))
            l[uvl].uv = (0.5 + lo / (2 * math.pi), 0.5 + la / math.pi)
        f.smooth = True
    bm.to_mesh(me); bm.free()
    return me


def _thr(pts):
    def thr(lo):
        a = abs(lo)
        for (a0, t0), (a1, t1) in zip(pts, pts[1:]):
            if a <= a1:
                u = (a - a0) / (a1 - a0); u = u * u * (3 - 2 * u)      # smooth between control points
                return t0 + (t1 - t0) * u
        return pts[-1][1]
    return thr


def _line(pts):
    t = _thr(pts)
    return lambda lo, la: la >= t(lo)


EDGE = '#f1e4cc'   # thin light edge around the hair, like the reels (Dec 4 edge study)


def outline_mat():
    if 'hair_outline' in bpy.data.materials:
        return bpy.data.materials['hair_outline']
    m = bpy.data.materials.new('hair_outline'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeBsdfDiffuse'); em.inputs['Color'].default_value = (*MT.lin(EDGE), 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])   # near side see-through, far side = outline
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m


def hair_mat(colour):
    """smooth hair with a soft gloss highlight (reels) - no streak lines, not matte clay"""
    key = 'hair_' + colour.lstrip('#')
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    bb = m.node_tree.nodes['Principled BSDF']
    bb.inputs['Base Color'].default_value = (*MT.lin(colour), 1); bb.inputs['Roughness'].default_value = 0.85
    try:
        bb.inputs['Specular IOR Level'].default_value = 0.15     # no shine (user Dec 4)
    except Exception:
        pass
    return m


def _ob(name, me, mat, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), solid=0.0):
    ob = bpy.data.objects.new(name, me)
    if mat and not me.materials:
        me.materials.append(mat)
    ob.location = loc; ob.scale = scale; ob.rotation_euler = rot
    if solid:
        s = ob.modifiers.new('thick', 'SOLIDIFY'); s.thickness = solid; s.offset = 1.0
        s.use_rim = True                                              # rim in the hair colour (no white outline)
    return ob


def cap(name, r, pts, m, k=1.045, thick=0.03, rag=0.8, part=0, extra=None):
    base = _thr(pts)
    thr = lambda lo: base(lo) + (extra(lo) if extra else 0.0) + (rag * math.sin(math.radians(lo) * 9.0) if abs(lo) < 70 else 0.0) + (part * max(0.0, 1 - abs(lo - 22) / 22) if part else 0.0)   # ragged fringe / side part
    me = sphere_uv_mesh(name, r * k, 40, 24, thr=thr); shape_mesh(me)      # crisp clean edge
    for p in me.polygons:
        p.use_smooth = True
    return _ob(name, me, m, solid=thick * r / 0.2)


def _ball(name, r, m):
    me = sphere_uv_mesh(name, r, 10, 7); me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return me


def _tie(name, R, rr, m, loc, rot):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=rr, major_segments=24, minor_segments=8)
    ob = bpy.context.active_object
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    ob.name = name; ob.data.materials.append(m); ob.location = loc; ob.rotation_euler = rot
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


SHORT = [(0, 24), (35, 22), (70, 6), (95, -9), (130, -18), (180, -28)]


def _noise_tex(name, size, depth=1):
    t = bpy.data.textures.get(name) or bpy.data.textures.new(name, 'CLOUDS')
    t.noise_scale = size; t.noise_depth = depth
    return t


def drape(name, r, m, length=2.0, flare=1.18, face_lat=21, face_lon=60, thick=0.06, k=1.05):
    """long hair with VOLUME: a full shell from the crown that falls past the jaw to the shoulders,
    open in front of the face, getting a bit wider towards the ends"""
    keep = lambda lo, la: la > -82 and not (abs(lo) < face_lon and la < face_lat) and not (la < -32 and abs(lo) < 112)   # open under the chin: hair falls beside + behind the neck
    me = sphere_uv_mesh(name, r * k, 40, 28, keep=keep); shape_mesh(me)
    for v in me.vertices:
        x, y, z = v.co
        if z < 0:
            t = min(1.0, -z / r)
            z = z * length
            g = 1 + (flare - 1) * t
            x *= g; y = y * g + (0.06 * r * t if y > 0 else 0)
        v.co = (x, y, z)
    for p in me.polygons:
        p.use_smooth = True
    return _ob(name, me, m, solid=thick * r / 0.2)


def lumpy(name, r, pts, m, k=1.09, thick=0.05, size=0.22, strength=0.16, rag=4.0, res=(56, 32)):
    """curly / tufty hair: a thick cap whose surface is pushed in and out by a soft noise -> curl clumps"""
    base = _thr(pts)
    thr = lambda lo: base(lo) + rag * math.sin(math.radians(lo) * 14.0)
    me = sphere_uv_mesh(name, r * k, res[0], res[1], thr=thr); shape_mesh(me)
    for p in me.polygons:
        p.use_smooth = True
    ob = _ob(name, me, m, solid=thick * r / 0.2)
    d = ob.modifiers.new('curls', 'DISPLACE'); d.texture = _noise_tex(name + '_tex', size)
    d.texture_coords = 'LOCAL'; d.strength = strength * r; d.mid_level = 0.35
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return ob


def build(style, name, r, colour='#3b2a20', colors=None):
    """thin glossy shells that hug the skull with a crisp edge around the ears (tinyplanetlab hair study, Dec 4).
    bun + baby kept as approved."""
    colors = colors or {}
    m = hair_mat(colour)
    tie_m = MT.solid(colors.get('tie', '#e8b23a'), 0.45)
    n = name + '_hair'
    out = []
    EAR = [(76, 9), (100, 9), (118, -14), (180, -27)]          # hairline lifts over the ear, drops behind it
    if style == 'short':        # dad / brother: short cap, side part
        out.append(cap(n, r, [(0, 29), (40, 25), (62, 4)] + EAR, m, k=1.02, thick=0.03, rag=0.0, part=6))
    elif style == 'buzz':
        out.append(cap(n, r, [(0, 38), (40, 33), (62, 10)] + EAR, m, k=1.006, thick=0.006, rag=0.0))
    elif style == 'receding':   # grandpa: thin cap, high hairline
        out.append(cap(n, r, [(0, 36), (30, 32), (60, 12)] + EAR, m, k=1.02, thick=0.03, rag=0.0))   # grandpa: fuller white hair
    elif style == 'bowl':       # kids: bowl cut down to just over the brows, slightly ragged fringe
        out.append(cap(n, r, [(0, 21), (45, 20), (64, 3)] + EAR, m, k=1.022, thick=0.034, rag=1.6))
    elif style == 'bob':        # girl / mom: fringe + straight sides down to the jaw
        out.append(drape(n, r, m, length=1.25, flare=1.08, face_lat=21, face_lon=58, thick=0.03, k=1.025))
    elif style == 'long':       # straight hair past the shoulders, thin shell
        out.append(drape(n, r, m, length=2.15, flare=1.12, face_lat=23, face_lon=56, thick=0.03, k=1.025))
    elif style == 'bun':
        out.append(cap(n, r, [(0, 39), (60, 30), (90, 4), (130, -16), (180, -26)], m))
        out.append(_ob(n + '_bun', _ball(n + '_bun', r * 0.42, m), None, loc=(0, r * 0.5, r * 0.98)))
        out.append(_tie(n + '_tie', r * 0.2, r * 0.05, m, (0, r * 0.5, r * 0.66), (math.radians(-50), 0, 0)))
    elif style == 'pigtails':   # center-part cap + two small tufts sticking out at the back-sides, yellow ties
        out.append(cap(n, r, [(0, 25), (45, 22), (64, 3)] + EAR, m, k=1.022, thick=0.03, rag=0.0))
        for sx in (-1, 1):   # controller-reel sister: big bunches sticking out sideways-down behind the ears, yellow ties
            out.append(_tie(n + '_tie', r * 0.12, r * 0.06, tie_m, (sx * r * 0.95, r * 0.5, -r * 0.02), (0, math.radians(90), math.radians(sx * 30))))
            out.append(_ob(n + '_tail', _ball(n + '_tail', r, m), None, loc=(sx * r * 1.32, r * 0.55, -r * 0.22), scale=(0.42, 0.22, 0.26),
                           rot=(0, math.radians(sx * 32), math.radians(sx * 20))))
    elif style == 'ponytail':
        out.append(cap(n, r, [(0, 30), (40, 26), (62, 4)] + EAR, m, k=1.022, thick=0.03, rag=0.0))
        out.append(_tie(n + '_tie', r * 0.11, r * 0.05, tie_m, (0, r * 0.98, r * 0.12), (math.radians(80), 0, 0)))
        out.append(_ob(n + '_tail', _ball(n + '_tail', r, m), None, loc=(0, r * 1.25, -r * 0.35), scale=(0.24, 0.24, 0.55), rot=(math.radians(-22), 0, 0)))
    elif style == 'curly':      # tight curly cap: a shell with small soft bumps, not loose balls
        out.append(lumpy(n, r, [(0, 26), (40, 24), (62, 6)] + EAR, m, k=1.03, thick=0.024, size=0.11, strength=0.06, rag=1.5))
    elif style == 'bald_fringe':
        keep = lambda lo, la: (abs(lo) > 112 and -26 < la < 22) or (72 < abs(lo) <= 112 and 6 < la < 24)
        me_ = sphere_uv_mesh(n, r * 1.015, 64, 32, keep=keep); shape_mesh(me_)
        for p in me_.polygons:
            p.use_smooth = True
        out.append(_ob(n, me_, m, solid=0.014 * r / 0.2))
    elif style == 'side_swept':  # teen / dad: long top swept to one side, fringe dips over the left brow
        sweep = lambda lo: -17.0 * max(0.0, 1 - abs(lo + 20) / 38) + 6.0 * max(0.0, 1 - abs(lo - 32) / 26)
        out.append(cap(n, r, [(0, 28), (40, 25), (62, 4)] + EAR, m, k=1.03, thick=0.045, rag=0.0, part=0, extra=sweep))
        L_, A_ = math.radians(-18), math.radians(46)          # the swept volume over the forehead
        out.append(_ob(n + '_swoop', _ball(n + '_swoop', r, m), None,
                       loc=(math.sin(L_) * math.cos(A_) * r * 0.86, -math.cos(L_) * math.cos(A_) * r * 0.86, math.sin(A_) * r * 0.86),
                       scale=(0.62, 0.42, 0.3), rot=(math.radians(-35), math.radians(-18), math.radians(-25))))
    elif style == 'spiky':       # boy: short cap + a few low-poly tufts on top
        out.append(cap(n, r, [(0, 27), (40, 24), (62, 4)] + EAR, m, k=1.02, thick=0.03, rag=1.2))
        for i, (lo, la, ln) in enumerate(((0, 60, 0.62), (-34, 52, 0.5), (34, 52, 0.5), (-14, 76, 0.56), (18, 74, 0.55), (0, 42, 0.42), (150, 66, 0.4), (-150, 66, 0.4))):
            L, A = math.radians(lo), math.radians(la); d = Vector((math.sin(L) * math.cos(A), -math.cos(L) * math.cos(A), math.sin(A)))
            out.append(_spike(n + '_spike', r * 0.2, r * ln, m, d * r * 1.0, d))
    elif style == 'perm':        # grandma: short tight grey curls, round volume
        out.append(lumpy(n, r, [(0, 30), (40, 24), (62, 4)] + EAR, m, k=1.13, thick=0.06, size=0.1, strength=0.1, rag=1.0))
    elif style == 'braids':      # girl: centre part + two braids hanging behind the ears to the shoulders
        out.append(cap(n, r, [(0, 25), (45, 22), (64, 3)] + EAR, m, k=1.022, thick=0.03, rag=0.0))
        for sx in (-1, 1):
            for j in range(6):
                s_ = 0.2 - j * 0.015
                out.append(_ob(n + '_braid', _ball(n + '_braid', r, m), None, loc=(sx * r * (0.86 + j * 0.03), r * (0.32 + j * 0.04), -r * (0.35 + j * 0.24)),
                               scale=(s_, s_, s_ * 1.25), rot=(0, 0, math.radians(sx * 30 * (j % 2)))))
            out.append(_tie(n + '_tie', r * 0.08, r * 0.04, tie_m, (sx * r * 1.04, r * 0.55, -r * 1.68), (0, 0, 0)))
    elif style == 'afro':        # big round natural hair
        out.append(lumpy(n, r, [(0, 22), (45, 18), (70, -8)] + [(100, -10), (130, -30), (180, -40)], m, k=1.17, thick=0.07, size=0.12, strength=0.1, rag=0.6))
    elif style == 'afro_puffs':  # two puffs high on the sides (they bounce)
        out.append(cap(n, r, [(0, 26), (45, 22), (64, 3)] + EAR, m, k=1.022, thick=0.03, rag=0.0))
        for sx in (-1, 1):
            p_ = _ob(n + '_bun', _ball(n + '_bun', r, m), None, loc=(sx * r * 0.78, r * 0.15, r * 0.78), scale=(0.5, 0.5, 0.5))
            d = p_.modifiers.new('curls', 'DISPLACE'); d.texture = _noise_tex(n + '_ptex', 0.14); d.texture_coords = 'LOCAL'; d.strength = 0.12 * r; d.mid_level = 0.35
            out.append(p_)
    elif style == 'baby':
        for i, (dx, dz, s_) in enumerate(((0, 1.0, 0.9), (-0.25, 0.95, 0.7), (0.22, 0.96, 0.7))):
            out.append(_tie(n + '_wisp', r * 0.08 * s_, r * 0.018, m, (dx * r, -r * 0.1, dz * r), (math.radians(80), 0, math.radians(30 * dx))))
    return out


# ------------------------------------------------------------------ shared head shape (tinyplanetlab, Dec 3 rebuild)
def head_shape(co, face=True):
    """map a point on the UNIT sphere to the reel head: rounded box (superellipsoid), flatter face plane,
    narrower squarish jaw, fuller back of the head. face=True also adds the modelled nose + brow ridge."""
    x, y, z = co
    p = 2.15
    s = (abs(x) ** p + abs(y) ** p + abs(z) ** p) ** (-1.0 / p)
    x, y, z = x * s, y * s, z * s
    if y < 0:
        y *= 0.93                                       # slightly flatter face
    else:
        y *= 1.04                                       # fuller back of the head
    if z < -0.25:
        t = min(1.0, (-z - 0.25) / 0.75)
        x *= 1 - 0.14 * t ** 1.6                        # slightly angular jaw (watermelon ref)
        y *= 1 - 0.05 * t
        z = max(z, -0.9)                                # flat-ish chin
    if face:
        lon = math.degrees(math.atan2(co[0], -co[1])); lat = math.degrees(math.asin(max(-1, min(1, co[2]))))
        nose = 0.075 * math.exp(-((lon / 6.5) ** 2 + ((lat - 1.0) / 9.0) ** 2))          # small modelled nose
        brow = 0.022 * math.exp(-((lat - 23.0) / 4.0) ** 2) * math.exp(-(lon / 26.0) ** 4) # soft brow ridge
        if y < 0:
            y -= nose + brow
    return Vector((x, y, z))


def shape_mesh(me, k=1.0, face=False):
    """apply head_shape to a mesh built around a sphere of radius k (hair caps follow the head)"""
    for v in me.vertices:
        L = v.co.length
        if L < 1e-6:
            continue
        v.co = head_shape(v.co / L, face=face) * L


def _spike(name, rr, ln, m, base, d):
    """one low-poly hair tuft (cone) pointing along d"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=rr, radius2=0.0, depth=ln)
    bmesh.ops.translate(bm, vec=(0, 0, ln / 2), verts=bm.verts); bm.to_mesh(me); bm.free(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me); ob.location = base - d * rr * 0.4
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob


def beard(name, colour, style='full'):
    """MODELLED short beard (Dec 6, replaces the painted blob). Crisp shells in head unit space:
    jaw beard = everything BELOW a smooth line that wraps ear to ear (sideburns rise to meet the hairline at the ear),
    mustache = a short flattened tapered bar over the mouth. style 'full' | 'chin' | 'mustache'"""
    m = hair_mat(colour)
    out = []
    if style in ('full', 'chin'):
        pts = [(0, -40), (10, -39), (22, -33), (40, -19), (62, -5), (80, 5), (92, 10), (97, 9), (104, -90)] if style == 'full' else \
              [(0, -40), (10, -39), (26, -30), (46, -21), (58, -90)]
        line = _thr(pts)
        me = sphere_uv_mesh(name, 1.035, 64, 40, thr=lambda lo: -line(lo))      # build "above" the mirrored line ...
        for v in me.vertices:
            v.co.z = -v.co.z                                                     # ... then mirror: keeps everything below it
        me.flip_normals()
        shape_mesh(me)
        for p in me.polygons:
            p.use_smooth = True
        out.append(_ob(name, me, m, solid=0.05))
    # mustache: tapered bar following the face just above the mouth
    bm = bmesh.new(); n = 14; rows = []
    for i in range(n + 1):
        lo = -17 + 34 * i / n; u = abs(lo) / 17.0
        th = 4.4 * (1 - 0.5 * u ** 1.6)                                         # thick in the middle, tapering ends
        la = -11.0 - 2.5 * u ** 2                                                # ends droop a touch
        ring = []
        for la_, k in ((la + th * 0.55, 1.02), (la - th * 0.45, 1.02), (la - th * 0.5, 1.085), (la + th * 0.35, 1.095)):
            L, A = math.radians(lo), math.radians(la_)
            ring.append(bm.verts.new(Vector((math.sin(L) * math.cos(A), -math.cos(L) * math.cos(A), math.sin(A))) * k))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        for j in range(4):
            bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mm = bpy.data.meshes.new(name + '_must'); bm.to_mesh(mm); bm.free(); shape_mesh(mm)
    out.append(_ob(name + '_must', mm, m))
    return out
