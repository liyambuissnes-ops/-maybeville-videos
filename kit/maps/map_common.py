"""Maybeville silk-camera maps: shared pieces (Dec 10, 2026).
A 'map' = one wide outdoor landscape seen from the air, with ONE slow, smooth (silk) camera glide, 8 s, 1080x1920.
Own designs only (reference reels are for framing ideas, never copied). Look: flat matte, crisp, faceted, no shine.
Each map file defines build() -> dict(cam=[(frame, loc, look), ...]) and is run by kit/maps/render_map.py."""
import math, random, sys, os
import bpy, bmesh
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), 'library')
for p in (LIB, os.path.join(LIB, 'rooms_v2')):
    if p not in sys.path:
        sys.path.insert(0, p)
import mats as MT, geo as G


def lin(h):
    return MT.lin(h)


def vcol_mat(name='terrain', rough=0.95):
    """matte material that reads the mesh's 'col' color attribute (per-face colours = crisp faceted map look)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Specular IOR Level'].default_value = 0.15
    except Exception:
        pass
    return m


def grid_mesh(name, x0, x1, y0, y1, n, height, colour, mat=None, flat=True, smooth_col=False):
    """terrain grid: height(x, y) -> z, colour(x, y, z) -> '#hex' per face. Faces are flat-shaded (faceted)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    nx = n; ny = max(2, int(n * (y1 - y0) / (x1 - x0)))
    vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            row.append(bm.verts.new((x, y, height(x, y))))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            # split each quad into 2 triangles: low-poly facet look
            a, b, c, d = vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]
            bm.faces.new((a, b, c)); bm.faces.new((a, c, d))
    lay = bm.loops.layers.color.new('col')
    for f in bm.faces:
        cx = sum(v.co.x for v in f.verts) / 3; cy = sum(v.co.y for v in f.verts) / 3; cz = sum(v.co.z for v in f.verts) / 3
        col = None if smooth_col else (*lin(colour(cx, cy, cz)), 1.0)
        for l in f.loops:
            l[lay] = (*colour(l.vert.co.x, l.vert.co.y, l.vert.co.z), 1.0) if smooth_col else col
        f.smooth = not flat
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat or vcol_mat(name + '_m'))
    return ob


def mix(stops, t):
    """smooth colour ramp: stops = [(t, '#hex'), ...] -> linear rgb tuple (for smooth_col meshes)"""
    if t <= stops[0][0]:
        return lin(stops[0][1])
    for (t0, h0), (t1, h1) in zip(stops, stops[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0); a, b = lin(h0), lin(h1)
            return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
    return lin(stops[-1][1])


def jitter(h, x, y, amt=0.035, seed=0):
    """tiny per-face colour variation so big areas don't look like flat paint buckets"""
    r, g, b = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    k = 1.0 + amt * noise.noise(Vector((x * 0.9 + seed, y * 0.9, 0.3)))
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(c * k))) for c in (r, g, b))


def flat(name, verts_xy, z, h, rough=0.9):
    """flat polygon (roads, paths, towels) from 2D points"""
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for x, y in verts_xy], [], [list(range(len(verts_xy)))])
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(MT.solid(h, rough=rough, name=name + '_m'))
    return ob


def strip(name, pts, width, z, h, rough=0.9, mat=None):
    """ribbon along a 2D polyline (roads, foam lines, rivers)"""
    vs, fs = [], []
    for k, p in enumerate(pts):
        p = Vector((p[0], p[1], 0))
        q0 = Vector((*pts[max(0, k - 1)], 0)); q1 = Vector((*pts[min(len(pts) - 1, k + 1)], 0))
        t = (q1 - q0).normalized(); nrm = Vector((-t.y, t.x, 0))
        zz = z(p.x, p.y) if callable(z) else z
        vs += [tuple(p + nrm * width / 2 + Vector((0, 0, zz))), tuple(p - nrm * width / 2 + Vector((0, 0, zz)))]
        if k:
            i = 2 * k; fs.append((i - 2, i - 1, i + 1, i))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat or MT.solid(h, rough=rough, name=name + '_m'))
    return ob


def sky(stops, strength=1.0):
    """gradient sky (list of (pos 0.5=horizon .. 1=zenith, '#hex'))"""
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*lin(stops[0][1]), 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*lin(stops[-1][1]), 1)
    for p, h in stops[1:-1]:
        e = cr.elements.new(p); e.color = (*lin(h), 1)
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1.0; mp.inputs['From Max'].default_value = 1.0
    nt.links.new(sp.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs['Result'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength


SHADE_SKY = [(0.5, '#f2dcc0'), (0.508, '#cfdbe6'), (0.54, '#93bbe0'), (0.6, '#6199d4'), (1.0, '#3f78c6')]


def light(sky_stops, sun_el, sun_az, energy=5.0, col=(1.0, 0.92, 0.8), shade_az=None, strength=1.2):
    """day light, or the 'shade' variant when MAP_LIGHT=shade (render_map --light shade):
    low warm late-afternoon sun, long building shadows across streets and beach, softer sky."""
    if os.environ.get('MAP_LIGHT') == 'shade':
        sky(SHADE_SKY, strength=1.35)
        return sun(20, sun_az if shade_az is None else shade_az, 6.0, (1.0, 0.82, 0.64), angle=3.0)
    sky(sky_stops, strength=strength)
    return sun(sun_el, sun_az, energy, col)


def sun(el, az, energy, col, angle=2.0):
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = energy; d.color = col; d.angle = math.radians(angle)
    o = bpy.data.objects.new('sun', d); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
    return o


def palm(name, loc, h=5.0, lean=12, rot=0.0, seed=0):
    """storybook palm: curved segmented trunk, 7 drooping fronds, coconuts"""
    rnd = random.Random(seed)
    R = G.root(name, loc, rot)
    bark = MT.solid('#8a6a46', rough=0.95, name='palm_bark')
    leaf = MT.solid('#4f8a3c', rough=0.9, name='palm_leaf'); leaf2 = MT.solid('#3e7432', rough=0.9, name='palm_leaf2')
    pts, n = [], 6
    for k in range(n + 1):
        t = k / n
        pts.append(Vector((math.sin(math.radians(lean)) * h * t * t, 0, h * t)))
    for k in range(n):
        G.rod(R, tuple(pts[k]), tuple(pts[k + 1]), 0.16 - 0.07 * k / n, bark, name='trunk', seg=7)
    top = pts[-1]
    for k in range(7):
        a = k * 2 * math.pi / 7 + rnd.uniform(-0.2, 0.2)
        d = Vector((math.cos(a), math.sin(a), 0))
        mid = top + d * 1.0 + Vector((0, 0, 0.35)); end = top + d * 2.0 + Vector((0, 0, -0.55))
        _frond(R, top, mid, end, leaf if k % 2 else leaf2)
    for k in range(3):
        a = k * 2.1
        G.ball(R, 'coco', 0.13, MT.solid('#6b4a2a', name='coco'), tuple(top + Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, -0.18))), seg=8, rings=6)
    return R


def _frond(R, a, b, c, m):
    """flat leaf blade a->b->c, widest in the middle"""
    side = (c - a).cross(Vector((0, 0, 1))).normalized() * 0.42
    vs = [a, b + side, c, b - side]
    me = bpy.data.meshes.new('frond'); me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2), (0, 2, 3)])
    ob = bpy.data.objects.new('frond', me); ob.parent = R
    for cl in R.users_collection:
        cl.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def camera_glide(keys, lens=28, name='cam'):
    """silk camera: keys = [(frame, loc, look_at)], eased with smooth Bezier, no roll, look target eased the same way"""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 2000
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new(name + '_look', None); sc.collection.objects.link(tgt)
    for f, loc, look in keys:
        cam.location = loc; cam.keyframe_insert('location', frame=f)
        tgt.location = look; tgt.keyframe_insert('location', frame=f)
    for ob in (cam, tgt):
        ad = ob.animation_data
        if ad and ad.action:
            for fc in _fcurves(ad):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'BEZIER'; kp.easing = 'AUTO'
                    kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    return cam


def _fcurves(ad):
    act = ad.action
    if hasattr(act, 'fcurves') and len(getattr(act, 'fcurves', [])):
        return act.fcurves
    out = []
    for layer in getattr(act, 'layers', []):
        for st in layer.strips:
            for cb in st.channelbags:
                out += list(cb.fcurves)
    return out
