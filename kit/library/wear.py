"""Wearables added on top of an outfit (Dec 4): beanie, cap, scarf, apron, snow_boots, glasses + puffer quilting.
  build_person(..., wear=['beanie', 'scarf', 'snow_boots'], colors=dict(hat=..., scarf=..., apron=..., boot=...))
Head items live in the head's unit space (like hair) so they follow the egg shape; body items are rigid on bones
and sit on the body found by ray casts (works for every body kind / thickness)."""
import math
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import mats as MT
import hair as HR

ITEMS = ('beanie', 'cap', 'scarf', 'apron', 'snow_boots', 'rain_boots', 'mittens', 'glasses')


def _new(name, me, m):
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return bpy.data.objects.new(name, me)


def _solid(ob, t, off=1.0):
    so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = t; so.offset = off; so.use_even_offset = True
    return ob


def _torus_mesh(name, R, r, seg=16, rseg=6):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; c = Vector((math.cos(a), math.sin(a), 0))
        rows.append([bm.verts.new(c * (R + r * math.cos(b)) + Vector((0, 0, r * math.sin(b)))) for b in [2 * math.pi * j / rseg for j in range(rseg)]])
    for i in range(seg):
        for j in range(rseg):
            bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % rseg], rows[i][(j + 1) % rseg]))
    bm.to_mesh(me); bm.free(); return me


def _disc_mesh(name, rx, ry, t, seg=12):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=1, radius2=1, depth=t)
    bmesh.ops.scale(bm, vec=(rx, ry, 1), verts=bm.verts); bm.to_mesh(me); bm.free(); return me


def _grid_mesh(name, P):
    """P[row][col] -> quad grid"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    V = [[bm.verts.new(p) for p in row] for row in P]
    for i in range(len(V) - 1):
        for j in range(len(V[0]) - 1):
            bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
    bm.normal_update(); bm.to_mesh(me); bm.free(); return me


class _Body:
    """ray casts against the rest-pose body"""
    def __init__(self, body):
        me = body.data
        self.t = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])

    def front(self, x, z, default=-0.12):
        h = self.t.ray_cast(Vector((x, -2.0, z)), Vector((0, 1, 0)))
        return h[0].y if h[0] is not None else default

    def back(self, x, z, default=0.12):
        h = self.t.ray_cast(Vector((x, 2.0, z)), Vector((0, -1, 0)))
        return h[0].y if h[0] is not None else default

    def side(self, z, default=0.15):          # cast from INSIDE the torso outwards (from outside it hits the arms)
        yc = (self.front(0, z) + self.back(0, z)) * 0.5
        h = self.t.ray_cast(Vector((0.0, yc, z)), Vector((1, 0, 0)))
        return h[0].x if h[0] is not None else default


def add(per, items, c, ctx):
    """ctx = build_person locals (J, kind, part, coll, head, sc_, TOP_OFF, waist_z, KINDS ...)"""
    J, part, coll, head = ctx['J'], ctx['part'], ctx['coll'], ctx['head']
    sc_ = ctx['sc_']; name = per.name
    B = _Body(per.body)
    link = ctx['_link']

    def on_head(ob):
        link(ob, coll); ob.parent = head; per.parts.append(ob); return ob

    def hide_top_hair():
        for p in per.parts:
            if '_hair' in p.name and ('_bun' in p.name or 'spike' in p.name or 'puff' in p.name):
                p.hide_render = True; p.hide_viewport = True

    if 'beanie' in items:              # knit beanie: dome + folded cuff + pom-pom, sits over the hair
        hide_top_hair()
        m = MT.solid(c.get('hat', '#c8402e'), 0.8, 0.2)
        me = HR.sphere_uv_mesh(name + '_beanie', 1.0, 14, 9, thr=lambda lo: 14.0); HR.shape_mesh(me)
        ob = on_head(_solid(_new(name + '_beanie', me, m), 0.05))
        ob.scale = (1.17, 1.17, 1.2)
        cuff = on_head(_new(name + '_beanie_cuff', _torus_mesh(name + '_cuff', 1.1, 0.14, 16, 5), m))
        cuff.location = (0, 0.02, 0.3); cuff.rotation_euler = (math.radians(-6), 0, 0); cuff.scale = (1.06, 1.0, 1.25)
        if c.get('pompom', True):
            pm = MT.solid(c.get('pom', c.get('hat2', '#f2ece0')), 0.9)
            pom = on_head(_new(name + '_beanie_pom', HR.sphere_uv_mesh(name + '_pom', 0.24, 8, 6), pm))
            pom.location = (0, 0.03, 1.36)

    if 'cap' in items:                 # baseball cap: low dome + flat brim pointing forward
        hide_top_hair()
        m = MT.solid(c.get('hat', '#2f5fa8'), 0.7)
        me = HR.sphere_uv_mesh(name + '_cap', 1.0, 14, 9, thr=lambda lo: 16.0 if abs(lo) < 120 else 6.0); HR.shape_mesh(me)
        ob = on_head(_solid(_new(name + '_cap', me, m), 0.04))
        ob.scale = (1.21, 1.21, 1.2)
        brim = on_head(_new(name + '_cap_brim', _disc_mesh(name + '_brim', 0.72, 0.62, 0.06), MT.solid(c.get('hat2', c.get('hat', '#2f5fa8')), 0.7)))
        brim.location = (0, -1.22, 0.3); brim.rotation_euler = (math.radians(-12), 0, 0)
        btn = on_head(_new(name + '_cap_btn', HR.sphere_uv_mesh(name + '_capbtn', 0.08, 6, 4), m))
        btn.location = (0, 0.0, 1.14)

    if 'glasses' in items:             # round frames + bridge
        gm = MT.solid(c.get('frame', '#3a2b22'), 0.4)
        for sx in (-1, 1):
            g = on_head(_new(name + '_glass', _torus_mesh(name + '_gl', 0.2, 0.03, 16, 4), gm))
            g.location = (sx * 0.3, -0.98, 0.02); g.rotation_euler = (math.pi / 2, 0, 0)
            arm_ = on_head(_new(name + '_glass_arm', _disc_mesh(name + '_ga', 0.02, 0.02, 1.0, 4), gm))
            arm_.location = (sx * 0.52, -0.55, 0.04); arm_.rotation_euler = (math.pi / 2, 0, sx * math.radians(-18)); arm_.scale = (1, 1, 0.8)
        br = on_head(_new(name + '_glass_br', _disc_mesh(name + '_gb', 0.025, 0.025, 0.2, 4), gm))
        br.location = (0, -1.0, 0.08); br.rotation_euler = (0, math.pi / 2, 0)

    if 'mittens' in items:
        mittens(per, c, ctx)
    nz = J['N'].z
    if 'scarf' in items:               # thick wrap round the neck + one tail hanging down the front
        m = MT.solid(c.get('scarf', '#d9a33a'), 0.85, 0.2)
        fy = B.front(0, nz - 0.02); by = B.back(0, nz - 0.02); sx_ = B.side(nz - 0.03)
        R = max(abs(fy), by, sx_ * 0.8) * 0.9 + 0.012 * sc_
        r = 0.026 * sc_
        w = _new(name + '_scarf', _torus_mesh(name + '_scarf', 1.0, r / R, 18, 6), m)
        part(w, 'spine_03', Matrix.Translation(Vector((0, (fy + by) * 0.5, nz - 0.005))) @ Matrix.Diagonal((R, R * 0.92, R * 1.3, 1)))
        L = 0.24 * sc_; xt = 0.045 * sc_
        zc = nz - 0.03 - L * 0.5
        yt = min(B.front(xt, z_) for z_ in (nz - 0.03, zc, nz - 0.03 - L * 0.9)) - r * 0.6
        tail = _new(name + '_scarf_tail', _grid_mesh(name + '_st', [[(xt - 0.03 * sc_, yt, nz - 0.02), (xt + 0.03 * sc_, yt, nz - 0.02)],
                                                                      [(xt - 0.032 * sc_, yt - 0.004, nz - 0.03 - L), (xt + 0.032 * sc_, yt - 0.004, nz - 0.03 - L)]]), m)
        part(_solid(tail, 0.014 * sc_, 0), 'spine_03', Matrix.Identity(4))

    if 'apron' in items:               # bib + skirt panel that hangs straight, neck strap, waist tie
        m = MT.solid(c.get('apron', '#f1ebdf'), 0.85)
        wz = ctx['waist_z']; off = ctx['TOP_OFF'] + 0.006
        top_z = J['C'].z + (J['T'].z - J['C'].z) * 0.6
        bot_z = J['K' + 'l'].z + (ctx['hip'] - J['Kl'].z) * 0.25
        half = B.side(J['C'].z) * 0.8
        xs = [half * (i / 3.0 - 1) for i in range(7)]

        def panel(z0, z1, n, wid, straight):
            rows = []; ymin = [9.0] * len(xs)
            for k in range(n + 1):
                z = z0 + (z1 - z0) * k / n
                row = []
                for j, x in enumerate(xs):
                    y = B.front(x * wid, z) - off
                    if straight:
                        ymin[j] = min(ymin[j], y); y = ymin[j]
                    row.append((x * wid, y, z))
                rows.append(row)
            return rows
        bib = _new(name + '_apron_bib', _grid_mesh(name + '_ab', panel(top_z, wz, 5, 0.72, False)), m)
        part(_solid(bib, 0.006 * sc_, 1), 'spine_02', Matrix.Identity(4))
        sk = _new(name + '_apron_skirt', _grid_mesh(name + '_as', panel(wz + 0.01, bot_z, 6, 0.95, True)), m)
        part(_solid(sk, 0.006 * sc_, 1), 'pelvis', Matrix.Identity(4))
        # waist tie: elliptical band round the waist
        sw = B.side(wz) + off; fw = B.front(0, wz) - off; bw = B.back(0, wz) + off
        band = _new(name + '_apron_tie', _torus_mesh(name + '_at', 1.0, 0.009 * sc_ / sw, 20, 4), m)
        part(band, 'spine_01', Matrix.Translation(Vector((0, (fw + bw) * 0.5, wz))) @ Matrix.Diagonal((sw, (bw - fw) * 0.5, sw * 1.6, 1)))
        # neck strap: two straps from the bib corners up round the neck
        for sx in (-1, 1):
            x0 = sx * half * 0.72; y0 = B.front(x0, top_z) - off
            p0, p1 = Vector((x0, y0, top_z)), Vector((sx * 0.045 * sc_, B.front(sx * 0.045 * sc_, nz) - 0.004, nz + 0.01))
            st = _new(name + '_apron_strap', _disc_mesh(name + '_aps', 0.008 * sc_, 0.004, 1.0, 4), m)
            d = p1 - p0
            part(st, 'spine_03', Matrix.Translation((p0 + p1) * 0.5) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length, 1)))

    for boots in [b for b in ('snow_boots', 'rain_boots') if b in items]:   # tall shaft over the trouser hem; snow = fur cuff, rain = glossy + rim
        rain = boots == 'rain_boots'
        bm_ = MT.solid(c.get('boot', '#e8b23a' if rain else '#5a3a28'), 0.35 if rain else 0.75)
        fur = MT.solid(c.get('fur', '#efe6d6'), 0.95)
        for p in per.parts:
            if '_shoe_' in p.name:
                p.material_slots[0].material = bm_ if p.material_slots else None
        fs = ctx['fs']
        for s in ('l', 'r'):
            A = J['A' + s]; Kn = J['K' + s]
            h = (Kn.z - A.z) * (0.52 if rain else 0.42)
            r0 = ctx['lr'][2] * 1.25 + ctx['BOT_OFF'] + 0.008
            sh = _new(name + '_boot_' + s, bpy.data.meshes.new(name + '_bsh'), bm_)
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=r0 * 1.05, radius2=r0 * 1.12, depth=h)
            bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts); bm.to_mesh(sh.data); bm.free()
            for pp in sh.data.polygons:
                pp.use_smooth = True
            part(_solid(sh, 0.008 * fs, 1), 'calf_' + s, Matrix.Translation(Vector((A.x, A.y, A.z + 0.02 * fs))))
            cu = _new(name + '_boot_fur_' + s, _torus_mesh(name + '_bf', r0 * (1.13 if rain else 1.14), (0.009 if rain else 0.022) * fs, 14, 5), bm_ if rain else fur)
            part(cu, 'calf_' + s, Matrix.Translation(Vector((A.x, A.y, A.z + 0.02 * fs + h))))


def puffer(per, ctx, mtop):
    """horizontal quilt ridges on a puffer jacket (torso + sleeves)"""
    J, part = ctx['J'], ctx['part']; sc_ = ctx['sc_']; name = per.name
    B = _Body(per.body); off = ctx['TOP_OFF']
    wz = ctx['waist_z']; nz = J['N'].z
    for k in range(1, 5):
        z = wz + (nz - wz) * k / 5.0 - 0.01
        sw = B.side(z) + off; fw = B.front(0, z) - off; bw = B.back(0, z) + off
        bone = 'spine_01' if z < J['W'].z else ('spine_02' if z < J['C'].z else 'spine_03')
        rr = _new(name + '_quilt', _torus_mesh(name + '_q', 1.0, 0.009 * sc_ / sw, 22, 4), mtop)
        part(rr, bone, Matrix.Translation(Vector((0, (fw + bw) * 0.5, z))) @ Matrix.Diagonal((sw * 0.99, (bw - fw) * 0.5 * 0.99, sw * 1.4, 1)))
    ar = ctx['ar']; ARM_K = ctx['ARM_K']
    for s in ('l', 'r'):
        for seg, (a, b, r0, r1) in (('upperarm_', (J['S' + s], J['E' + s], ar[0], ar[0] * 0.9)), ('lowerarm_', (J['E' + s], J['Wr' + s], ar[0] * 0.9, ar[0] * 0.7))):
            ax = (b - a).normalized()
            for f in (0.33, 0.7):
                at = a.lerp(b, f); R = (r0 + (r1 - r0) * f) * ARM_K + off * 0.9
                rr = _new(name + '_quilt', _torus_mesh(name + '_qa', 1.0, 0.008 * sc_ / R, 14, 4), mtop)
                zz = ax; xx = zz.orthogonal().normalized(); yy = zz.cross(xx)
                Mb = Matrix((list(xx) + [0], list(yy) + [0], list(zz) + [0], [0, 0, 0, 1])).transposed()
                Mb.translation = at
                part(rr, seg + s, Mb @ Matrix.Diagonal((R, R, R * 1.4, 1)))


def mittens(per, c, ctx):
    """knitted mittens: palm + fingers hidden, one rounded mitt on the hand bone, thumbs recoloured"""
    import people as PP
    J, part, hs = ctx['J'], ctx['part'], ctx['hs']; name = per.name
    m = MT.solid(c.get('mitten', c.get('hat', '#c8402e')), 0.85, 0.2)
    for p in per.parts:
        if '_palm_' in p.name or ('_01_' in p.name or '_02_' in p.name) and 'thumb' not in p.name:
            p.hide_render = True; p.hide_viewport = True
        elif 'thumb' in p.name and p.material_slots:
            p.material_slots[0].material = m
    for s in ('l', 'r'):
        d, t, pv = PP._hand_frame(J, s)
        pl = 0.075 * hs
        me = bpy.data.meshes.new(name + '_mitt'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.088 * hs, pl * 1.75, 0.052 * hs), verts=bm.verts)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.02 * hs, segments=2, profile=0.5, affect='EDGES')
        bm.to_mesh(me); bm.free()
        ob = _new(name + '_mitten_' + s, me, m)
        part(ob, 'hand_' + s, PP.basis(t, d, pv, J['Wr' + s] + d * pl * 0.78))
        cf = _new(name + '_mitten_cuff_' + s, _torus_mesh(name + '_mc', 1.0, 0.25, 12, 4), m)
        r = ctx['ar'][0] * ctx['ARM_K'] * 0.75
        Mb = PP.basis(t, pv, d, J['Wr' + s] - d * 0.004)
        part(cf, 'hand_' + s, Mb @ Matrix.Diagonal((r, r, r * 1.2, 1)))
