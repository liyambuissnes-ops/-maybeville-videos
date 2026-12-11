"""Detailed map props (Dec 10, 2026): boats and small buildings that hold up in close silk-camera passes.
Built from shaped meshes, not boxes: lofted hulls, framed windows, railings, awnings. Flat matte, faceted."""
import math
import bpy, bmesh
from mathutils import Vector
import mats as MT, geo as G


def _link(R, me, name, m):
    ob = bpy.data.objects.new(name, me); ob.parent = R
    for c in R.users_collection:
        c.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def loft(R, name, sections, m, cap=True):
    """sections = list of rings (lists of (x,y,z)), same point count -> closed skin"""
    bm = bmesh.new(); rings = [[bm.verts.new(p) for p in ring] for ring in sections]
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap:
        for r in (rings[0], rings[-1]):
            if len(set(v.co.to_tuple(4) for v in r)) > 2:
                try:
                    bm.faces.new(r)
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return _link(R, me, name, m)


def hull(R, L=6.0, B=2.0, D=0.9, col='#f6f3ea', stripe='#2f6b9a', n=14):
    """boat hull along +X: rounded stern, pointed raked bow, curved sheer line, V bottom"""
    secs = []
    for k in range(n + 1):
        t = k / n; x = -L / 2 + L * t
        w = B / 2 * (math.sin(math.pi * min(1.0, t * 0.62 + 0.38)) ** 0.8) * (1 - 0.15 * (1 - t))   # widest aft of middle, sharp bow
        w = max(w, 0.02)
        top = D * (0.55 + 0.25 * t * t)                       # sheer rises to the bow
        keel = -D * 0.35 * math.sin(math.pi * min(1.0, t * 0.9 + 0.1)) + (0.25 * D if t > 0.92 else 0)
        ring = [(x, -w, top), (x, -w * 0.92, top * 0.45), (x, -w * 0.45, keel * 0.7), (x, 0, keel),
                (x, w * 0.45, keel * 0.7), (x, w * 0.92, top * 0.45), (x, w, top)]
        secs.append(ring)
    h = loft(R, 'hull', secs, MT.solid(col, rough=0.85, name='hull_%s' % col))
    # stripe: thin band just under the sheer
    band = [[(p[0], p[1] * 1.012, p[2] - (0.0 if i in (0, 6) else 0.0)) for i, p in enumerate(r)] for r in secs]
    sb = [[(r[0][0], r[0][1] * 1.01, r[0][2] - 0.08), (r[0][0], r[0][1] * 1.01, r[0][2] - 0.2),
           (r[6][0], r[6][1] * 1.01, r[6][2] - 0.2), (r[6][0], r[6][1] * 1.01, r[6][2] - 0.08)] for r in secs]
    loft(R, 'stripe', sb, MT.solid(stripe, rough=0.85, name='stripe_%s' % stripe), cap=False)
    # deck
    deck = [[(r[0][0], r[0][1] * 0.97, r[0][2] - 0.04), (r[6][0], r[6][1] * 0.97, r[6][2] - 0.04)] for r in secs]
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in d] for d in deck]
    for a, b in zip(vs, vs[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    me = bpy.data.meshes.new('deck'); bm.to_mesh(me); bm.free()
    _link(R, me, 'deck', MT.solid('#c9a172', rough=0.9, name='teak'))
    return secs


def sailboat(name, loc, rot=0.0, L=6.0, sail='#ffffff', stripe='#2f6b9a', heel=4.0):
    R = G.root(name, loc, rot)
    R.rotation_euler.x = math.radians(heel)
    secs = hull(R, L, L * 0.34, L * 0.15, stripe=stripe)
    D = L * 0.15
    deckz = D * 0.6
    # cabin with round-cornered windows
    G.box(R, 'cabin', (L * 0.3, L * 0.18, 0.42), MT.solid('#f4f1e8', name='cabin_m'), (-L * 0.08, 0, deckz + 0.2), bevel=0.06)
    win = MT.solid('#2c3e50', rough=0.6, name='boatwin')
    for sy in (-1, 1):
        for k in range(3):
            G.box(R, 'port', (0.22, 0.02, 0.12), win, (-L * 0.18 + k * 0.32, sy * L * 0.091, deckz + 0.24), bevel=0.03)
    # mast, boom, rails
    mh = L * 1.25; mx = L * 0.08
    wood = MT.solid('#d8d2c4', rough=0.7, name='mast_m')
    G.cyl(R, 'mast', 0.05, mh, wood, (mx, 0, deckz), seg=8)
    G.rod(R, (mx, 0, deckz + 0.7), (-L * 0.42, 0, deckz + 0.75), 0.035, wood, name='boom', seg=6)
    rail = MT.solid('#b9bcc0', rough=0.5, name='rail_m')
    for side in (0, 6):
        pts = [(r[side][0], r[side][1] * 0.95, r[side][2] + 0.35) for r in secs[1:-1:2]]
        for a, b in zip(pts, pts[1:]):
            G.rod(R, a, b, 0.012, rail, name='lifeline', seg=4)
        for p in pts:
            G.rod(R, (p[0], p[1], p[2] - 0.35), p, 0.012, rail, name='stanchion', seg=4)
    # sails: curved (cambered) mainsail + jib
    sm = MT.solid(sail, rough=0.9, name='sail_%s' % sail)
    _sail(R, 'main', (mx - 0.05, 0, deckz + 0.75), (mx - 0.05, 0, deckz + mh * 0.97), (-L * 0.42, 0, deckz + 0.78), sm, camber=0.22)
    _sail(R, 'jib', (L * 0.47, 0, deckz + 0.35), (mx + 0.05, 0, deckz + mh * 0.85), (mx + 0.1, 0, deckz + 0.5), sm, camber=0.16)
    G.rod(R, (L * 0.48, 0, deckz + 0.3), (mx, 0, deckz + mh * 0.88), 0.01, rail, name='forestay', seg=4)
    return R


def _sail(R, name, tack, head, clew, m, camber=0.2, n=6):
    """triangle sail bellied out sideways (camber) so it reads as cloth in wind"""
    T, H, C = Vector(tack), Vector(head), Vector(clew)
    bm = bmesh.new(); grid = []
    for i in range(n + 1):
        u = i / n; row = []
        for j in range(n + 1 - i):
            v = j / n
            p = T + (H - T) * u + (C - T) * v
            belly = camber * (C - T).length * 0.25 * math.sin(math.pi * v / max(1e-3, 1 - u)) * (1 - u) if (1 - u) > 1e-3 else 0
            p += Vector((0, belly, 0))
            row.append(bm.verts.new(p))
        grid.append(row)
    for i in range(n):
        for j in range(n - i):
            bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j]))
            if j + 1 < len(grid[i + 1]):
                bm.faces.new((grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return _link(R, me, name, m)


def motorboat(name, loc, rot=0.0, L=4.5, col='#f6f3ea', stripe='#e2574c'):
    R = G.root(name, loc, rot)
    hull(R, L, L * 0.38, L * 0.17, col=col, stripe=stripe)
    D = L * 0.17; dz = D * 0.6
    G.box(R, 'console', (0.5, 0.6, 0.7), MT.solid('#f4f1e8', name='console_m'), (0.1, 0, dz + 0.3), bevel=0.05)
    me = bpy.data.meshes.new('windscreen'); me.from_pydata([(0.4, -0.35, dz + 0.65), (0.4, 0.35, dz + 0.65), (0.25, 0.35, dz + 0.95), (0.25, -0.35, dz + 0.95)], [], [(0, 1, 2, 3)])
    _link(R, me, 'windscreen', MT.solid('#7fa9c4', rough=0.4, name='screen_m'))
    G.box(R, 'seat', (0.7, 1.0, 0.25), MT.solid('#2f6b9a', name='boatseat'), (-L * 0.25, 0, dz + 0.1), bevel=0.05)
    G.box(R, 'motor', (0.35, 0.3, 0.6), MT.solid('#3a3a40', rough=0.7, name='motor_m'), (-L / 2 - 0.1, 0, dz + 0.05), bevel=0.05)
    return R


def lifeguard_tower(name, loc, rot=0.0, body='#e8574a'):
    """raised hut: 4 braced legs, deck with railing, ramp down to the sand, cabin with framed windows, hip roof, flag"""
    R = G.root(name, loc, rot)
    white = MT.solid('#f6f1e4', rough=0.9, name='lg_white'); red = MT.solid(body, rough=0.9, name='lg_body')
    glass = MT.solid('#35526a', rough=0.5, name='lg_glass')
    H = 2.2
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            G.rod(R, (sx, sy, 0), (sx * 0.9, sy * 0.9, H), 0.08, white, name='leg', seg=8)
    for sy in (-1.0, 1.0):
        G.rod(R, (-1.0, sy, 0.2), (0.9, sy * 0.9, H - 0.2), 0.04, white, name='brace', seg=6)
        G.rod(R, (1.0, sy, 0.2), (-0.9, sy * 0.9, H - 0.2), 0.04, white, name='brace', seg=6)
    G.box(R, 'deck', (2.8, 2.8, 0.14), MT.solid('#b58a5a', rough=0.95, name='lg_deck'), (0, 0, H))
    # railing on the front deck edge
    for k in range(8):
        x = -1.3 + k * 2.6 / 7
        G.rod(R, (x, -1.35, H), (x, -1.35, H + 0.75), 0.025, white, name='baluster', seg=5)
    G.rod(R, (-1.35, -1.35, H + 0.75), (1.35, -1.35, H + 0.75), 0.035, white, name='rail', seg=6)
    # ramp
    G.box(R, 'ramp', (0.9, 3.6, 0.1), MT.solid('#b58a5a', rough=0.95, name='lg_deck'), (0, 2.9, H / 2), rot=(math.atan2(H, 3.3), 0, 0))
    # cabin
    G.box(R, 'cabin', (2.0, 1.7, 1.45), red, (0, 0.3, H + 0.8), bevel=0.03)
    for (x, y, rz) in ((0, -0.56, 0), (-1.01, 0.3, math.pi / 2), (1.01, 0.3, math.pi / 2)):
        G.box(R, 'winframe', (1.3, 0.05, 0.6), white, (x, y, H + 1.05), rot=(0, 0, rz))
        G.box(R, 'win', (1.15, 0.07, 0.48), glass, (x, y, H + 1.05), rot=(0, 0, rz))
    G.box(R, 'door', (0.7, 0.05, 1.1), white, (0, 1.16, H + 0.65))
    # hip roof
    me = bpy.data.meshes.new('roof'); w, d, z0, z1 = 1.35, 1.2, H + 1.52, H + 2.05
    me.from_pydata([(-w, -d + 0.3, z0), (w, -d + 0.3, z0), (w, d + 0.3, z0), (-w, d + 0.3, z0), (-0.3, 0.3, z1), (0.3, 0.3, z1)], [],
                   [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)])
    _link(R, me, 'roof', white)
    # flag
    G.cyl(R, 'flagpole', 0.025, 1.6, white, (1.1, 1.0, H + 1.5), seg=6)
    me = bpy.data.meshes.new('flag'); me.from_pydata([(1.12, 1.0, H + 3.0), (1.72, 1.08, H + 2.85), (1.12, 1.0, H + 2.65)], [], [(0, 1, 2)])
    _link(R, me, 'flag', MT.solid('#f2b33d', name='lg_flag'))
    return R


def pier_cafe(name, loc, rot=0.0, wall='#f3eee2', trim='#3f8fd2', awning=('#f3eee2', '#3f8fd2')):
    """small café at the pier end: plank walls, framed windows, door, striped awning, overhanging roof, sign, tables"""
    R = G.root(name, loc, rot)
    W, D, H = 4.0, 3.2, 2.3
    G.box(R, 'walls', (W, D, H), MT.stripes(wall, '#e4ddcc', freq=10.0, axis='Z', name='cafe_planks'), (0, 0, H / 2))
    tm = MT.solid(trim, rough=0.9, name='cafe_trim'); glass = MT.solid('#35526a', rough=0.5, name='cafe_glass')
    for x in (-1.1, 1.1):
        G.box(R, 'winframe', (1.2, 0.06, 0.9), tm, (x, -D / 2, 1.35))
        G.box(R, 'win', (1.0, 0.08, 0.72), glass, (x, -D / 2, 1.35))
    G.box(R, 'door', (0.8, 0.06, 1.8), tm, (0, -D / 2, 0.9))
    # roof with overhang
    G.box(R, 'roof', (W + 0.6, D + 0.6, 0.22), tm, (0, 0, H + 0.11))
    G.box(R, 'roofcap', (W + 0.2, D + 0.2, 0.18), MT.solid('#f6f1e4', name='cafe_cap'), (0, 0, H + 0.31))
    # striped awning (sloped) over the front
    for k in range(8):
        c = awning[k % 2]
        G.box(R, 'awn', (W / 8, 1.1, 0.04), MT.solid(c, rough=0.9, name='awn_%s' % c), (-W / 2 + W / 16 + k * W / 8, -D / 2 - 0.5, H - 0.25), rot=(math.radians(-22), 0, 0))
    G.box(R, 'sign', (2.0, 0.08, 0.45), MT.solid('#f2b33d', name='cafe_sign'), (0, -D / 2 - 0.04, H + 0.55))
    # two tables with umbrellas out front
    for x in (-1.3, 1.3):
        G.cyl(R, 'table', 0.45, 0.05, MT.solid('#f6f1e4', name='cafe_tab'), (x, -D / 2 - 1.8, 0.72), seg=12)
        G.cyl(R, 'tleg', 0.04, 0.72, tm, (x, -D / 2 - 1.8, 0), seg=6)
        G.cyl(R, 'umb', 0.9, 0.35, MT.solid(awning[1], name='cafe_umb'), (x, -D / 2 - 1.8, 1.9), r2=0.05, seg=10, smooth=False)
        G.cyl(R, 'upole', 0.025, 1.9, tm, (x, -D / 2 - 1.8, 0), seg=6)
    return R


# ---------- city / beach-resort props (Dec 10: matching the reel layouts) ----------
def window_grid(name, glass='#7fb2d6', glass2='#5f93bd', frame='#eef2f4', cols=2.4, rows=3.0, rough=0.6):
    """procedural window grid on object coords: bricks = glass panes (2 tones), mortar = frame lines"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.0; br.squash = 1.0
    br.inputs['Color1'].default_value = (*MT.lin(glass), 1); br.inputs['Color2'].default_value = (*MT.lin(glass2), 1)
    br.inputs['Mortar'].default_value = (*MT.lin(frame), 1)
    br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.28
    br.inputs['Brick Width'].default_value = cols; br.inputs['Row Height'].default_value = rows
    mp = nt.nodes.new('ShaderNodeMapping')
    # wall faces are vertical: map (x+y) along, z up -> use a vector made from object coords
    sx = nt.nodes.new('ShaderNodeSeparateXYZ'); cx = nt.nodes.new('ShaderNodeCombineXYZ'); add = nt.nodes.new('ShaderNodeMath')
    geo = nt.nodes.new('ShaderNodeNewGeometry')          # world position: window size stays real (boxes are scaled unit cubes)
    nt.links.new(geo.outputs['Position'], sx.inputs[0]); nt.links.new(sx.outputs['X'], add.inputs[0]); nt.links.new(sx.outputs['Y'], add.inputs[1])
    nt.links.new(add.outputs[0], cx.inputs['X']); nt.links.new(sx.outputs['Z'], cx.inputs['Y'])
    nt.links.new(cx.outputs[0], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Specular IOR Level'].default_value = 0.2
    except Exception:
        pass
    return m


def tower(name, loc, w, d, h, glass='#7fb2d6', frame='#eef2f4', crown='#dfe6ea', setback=True, sign=None):
    """glass/window-grid tower: podium, shaft with a window grid, setback top, roof plant + railing"""
    R = G.root(name, loc)
    wm = window_grid(name + '_win', glass, _tone(glass, 0.85), frame)
    storefronts(R, name, w + 1.0, d + 1.0, crown)
    hs = h * (0.82 if setback else 1.0)
    G.box(R, 'shaft', (w, d, hs - 5), wm, (0, 0, 5 + (hs - 5) / 2))
    for k in range(int((hs - 5) // 3.0)):
        G.box(R, 'ledge', (w + 0.25, d + 0.25, 0.12), MT.solid(frame, name=name + '_ledge'), (0, 0, 5 + k * 3.0))
    if setback:
        G.box(R, 'top', (w * 0.78, d * 0.78, h - hs), wm, (0, 0, hs + (h - hs) / 2))
    G.box(R, 'roof', (w * 0.8, d * 0.8, 0.3), MT.solid(crown, name=name + '_roof'), (0, 0, h + 0.15))
    G.box(R, 'plant', (w * 0.3, d * 0.3, 1.6), MT.solid('#b8bec4', name='roofplant'), (w * 0.12, d * 0.1, h + 1.1), bevel=0.1)
    G.cyl(R, 'tank', 0.9, 2.0, MT.solid('#a9b0b6', name='rooftank'), (-w * 0.2, -d * 0.15, h + 0.3), seg=12)
    if sign:
        G.box(R, 'sign', (w * 0.7, 0.2, 2.2), MT.solid(sign[0], name=name + '_sign'), (0, -d / 2 - 0.15, hs * 0.55))
    return R


def _tone(h, k):
    r, g, b = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(c * k))) for c in (r, g, b))


AWN = ('#e2574c', '#2f8a6a', '#f2b33d', '#3f6fa8', '#f08fb0', '#7a4fa0')


def storefronts(R, name, W, D, wall, H=5.0):
    """street level: wall, shop-window glass with mullions on every side, a door per shop, striped/colour awnings,
    a cornice band on top. Replaces a bare podium box."""
    G.box(R, 'podium', (W, D, H), MT.solid(wall, rough=0.85, name=name + '_pod'), (0, 0, H / 2))
    shop = window_grid(name + '_shop', '#3b5a72', '#2f4a60', '#e9e4da', cols=2.0, rows=3.2)
    door = MT.solid('#5a3a2a', rough=0.8, name='shopdoor')
    for side, (L, nrm, ax) in enumerate(((W, (0, -1), 'x'), (W, (0, 1), 'x'), (D, (-1, 0), 'y'), (D, (1, 0), 'y'))):
        n = max(1, int(L // 5.0)); bay = L / n
        off = (D if ax == 'x' else W) / 2 + 0.03
        for k in range(n):
            u = -L / 2 + bay * (k + 0.5)
            pos = (u, nrm[1] * off, 0) if ax == 'x' else (nrm[0] * off, u, 0)
            size = (bay * 0.8, 0.06, 2.8) if ax == 'x' else (0.06, bay * 0.8, 2.8)
            G.box(R, 'shopwin', size, shop, (pos[0], pos[1], 1.75))
            dpos = (u + bay * 0.25, pos[1] * 1.002, 0) if ax == 'x' else (pos[0] * 1.002, u + bay * 0.25, 0)
            G.box(R, 'door', (0.9, 0.08, 2.2) if ax == 'x' else (0.08, 0.9, 2.2), door, (dpos[0], dpos[1], 1.1))
            c = AWN[(k + side * 2 + len(name)) % len(AWN)]
            ap = (u, nrm[1] * (off + 0.6), 0) if ax == 'x' else (nrm[0] * (off + 0.6), u, 0)
            rot = (math.radians(-20) * (1 if nrm[1] < 0 else -1), 0, 0) if ax == 'x' else (0, math.radians(20) * (1 if nrm[0] < 0 else -1), 0)
            G.box(R, 'awning', (bay * 0.82, 1.3, 0.06) if ax == 'x' else (1.3, bay * 0.82, 0.06), MT.solid(c, rough=0.9, name='awn_%s' % c), (ap[0], ap[1], 3.45), rot=rot)
    G.box(R, 'cornice', (W + 0.4, D + 0.4, 0.35), MT.solid('#f4f1ea', name='cornice'), (0, 0, H + 0.1))


def car(name, loc, rot=0.0, col='#f2c230', taxi=False, L=4.2):
    """shaped car: lofted body (hood, cabin, trunk), glass band, 4 wheels, lights; taxi gets a roof sign"""
    R = G.root(name, loc, rot)
    W = 1.8
    prof = [(-L / 2, 0.35, 0.75), (-L / 2 + 0.1, 0.3, 0.95), (-L * 0.28, 0.3, 1.0), (-L * 0.18, 0.3, 1.45), (L * 0.12, 0.3, 1.45),
            (L * 0.24, 0.3, 1.0), (L / 2 - 0.1, 0.3, 0.9), (L / 2, 0.35, 0.65)]
    secs = []
    for x, z0, z1 in prof:
        hw = W / 2 * (0.82 if z1 > 1.2 else 1.0)
        secs.append([(x, -W / 2, z0), (x, W / 2, z0), (x, hw, z1), (x, -hw, z1)])
    loft(R, 'body', secs, MT.solid(col, rough=0.75, name='car_%s' % col))
    glass = MT.solid('#2c3e50', rough=0.4, name='carglass')
    G.box(R, 'glass', (L * 0.38, W * 0.84, 0.36), glass, (-L * 0.03, 0, 1.2))
    tyre = MT.solid('#222428', rough=0.9, name='tyre'); hub = MT.solid('#c9ccd0', name='hub')
    for sx in (-L * 0.32, L * 0.32):
        for sy in (-W / 2, W / 2):
            G.cyl(R, 'wheel', 0.34, 0.24, tyre, (sx, sy - 0.12 * (1 if sy > 0 else -1) * -1, 0.34), rot=(math.pi / 2, 0, 0), seg=12)
            G.cyl(R, 'hub', 0.17, 0.26, hub, (sx, sy, 0.34), rot=(math.pi / 2, 0, 0), seg=8)
    G.box(R, 'headl', (0.05, W * 0.7, 0.12), MT.solid('#fff6d8', name='headlight'), (L / 2 + 0.01, 0, 0.72))
    G.box(R, 'taill', (0.05, W * 0.7, 0.12), MT.solid('#c8302a', name='taillight'), (-L / 2 - 0.01, 0, 0.82))
    if taxi:
        G.box(R, 'taxisign', (0.5, 0.9, 0.22), MT.solid('#f6f1e4', name='taxisign'), (-L * 0.03, 0, 1.58), bevel=0.04)
        G.box(R, 'checker', (L * 0.5, 0.02, 0.1), MT.solid('#222428', name='checker'), (0, W / 2 + 0.01, 0.95))
    return R


def bus(name, loc, rot=0.0, col='#d8352a', double=True, L=10.5):
    R = G.root(name, loc, rot)
    H = 4.2 if double else 3.0; W = 2.5
    G.box(R, 'body', (L, W, H - 0.5), MT.solid(col, rough=0.8, name='bus_%s' % col), (0, 0, 0.5 + (H - 0.5) / 2), bevel=0.15)
    glass = MT.solid('#2c3e50', rough=0.4, name='busglass')
    for z in ((1.7, 3.5) if double else (1.8,)):
        G.box(R, 'win', (L * 0.9, W + 0.04, 0.85), glass, (0, 0, z))
    G.box(R, 'roofw', (L * 0.97, W * 0.97, 0.08), MT.solid('#f6f1e4', name='busroof'), (0, 0, H + 0.04))
    tyre = MT.solid('#222428', rough=0.9, name='tyre')
    for sx in (-L * 0.33, L * 0.33):
        for sy in (-W / 2, W / 2):
            G.cyl(R, 'wheel', 0.5, 0.3, tyre, (sx, sy, 0.5), rot=(math.pi / 2, 0, 0), seg=12)
    return R


def person(name, loc, rot=0.0, shirt='#e2574c', pants='#2f3e5a', skin='#e8b896', h=1.7, sit=False):
    """tiny crowd figure for aerial shots: legs, torso, arms, head (reads at distance, not a pill)"""
    R = G.root(name, loc, rot)
    s = h / 1.7
    if not sit:
        for sy in (-0.09, 0.09):
            G.cyl(R, 'leg', 0.07 * s, 0.8 * s, MT.solid(pants, name='pants_%s' % pants), (0, sy * s, 0), seg=6)
    G.cyl(R, 'torso', 0.17 * s, 0.6 * s, MT.solid(shirt, name='shirt_%s' % shirt), (0, 0, (0.8 if not sit else 0.1) * s), r2=0.14 * s, seg=8)
    for sy in (-0.22, 0.22):
        G.cyl(R, 'arm', 0.05 * s, 0.55 * s, MT.solid(skin, name='skin_%s' % skin), (0, sy * s, (0.85 if not sit else 0.15) * s), seg=5)
    G.ball(R, 'head', 0.12 * s, MT.solid(skin, name='skin_%s' % skin), (0, 0, (1.55 if not sit else 0.85) * s), seg=8, rings=6)
    return R


def cruise_ship(name, loc, rot=0.0, L=60.0):
    """white cruise ship: lofted hull with navy waterline, 4 stepped decks with window bands, funnel, lifeboats"""
    R = G.root(name, loc, rot)
    hull(R, L, L * 0.14, L * 0.07, col='#f6f3ea', stripe='#1f3a5f', n=18)
    W = L * 0.12; z = L * 0.07 * 0.6
    glass = MT.solid('#35526a', rough=0.5, name='shipglass'); white = MT.solid('#fbfaf6', name='shipwhite')
    for k in range(4):
        dl = L * (0.68 - 0.1 * k); dw = W * (0.95 - 0.08 * k); x0 = -L * 0.06 + k * L * 0.015
        G.box(R, 'deck', (dl, dw, 2.2), white, (x0, 0, z + 1.1 + k * 2.4), bevel=0.2)
        G.box(R, 'band', (dl * 0.96, dw + 0.06, 0.6), glass, (x0, 0, z + 1.2 + k * 2.4))
    G.cyl(R, 'funnel', 1.6, 5.0, MT.solid('#d8352a', name='funnel'), (-L * 0.18, 0, z + 9.6), r2=1.3, seg=12)
    G.cyl(R, 'funnel_top', 1.35, 0.8, MT.solid('#222428', name='funnel_top'), (-L * 0.18, 0, z + 14.4), seg=12)
    for k in range(6):
        for sy in (-1, 1):
            G.box(R, 'lifeboat', (2.6, 0.9, 0.7), MT.solid('#f2a33a', name='lifeboat'), (-L * 0.25 + k * 4.2, sy * (W / 2 + 0.3), z + 3.4), bevel=0.25)
    G.box(R, 'pool', (6, W * 0.5, 0.1), MT.solid('#5cc9cc', name='shippool'), (L * 0.05, 0, z + 10.62))
    return R


def water_slide(name, loc, h=14.0, cols=('#e2574c', '#f2b33d', '#3f8fd2', '#58b46a')):
    """slide tower: lattice tower with stairs-landing, 3 colourful spiral tubes winding down into a splash pool"""
    R = G.root(name, loc)
    white = MT.solid('#f6f1e4', name='slide_white')
    for sx in (-1.5, 1.5):
        for sy in (-1.5, 1.5):
            G.cyl(R, 'leg', 0.15, h, white, (sx, sy, 0), seg=8)
    for k in range(4):
        G.box(R, 'landing', (3.6, 3.6, 0.2), white, (0, 0, (k + 1) * h / 4))
    for i, c in enumerate(cols[:3]):
        pts = []; a0 = i * 2.1; r = 4.5 + i * 1.2
        for k in range(40):
            t = k / 39; a = a0 + t * 9.0
            pts.append((math.cos(a) * r * (0.6 + 0.4 * t), math.sin(a) * r * (0.6 + 0.4 * t), h - t * (h - 0.6)))
        G.tube(R, pts, 0.55, MT.solid(c, rough=0.8, name='slide_%s' % c), 'slide%d' % i)
    G.box(R, 'splash', (9, 9, 0.2), MT.solid('#6fd3e0', name='splash'), (0, 0, 0.05))
    return R


def cloud(name, loc, size=10.0, seed=0):
    """big soft cumulus: 14-18 overlapping smooth puffs piled higher in the middle, flat grey-blue belly.
    Shading kept soft (facet_deg) so they read like the reference clouds, not faceted rocks."""
    import random as _r
    rnd = _r.Random(seed)
    R = G.root(name, loc)
    top = MT.solid('#ffffff', rough=1.0, name='cloud_w'); mid = MT.solid('#eef1f6', rough=1.0, name='cloud_m')
    bot = MT.solid('#cfd6e2', rough=1.0, name='cloud_g')
    for k in range(rnd.randint(14, 18)):
        x = rnd.uniform(-1, 1) * size; y = rnd.uniform(-0.35, 0.35) * size * 0.7
        r = size * rnd.uniform(0.28, 0.5) * (1.15 - abs(x) / (size * 1.4))
        z = r * 0.45 + (size * 0.25 * (1 - abs(x) / size) if k % 3 == 0 else 0)
        ob = G.ball(R, 'puff', r, top if k % 4 else mid, (x, y, z), scale=(1, 0.85, 0.75), seg=18, rings=12)
        ob['facet_deg'] = 75
    ob = G.ball(R, 'base', size * 1.05, bot, (0, 0, 0), scale=(1.15, 0.5, 0.16), seg=18, rings=10)
    ob['facet_deg'] = 75
    return R


# ---------- map 1 v3 pieces (Dec 11): our own swaps for the reel-1 layout ----------
def balcony_hotel(name, loc, w=18, d=14, floors=16, wall='#f3ece0', accent='#e07a5f', rot=0.0):
    """stepped beach hotel: 3 tiers, every floor has a balcony slab + glass rail on the sea + side faces,
    sliding-door glass behind, colour accent fins, rooftop garden on the terraces + pool on the top tier"""
    R = G.root(name, loc, rot)
    W = MT.solid(wall, rough=0.9, name=name + '_wall'); A = MT.solid(accent, rough=0.9, name=name + '_acc')
    glass = window_grid(name + '_glass', '#4f86b5', '#43779f', '#e9eef2', cols=1.6, rows=3.0)
    rail = MT.solid('#bcd6e6', rough=0.4, name='balrail')
    storefronts(R, name, w + 1, d + 1, '#e8dfd0')
    z = 5.2; tiers = [(w, d, int(floors * 0.5)), (w * 0.8, d * 0.8, int(floors * 0.3)), (w * 0.6, d * 0.6, floors - int(floors * 0.5) - int(floors * 0.3))]
    for ti, (tw, td, nf) in enumerate(tiers):
        h = nf * 3.0
        G.box(R, 'core', (tw - 1.2, td - 1.2, h), glass, (0, 0, z + h / 2))
        for k in range(nf):
            fz = z + k * 3.0
            G.box(R, 'slab', (tw, td, 0.22), W, (0, 0, fz))
            for (sx, sy, lw, ld) in ((0, -td / 2 + 0.03, tw, 0.05), (-tw / 2 + 0.03, 0, 0.05, td), (tw / 2 - 0.03, 0, 0.05, td)):
                G.box(R, 'rail', (lw, ld, 1.0), rail, (sx, sy, fz + 0.6))
        for sx in (-tw / 2, -tw / 6, tw / 6, tw / 2):
            G.box(R, 'fin', (0.35, td + 0.1, h), A if ti == 0 else W, (sx, 0, z + h / 2))
        G.box(R, 'roofslab', (tw + 0.3, td + 0.3, 0.35), W, (0, 0, z + h + 0.1))
        z += h + 0.3
    leaf = MT.solid('#5d9a44', rough=0.9, name='roofleaf')
    for ti in (0, 1):
        tw, td, nf = tiers[ti]; zt = 5.2 + sum(t[2] * 3.0 + 0.3 for t in tiers[:ti + 1])
        nw = tiers[ti + 1][0]
        for sx in (-1, 1):
            x = sx * (tw + nw) / 4
            G.box(R, 'planter', ((tw - nw) / 2 - 0.4, td * 0.8, 0.5), MT.solid('#b58a5a', name='planter'), (x, 0, zt + 0.25))
            for k in range(3):
                G.ball(R, 'shrub', 0.9, leaf, (x, -td * 0.25 + k * td * 0.25, zt + 1.1), seg=8, rings=6)
    G.box(R, 'toppool', (tiers[2][0] * 0.6, tiers[2][1] * 0.5, 0.3), MT.solid('#5fd0e0', name='toppool'), (0, 0, z + 0.2))
    return R


def round_tower(name, loc, r=8.0, h=70.0, glass='#5f97c8', frame='#f2f4f6', crown='#e9edf0'):
    """round glass tower: podium with shops, cylinder shaft with window grid + floor rings, a slanted glass crown"""
    R = G.root(name, loc)
    storefronts(R, name, r * 2 + 2, r * 2 + 2, '#e6e2da')
    wm = window_grid(name + '_win', glass, _tone(glass, 0.85), frame, cols=2.2, rows=3.0)
    G.cyl(R, 'shaft', r, h - 5, wm, (0, 0, 5), seg=32, smooth=True)
    ring = MT.solid(frame, name=name + '_ring')
    for k in range(int((h - 5) // 3.0)):
        G.cyl(R, 'ring', r + 0.15, 0.14, ring, (0, 0, 5 + k * 3.0), seg=32)
    me = bpy.data.meshes.new('crown'); n = 32; vs = []
    for k in range(n):
        a = 2 * math.pi * k / n
        vs.append((math.cos(a) * r, math.sin(a) * r, h)); vs.append((math.cos(a) * r * 0.9, math.sin(a) * r * 0.9, h + 4 + 4 * math.sin(a)))
    fs = [(2 * k, 2 * ((k + 1) % n), 2 * ((k + 1) % n) + 1, 2 * k + 1) for k in range(n)] + [tuple(2 * k + 1 for k in range(n))]
    me.from_pydata(vs, [], fs); _link(R, me, 'crown', MT.solid('#9cc3e0', rough=0.4, name=name + '_crown'))
    G.cyl(R, 'spire', 0.25, 8, MT.solid(crown, name='spire'), (0, -r * 0.3, h + 4), seg=8)
    return R


def lighthouse(name, loc, h=14.0):
    """red/white banded tapered lighthouse on a round rock base, gallery rail, glass lantern, red cap"""
    R = G.root(name, loc)
    G.cyl(R, 'base', 3.2, 1.6, MT.solid('#8c8a84', rough=1.0, name='lh_rock'), (0, 0, -0.6), r2=2.6, seg=12, smooth=False)
    red = MT.solid('#d8352a', name='lh_red'); white = MT.solid('#f8f5ee', name='lh_white')
    n = 6
    for k in range(n):
        z0 = 1.0 + k * h / n; r0 = 1.6 - 0.5 * k / n; r1 = 1.6 - 0.5 * (k + 1) / n
        G.cyl(R, 'band', r0, h / n, red if k % 2 == 0 else white, (0, 0, z0), r2=r1, seg=16)
    top = 1.0 + h
    G.cyl(R, 'gallery', 1.7, 0.2, white, (0, 0, top), seg=16)
    for k in range(12):
        a = k * math.pi / 6
        G.rod(R, (math.cos(a) * 1.6, math.sin(a) * 1.6, top), (math.cos(a) * 1.6, math.sin(a) * 1.6, top + 0.8), 0.03, white, name='gpost', seg=4)
    G.cyl(R, 'lantern', 0.9, 1.4, MT.solid('#fff3c4', rough=0.4, name='lh_glass'), (0, 0, top + 0.2), seg=12)
    G.cyl(R, 'cap', 1.1, 1.0, red, (0, 0, top + 1.6), r2=0.1, seg=12)
    return R


def carousel(name, loc, r=5.0):
    """pier carousel: round deck, ring of 12 posts with horses, striped conical tent roof with a flag"""
    R = G.root(name, loc)
    G.cyl(R, 'deck', r, 0.4, MT.solid('#f6f1e4', name='car_deck'), (0, 0, 0), seg=24)
    gold = MT.solid('#e8b94a', rough=0.6, name='car_gold')
    cols = ['#f6f3ea', '#e2574c', '#3f8fd2', '#f2b33d']
    for k in range(12):
        a = k * math.pi / 6; x, y = math.cos(a) * r * 0.75, math.sin(a) * r * 0.75
        G.cyl(R, 'post', 0.06, 3.2, gold, (x, y, 0.4), seg=6)
        G.box(R, 'horse', (0.3, 1.1, 0.6), MT.solid(cols[k % 4], name='horse_%d' % (k % 4)), (x, y, 1.2 + 0.3 * (k % 2)), rot=(0, 0, a), bevel=0.12)
    G.cyl(R, 'core', 1.0, 3.4, MT.solid('#e2574c', name='car_core'), (0, 0, 0.4), seg=12)
    for k in range(16):
        a0 = k * math.pi / 8; a1 = (k + 1) * math.pi / 8
        me = bpy.data.meshes.new('tent')
        me.from_pydata([(math.cos(a0) * r * 1.05, math.sin(a0) * r * 1.05, 3.6), (math.cos(a1) * r * 1.05, math.sin(a1) * r * 1.05, 3.6), (0, 0, 6.2)], [], [(0, 1, 2)])
        _link(R, me, 'tent', MT.solid('#e2574c' if k % 2 else '#f8f5ee', rough=0.9, name='tent_%d' % (k % 2)))
    G.cyl(R, 'valance', r * 1.05, 0.5, MT.solid('#e8b94a', name='car_val'), (0, 0, 3.1), seg=24)
    G.cyl(R, 'pole', 0.05, 1.6, gold, (0, 0, 6.1), seg=6)
    me = bpy.data.meshes.new('flag'); me.from_pydata([(0, 0, 7.6), (0.9, 0, 7.35), (0, 0, 7.1)], [], [(0, 1, 2)])
    _link(R, me, 'flag', MT.solid('#3f8fd2', name='car_flag'))
    return R


def parasail(name, boat_loc, rot=0.0, chute=('#f2b33d', '#e2574c'), up=26.0):
    """speedboat towing a parasail: tow line up and back to a striped canopy with a rider"""
    R = motorboat(name, boat_loc, rot, L=5.0, stripe='#2f6b9a')
    back = Vector((-math.cos(rot), -math.sin(rot), 0))
    cp = Vector(boat_loc) + back * 30 + Vector((0, 0, up))
    S = G.root(name + '_chute', tuple(cp), rot)
    for k in range(8):
        a0 = math.radians(-70 + k * 17.5); a1 = math.radians(-70 + (k + 1) * 17.5)
        me = bpy.data.meshes.new('canopy')
        me.from_pydata([(0, math.sin(a0) * 5, math.cos(a0) * 2.6), (0, math.sin(a1) * 5, math.cos(a1) * 2.6),
                        (2.2, math.sin(a1) * 4.6, math.cos(a1) * 2.4), (2.2, math.sin(a0) * 4.6, math.cos(a0) * 2.4)], [], [(0, 1, 2, 3)])
        _link(S, me, 'canopy', MT.solid(chute[k % 2], rough=0.9, name='chute_%d' % (k % 2)))
    lm = MT.solid('#3a3a40', name='towline')
    G.rod(S, (1.1, 0, -4.5), (1.1, -3.5, 1.0), 0.02, lm, name='riser', seg=4)
    G.rod(S, (1.1, 0, -4.5), (1.1, 3.5, 1.0), 0.02, lm, name='riser', seg=4)
    person(name + '_rider', (cp.x, cp.y, cp.z - 6.2), rot, shirt='#3f8fd2')
    lo = G.root(name + '_line', (0, 0, 0))
    G.rod(lo, tuple(Vector(boat_loc) + Vector((0, 0, 1.2)) + back * 2), tuple(cp + Vector((0, 0, -4.6))), 0.03, lm, name='tow', seg=4)
    return R


def jetski(name, loc, rot=0.0, col='#2f8a6a'):
    R = G.root(name, loc, rot)
    secs = []
    for (x, w, z0, z1) in [(-1.4, 0.45, 0.1, 0.55), (-0.6, 0.55, 0.0, 0.7), (0.4, 0.5, 0.0, 0.8), (1.2, 0.3, 0.15, 0.6), (1.6, 0.05, 0.35, 0.45)]:
        secs.append([(x, -w, z0), (x, w, z0), (x, w * 0.8, z1), (x, -w * 0.8, z1)])
    loft(R, 'body', secs, MT.solid(col, rough=0.75, name='jetski_%s' % col))
    G.box(R, 'seat', (1.1, 0.5, 0.25), MT.solid('#222428', name='jsseat'), (-0.4, 0, 0.8), bevel=0.08)
    G.box(R, 'wake', (6.0, 1.4, 0.02), MT.solid('#f2f6f4', name='wake'), (-4.2, 0, 0.02))
    person(name + '_rider', (0, 0, 0.6), 0, shirt='#e2574c', sit=True).parent = R
    return R


def kiosk(name, loc, rot=0.0, body='#7fc3e0', roof='#f6f1e4', sign='#f08fb0'):
    """ice-cream kiosk: rounded booth, serving hatch with counter, striped canopy, giant cone on top"""
    R = G.root(name, loc, rot)
    G.box(R, 'booth', (3.0, 2.2, 2.4), MT.solid(body, name=name + '_body'), (0, 0, 1.2), bevel=0.2)
    G.box(R, 'hatch', (1.8, 0.06, 0.9), MT.solid('#35526a', rough=0.5, name='hatch'), (0, -1.12, 1.6))
    G.box(R, 'counter', (2.0, 0.5, 0.1), MT.solid(roof, name=name + '_ctr'), (0, -1.3, 1.1))
    for k in range(6):
        G.box(R, 'canopy', (0.5, 1.0, 0.05), MT.solid('#e2574c' if k % 2 else '#f8f5ee', name='kc_%d' % (k % 2)), (-1.25 + k * 0.5, -1.4, 2.35), rot=(math.radians(-18), 0, 0))
    G.cyl(R, 'cone', 0.35, 1.2, MT.solid('#d9a860', name='cone'), (0, 0, 2.4), r2=0.02, rot=(math.pi, 0, 0), seg=10)
    G.ball(R, 'scoop', 0.45, MT.solid(sign, name=name + '_scoop'), (0, 0, 2.55), seg=10, rings=8)
    return R


def volleyball(name, loc, rot=0.0):
    R = G.root(name, loc, rot)
    white = MT.solid('#f8f5ee', name='vb_white')
    for sx in (-4.6, 4.6):
        G.cyl(R, 'post', 0.06, 2.5, white, (sx, 0, 0), seg=6)
    G.box(R, 'net', (9.2, 0.03, 0.9), MT.solid('#3a3a40', rough=0.9, name='vb_net'), (0, 0, 1.95))
    G.box(R, 'tape', (9.2, 0.05, 0.08), white, (0, 0, 2.42))
    for (x0, y0, x1, y1) in ((-4.5, -4.5, 4.5, -4.5), (-4.5, 4.5, 4.5, 4.5), (-4.5, -4.5, -4.5, 4.5), (4.5, -4.5, 4.5, 4.5)):
        G.box(R, 'line', (abs(x1 - x0) + 0.08, abs(y1 - y0) + 0.08, 0.02), MT.solid('#3f8fd2', name='vb_line'), ((x0 + x1) / 2, (y0 + y1) / 2, 0.01))
    for k in range(4):
        person(name + '_pl%d' % k, (-2.5 + (k % 2) * 5, (-2.2 if k < 2 else 2.2), 0), 0, shirt=['#e2574c', '#3f8fd2'][k // 2]).parent = R
    return R


def buoy_line(name, p0, p1, n=16, col='#f2b33d'):
    R = G.root(name, (0, 0, 0))
    m = MT.solid(col, name='buoy_%s' % col)
    for k in range(n + 1):
        p = Vector(p0).lerp(Vector(p1), k / n)
        G.ball(R, 'buoy', 0.35, m, (p.x, p.y, 0.1), seg=8, rings=6)
    return R


def floatie(name, loc, col='#f08fb0'):
    R = G.root(name, loc)
    G.torus(R, 'ring', 0.55, 0.2, MT.solid(col, name='float_%s' % col), (0, 0, 0.05), seg=16, rseg=8)
    return R
