"""Room kit for rooms_v2: shells with real openings, wall frames, windows with painted outside views, doors,
wall decor, surface dressing, cast (two kit characters) and camera.
Coordinates: floor z=0, back wall face at y=WY, left wall face x=-W/2, right wall face x=+W/2, camera looks +Y.
Every wall has a frame (root Empty) so wall decor uses (u along the wall, z height); -Y local = into the room.
    import rk; r = rk.Room('living', W=4.4, D=4.0, H=2.7, WY=1.5, wall=..., floor=...)
    r.window('back', u=1.2, z=1.45, w=1.0, h=1.1, view='garden', night=False)
    r.frame('back', -1.1, 1.6, w=0.4, h=0.5, picture='family')"""
import math, os, sys, random
import numpy as np
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.dirname(HERE)
for p in (LIB, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import geo as G, mats as MT, tex2 as TX, props as P, props2 as P2, props3 as P3

BEV = 0.005
TRIM = '#efe4cc'
ANCH_LOG = []   # anchors.py reads this: seats / stand spots / doors / windows the room builders place
_FACE = dict(back=180.0, left=-90.0, right=90.0)   # yaw that faces each wall (kit yaw 0 = facing -Y)


def m(h, r=0.85):
    return MT.matte(h, r)


def wood(h, seed=0):
    return TX.grain(h, 0.9, seed)


def floor_wood(light='#b07a46', dark='#7c4f2c', board=0.14):
    return TX.floor_boards(light, dark, board=board)


def parent_to(ob, par, loc=(0, 0, 0), rot_z=0.0):
    ob.parent = par; ob.matrix_parent_inverse.identity()
    ob.location = loc; ob.rotation_euler = (0, 0, math.radians(rot_z))
    return ob


# ------------------------------------------------------------------ painted outside views (numpy images)
def _rgb(h):
    return TX._rgb(h)


def view_image(kind='garden', night=False, W=256, H=256, seed=0):
    """what you see through a window: sky gradient + trees/hedge/houses (day) or night blue with lit windows"""
    rnd = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    if night:
        top, hor = _rgb('#0e1838'), _rgb('#2a3c6e')
    elif kind == 'golden':
        top, hor = _rgb('#e7a27a'), _rgb('#fcd59a')
    elif kind == 'dawn':
        top, hor = _rgb('#8ea6cf'), _rgb('#f3c7a8')
    elif kind == 'snow':
        top, hor = _rgb('#b9c6d6'), _rgb('#e9e6e0')
    else:
        top, hor = _rgb('#8fbfe6'), _rgb('#e8eef0')
    t = yy[..., None]
    img = top * (1 - t) + hor * t
    gy = 0.62                                                     # horizon line (fraction from top)
    if kind in ('garden', 'golden', 'dawn', 'snow', 'street'):
        # far trees: blobby band
        band = gy - 0.12 - 0.08 * np.abs(np.sin(xx[0] * 9 + seed)) - 0.05 * np.abs(np.sin(xx[0] * 23 + 1))
        tc = _rgb('#4f7a46') if not night else _rgb('#0b1424')
        if kind == 'golden':
            tc = _rgb('#6a6a3a')
        if kind == 'snow':
            tc = _rgb('#7d8f86')
        img[yy > band[None, :]] = tc * 0.85
        if kind == 'street' or kind == 'garden':
            # a neighbour house: wall + roof + 2 windows
            hx0, hx1 = 0.15 + 0.2 * rnd.random(), 0.0
            hx1 = hx0 + 0.38
            wall_c = _rgb('#e3c9a0') if not night else _rgb('#1c2238')
            roof_c = _rgb('#8a4a36') if not night else _rgb('#141a2c')
            hw = (xx > hx0) & (xx < hx1) & (yy > gy - 0.2) & (yy < gy + 0.1)
            img[hw] = wall_c
            roof = (yy < gy - 0.2) & (yy > gy - 0.2 - (0.12 - np.abs(xx - (hx0 + hx1) / 2) * 0.6)) & (xx > hx0 - 0.03) & (xx < hx1 + 0.03)
            img[roof] = roof_c
            for wx in (hx0 + 0.07, hx1 - 0.13):
                win = (xx > wx) & (xx < wx + 0.06) & (yy > gy - 0.15) & (yy < gy - 0.07)
                img[win] = _rgb('#ffd88a') if night else _rgb('#9fb8c8')
        # ground: lawn / snow / dark
        gc = _rgb('#7aa64e') if not night else _rgb('#0d1626')
        if kind == 'snow':
            gc = _rgb('#f2f1ee')
        if kind == 'golden':
            gc = _rgb('#9aa04e')
        img[yy > gy + 0.1] = gc
        # fence line
        if kind != 'street':
            fc = _rgb('#efe6d2') if not night else _rgb('#2a3040')
            for k in range(0, W, 10):
                img[int(H * (gy + 0.02)):int(H * (gy + 0.12)), k:k + 6] = fc
            img[int(H * (gy + 0.05)):int(H * (gy + 0.065)), :] = fc
    if kind == 'interior':
        img[:] = _rgb('#e8c48e') if not night else _rgb('#ffcf86')
        img[:, :int(W * 0.22)] = _rgb('#c4532f') * (0.8 if not night else 1.0)
        img[:, int(W * 0.78):] = _rgb('#c4532f') * (0.8 if not night else 1.0)
        img[int(H * 0.55):int(H * 0.6), int(W * 0.3):int(W * 0.7)] = _rgb('#8a5530')
        img[int(H * 0.25):int(H * 0.45), int(W * 0.42):int(W * 0.58)] = _rgb('#fff1c8') if night else _rgb('#f2e2c0')
        return np.clip(img, 0, 1)
    if night:
        for _ in range(18):
            sx, sy = rnd.integers(0, W), rnd.integers(0, int(H * 0.4))
            img[sy:sy + 2, sx:sx + 2] = _rgb('#dfe6ff')
    if kind == 'city' or kind == 'runway':
        sky = img.copy()
        for k in range(8):
            bx = rnd.uniform(0, 1); bw = rnd.uniform(0.08, 0.16); bh = rnd.uniform(0.15, 0.4)
            sel = (xx > bx) & (xx < bx + bw) & (yy > gy - bh)
            img[sel] = (_rgb('#6f7d92') if not night else _rgb('#141b30')) * rnd.uniform(0.85, 1.1)
        img[yy > gy] = _rgb('#8a8f8c') if not night else _rgb('#1a1f2a')
    return np.clip(img, 0, 1)


VIEW_PLATES = {('garden', False): 'garden_day', ('street', False): 'street_day', ('golden', False): 'garden_golden',
               ('dawn', False): 'garden_dawn', ('snow', False): 'garden_snow', ('street', True): 'street_night'}
for _k in ('garden', 'golden', 'dawn', 'snow'):
    VIEW_PLATES[(_k, True)] = 'garden_night'


def plate_mat(key, plate, seed, e, Sw=6.0, Sh=3.0):
    """window view from a rendered 3D plate (tools/make_views.py). Mapped in metres on the view plane (no
    stretching on tall/wide windows); each seed shows a different slice of the plate."""
    path = os.path.join(HERE, 'views', plate + '.png')
    im = bpy.data.images.get(plate + '.png') or bpy.data.images.load(path, check_existing=True)
    mat, nt, b = MT._new(key, 0.9)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    off = ((seed * 0.37) % 1.0 - 0.5) * 0.5
    u = MT_math(nt, MT_math(nt, sp.outputs['X'], 1.0 / Sw, 'MULTIPLY'), 0.5 + off, 'ADD')
    v = MT_math(nt, MT_math(nt, sp.outputs['Z'], 1.0 / Sh, 'MULTIPLY'), 0.5, 'ADD')
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(u, cb.inputs[0]); nt.links.new(v, cb.inputs[1])
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; tx.extension = 'EXTEND'; tx.interpolation = 'Cubic'
    nt.links.new(cb.outputs[0], tx.inputs['Vector'])
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color']); nt.links.new(tx.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = e
    mat.name = key
    return mat


def MT_math(nt, a, val, op):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    nt.links.new(a, n.inputs[0]); n.inputs[1].default_value = val
    return n.outputs[0]


def view_mat(kind, night, seed=0, strength=None):
    key = 'view_%s_%d_%d' % (kind, int(night), seed)
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    plate = VIEW_PLATES.get((kind, bool(night)))
    if plate and os.path.exists(os.path.join(HERE, 'views', plate + '.png')):      # Dec 9: real 3D views
        return plate_mat(key, plate, seed, strength if strength is not None else (1.1 if night else 1.55))
    if plate:
        print('WARNING: window view plate views/%s.png missing (gitignored) - run tools/make_views.py; using old painted view' % plate)
    img = view_image(kind, night, seed=seed)
    arr = np.concatenate([img, np.ones(img.shape[:2] + (1,))], 2)[::-1]
    e = strength if strength is not None else (0.5 if night else 1.6)
    mm = MT.image_mat(key, arr, arr.shape[1], arr.shape[0], 0.9, alpha=False, emit=e)
    mm.name = key
    return mm


def no_shadow(ob):
    for a in ('visible_shadow',):
        try:
            setattr(ob, a, False)
        except Exception:
            pass
    return ob


# ------------------------------------------------------------------ walls with holes
def wall_with_holes(parent, name, length, height, holes, mat, thick=0.1, u0=None):
    """wall in the parent's local XZ plane, face at y=0, thickness towards +y. holes = [(u_centre, w, z0, z1)]"""
    u0 = -length / 2 if u0 is None else u0
    u1 = u0 + length
    cuts = sorted({u0, u1} | {h[0] - h[1] / 2 for h in holes} | {h[0] + h[1] / 2 for h in holes})
    cuts = [c for c in cuts if u0 <= c <= u1]
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a < 1e-4:
            continue
        mid = (a + b) / 2
        inside = [h for h in holes if h[0] - h[1] / 2 <= mid <= h[0] + h[1] / 2]
        spans = [(0.0, height)]
        for h in inside:
            ns = []
            for (s0, s1) in spans:
                if h[3] <= s0 or h[2] >= s1:
                    ns.append((s0, s1)); continue
                if h[2] > s0:
                    ns.append((s0, h[2]))
                if h[3] < s1:
                    ns.append((h[3], s1))
            spans = ns
        for (s0, s1) in spans:
            if s1 - s0 > 1e-4:
                G.box(parent, name, (b - a, thick, s1 - s0), mat, (mid, thick / 2, (s0 + s1) / 2))


class Room:
    def __init__(self, name, W=4.4, D=4.2, H=2.7, WY=1.5, wall=None, floor=None, ceiling='#e9dcc2',
                 walls=('back', 'left', 'right'), wall_mats=None, ceiling_on=True, floor_on=True):
        self.name, self.W, self.D, self.H, self.WY = name, W, D, H, WY
        self.R = G.root(name)
        self.x0, self.x1 = -W / 2, W / 2
        self.yf = WY - D                                           # front (camera side) of the room
        self.wall_mat = wall or MT.painted_wall('#c8774a')
        self.wall_mats = wall_mats or {}
        self.floor_mat = floor or floor_wood()
        self.ceiling = ceiling
        self.which = walls
        self.holes = {k: [] for k in ('back', 'left', 'right')}
        self.F = {}
        self.F['back'] = G.root(name + '_back', (0, WY, 0), 0)
        self.F['left'] = G.root(name + '_left', (self.x0, 0, 0), 90)
        self.F['right'] = G.root(name + '_right', (self.x1, 0, 0), -90)
        for f in self.F.values():
            f.parent = self.R
        self.ceiling_on = ceiling_on
        self.floor_on = floor_on
        self.lamps = []
        self.window_info = None
        self._built = False

    # u-range of each wall (local x)
    def span(self, wall):
        if wall == 'back':
            return (self.x0, self.x1)
        if wall == 'left':
            return (self.yf, self.WY)                             # local x = world y
        return (-self.WY, -self.yf)                               # right: local x = -world y

    def world(self, wall, u, off, z):
        """local wall coords -> world point (off = distance out from the wall into the room)"""
        if wall == 'back':
            return Vector((u, self.WY - off, z))
        if wall == 'left':
            return Vector((self.x0 + off, u, z))
        return Vector((self.x1 - off, -u, z))

    def build(self):
        """call once after all holes (windows/doors) are declared"""
        if self._built:
            return
        self._built = True
        for wname in ('back', 'left', 'right'):
            if wname not in self.which:
                continue
            a, b = self.span(wname)
            ext = 0.12
            mat = self.wall_mats.get(wname, self.wall_mat)
            wall_with_holes(self.F[wname], 'wall_' + wname, (b - a) + 2 * ext, self.H + 0.05, self.holes[wname], mat, u0=a - ext)
        if self.floor_on:
            G.box(self.R, 'floor', (self.W + 0.6, self.D + 3.0, 0.04), self.floor_mat, (0, self.WY - self.D / 2 - 1.0, -0.02))
        if self.ceiling_on:
            G.box(self.R, 'ceiling', (self.W + 0.6, self.D + 3.0, 0.06), m(self.ceiling, 0.95), (0, self.WY - self.D / 2 - 1.0, self.H + 0.03))
        return self

    # ------------------------------------------------ trims
    def baseboard(self, walls=None, h=0.11, colour=TRIM):
        for w in walls or self.which:
            a, b = self.span(w)
            segs = [(a, b)]
            for (uc, hw, z0, z1) in self.holes[w]:
                if z0 < 0.05:                                    # doors cut the baseboard
                    ns = []
                    for (s0, s1) in segs:
                        if uc + hw / 2 <= s0 or uc - hw / 2 >= s1:
                            ns.append((s0, s1)); continue
                        if uc - hw / 2 - 0.09 > s0:
                            ns.append((s0, uc - hw / 2 - 0.09))
                        if uc + hw / 2 + 0.09 < s1:
                            ns.append((uc + hw / 2 + 0.09, s1))
                    segs = ns
            for (s0, s1) in segs:
                L = s1 - s0
                G.box(self.F[w], 'baseboard', (L, 0.02, h), m(colour, 0.6), ((s0 + s1) / 2, -0.01, h / 2), bevel=0.003)
                G.box(self.F[w], 'baseboard_cap', (L, 0.028, 0.016), m(colour, 0.6), ((s0 + s1) / 2, -0.014, h), bevel=0.003)

    def crown(self, walls=None, colour=TRIM):
        for w in walls or self.which:
            a, b = self.span(w)
            G.box(self.F[w], 'crown', (b - a, 0.05, 0.07), m(colour, 0.6), ((a + b) / 2, -0.025, self.H - 0.035), bevel=0.006)
            G.box(self.F[w], 'crown_lip', (b - a, 0.075, 0.02), m(colour, 0.6), ((a + b) / 2, -0.0375, self.H - 0.08), bevel=0.004)

    def wainscot(self, colour='#3a2a22', h=0.95, kind='panel', walls=None, rail=TRIM):
        """lower wall band: 'panel' (raised panels), 'bead' (beadboard), 'flat' (paint band)"""
        for w in walls or self.which:
            a, b = self.span(w)
            segs = [(a, b)]
            for (uc, hw, z0, z1) in self.holes[w]:
                if z0 < h:
                    ns = []
                    for (s0, s1) in segs:
                        if uc + hw / 2 + 0.08 <= s0 or uc - hw / 2 - 0.08 >= s1:
                            ns.append((s0, s1)); continue
                        if uc - hw / 2 - 0.08 > s0:
                            ns.append((s0, uc - hw / 2 - 0.08))
                        if uc + hw / 2 + 0.08 < s1:
                            ns.append((uc + hw / 2 + 0.08, s1))
                    segs = ns
            if kind == 'bead':
                mat = MT.stripes(colour, TX._darker(colour, 0.86), freq=1 / 0.07, axis='X', width=0.88, name='bead_' + colour.lstrip('#'))
            else:
                mat = m(colour, 0.75)
            dark = m(TX._darker(colour, 0.8), 0.75)
            for (s0, s1) in segs:
                L = s1 - s0
                if L < 0.05:
                    continue
                G.box(self.F[w], 'wainscot', (L, 0.015, h), mat, ((s0 + s1) / 2, -0.0075, h / 2))
                G.box(self.F[w], 'chair_rail', (L, 0.04, 0.045), m(rail, 0.6), ((s0 + s1) / 2, -0.02, h + 0.01), bevel=0.005)
                if kind == 'panel':
                    n = max(1, int(L / 0.62)); pw = L / n
                    for i in range(n):
                        uc = s0 + pw * (i + 0.5)
                        G.box(self.F[w], 'panel', (pw - 0.14, 0.012, h - 0.3), dark, (uc, -0.017, h / 2 + 0.03), bevel=0.004)
                        G.box(self.F[w], 'panel_in', (pw - 0.2, 0.01, h - 0.36), mat, (uc, -0.022, h / 2 + 0.03), bevel=0.003)

    def border(self, mat, z, h=0.16, walls=None):
        """wallpaper border strip (nursery) at height z (bottom)"""
        for w in walls or self.which:
            a, b = self.span(w)
            G.box(self.F[w], 'border', (b - a, 0.006, h), mat, ((a + b) / 2, -0.003, z + h / 2))

    # ------------------------------------------------ openings
    def window(self, wall, u, z, w=1.0, h=1.15, view='garden', night=False, trim=TRIM, panes=(2, 2), curtain=None,
               curtain_kind='gingham', blinds=False, seed=0, sill_props=True, depth=0.16, view_dist=1.6):
        """window hole + casing + sash + sill; a painted view plane outside (casts no shadow so the sun comes in)"""
        self.holes[wall].append((u, w, z - h / 2, z + h / 2))
        ANCH_LOG.append(dict(kind='window', p=tuple(self.world(wall, u, 0.55, 0.0)), yaw=_FACE[wall], z=z, w=w))
        F = self.F[wall]; tm = m(trim, 0.6)
        vw, vh = w * 3.2, h * 3.2
        pl = G.plane(F, 'view', vw, vh, view_mat(view, night, seed), (u, view_dist, z + 0.15))
        no_shadow(pl)
        for sx in (-1, 1):
            G.box(F, 'casing', (0.075, 0.03, h + 0.15), tm, (u + sx * (w / 2 + 0.037), -0.015, z), bevel=0.004)
            G.box(F, 'jamb', (0.025, depth, h), tm, (u + sx * (w / 2 - 0.0125), depth / 2 - 0.01, z))
        G.box(F, 'head', (w + 0.22, 0.04, 0.09), tm, (u, -0.02, z + h / 2 + 0.07), bevel=0.004)
        G.box(F, 'head_cap', (w + 0.26, 0.06, 0.02), tm, (u, -0.025, z + h / 2 + 0.12), bevel=0.003)
        G.box(F, 'jamb_top', (w, depth, 0.025), tm, (u, depth / 2 - 0.01, z + h / 2 - 0.0125))
        G.box(F, 'sill', (w + 0.24, 0.14, 0.035), tm, (u, -0.05, z - h / 2 - 0.018), bevel=0.005)
        G.box(F, 'apron', (w + 0.1, 0.02, 0.08), tm, (u, -0.012, z - h / 2 - 0.08), bevel=0.003)
        sy = depth * 0.6                                         # sash plane inside the jamb
        nx, nz = panes
        G.box(F, 'sash_meet', (w, 0.035, 0.05), tm, (u, sy, z))
        for sx in (-1, 1):
            G.box(F, 'sash_side', (0.045, 0.03, h), tm, (u + sx * (w / 2 - 0.035), sy, z))
        G.box(F, 'sash_top', (w, 0.03, 0.045), tm, (u, sy, z + h / 2 - 0.035)); G.box(F, 'sash_bot', (w, 0.03, 0.06), tm, (u, sy, z - h / 2 + 0.04))
        for i in range(1, nx):
            G.box(F, 'muntin', (0.022, 0.02, h), tm, (u - w / 2 + w * i / nx, sy, z))
        for j in range(1, nz):
            if j * 2 != nz:
                G.box(F, 'muntin_h', (w, 0.02, 0.022), tm, (u, sy, z - h / 2 + h * j / nz))
        if blinds:
            for k in range(int(h / 0.05)):
                G.box(F, 'slat', (w - 0.04, 0.03, 0.006), m('#efe6d2', 0.6), (u, 0.01, z + h / 2 - 0.05 - k * 0.05), rot=(math.radians(35), 0, 0))
        if curtain:
            self.curtains(wall, u, z + h / 2 + 0.12, w + 0.5, h + 0.45, curtain, curtain_kind)
        self.window_info = (tuple(self.world(wall, u, -0.3, z)), tuple(self.world(wall, u, 1.0, z) - self.world(wall, u, 0.0, z)))
        return self.window_info

    def curtains(self, wall, u, ztop, w, h, col, kind='gingham', open_=0.62):
        F = self.F[wall]
        if kind == 'gingham':
            cm = MT.gingham('#f4efe4', col, freq=26.0, name='ging_' + col.lstrip('#'))
        elif kind == 'stripes':
            cm = MT.stripes('#f4efe4', col, freq=14.0, axis='X', name='cstripe_' + col.lstrip('#'))
        else:
            cm = MT.weave(col, 260.0, bump=0.12)
        G.rod(F, (u - w / 2 - 0.06, -0.12, ztop), (u + w / 2 + 0.06, -0.12, ztop), 0.012, MT.metal('#b08a4a', 0.4), 'curtain_rod', seg=10)
        for sx in (-1, 1):
            G.ball(F, 'finial', 0.025, MT.metal('#b08a4a', 0.4), (u + sx * (w / 2 + 0.07), -0.12, ztop), seg=10, rings=6)
            pw = w * (1 - open_) / 2 + 0.12
            cx = u + sx * (w / 2 - pw / 2 + 0.05)
            n = 5
            for k in range(n):                                   # folded panel: alternating pleats
                px = cx - pw / 2 + pw * (k + 0.5) / n
                G.box(F, 'curtain', (pw / n + 0.01, 0.035 if k % 2 else 0.02, h), cm, (px, -0.14 + (0.012 if k % 2 else 0), ztop - h / 2 - 0.02), bevel=0.006)
            G.box(F, 'tieback', (pw + 0.02, 0.05, 0.03), m(TX._darker(col, 0.8)), (cx, -0.15, ztop - h * 0.55), bevel=0.008)

    def door(self, wall, u, w=0.86, h=2.04, colour='#efe4cc', trim=TRIM, open_deg=0, beyond='hall', night=False,
             panels=4, knob='#c9a45a', glass=False, hinge=-1, beyond_col='#e8cf9e', beyond_light=True, slab=True):
        """interior/front door: hole, casing, panel slab (open_deg swings into the room around the hinge side),
        and a lit space behind (hall | outside | dark)"""
        self.holes[wall].append((u, w, -0.05, h))
        ANCH_LOG.append(dict(kind='door', p=tuple(self.world(wall, u, 0.55, 0.0)), yaw=_FACE[wall],
                             out=tuple(self.world(wall, u, -0.6, 0.0)), w=w))
        F = self.F[wall]; tm = m(trim, 0.6)
        for sx in (-1, 1):
            G.box(F, 'casing', (0.085, 0.035, h + 0.05), tm, (u + sx * (w / 2 + 0.042), -0.017, (h + 0.05) / 2), bevel=0.004)
            G.box(F, 'jamb', (0.02, 0.12, h), tm, (u + sx * (w / 2 - 0.01), 0.05, h / 2))
            G.box(F, 'plinth', (0.1, 0.045, 0.16), tm, (u + sx * (w / 2 + 0.042), -0.02, 0.08), bevel=0.003)
        G.box(F, 'head', (w + 0.24, 0.04, 0.11), tm, (u, -0.02, h + 0.055), bevel=0.004)
        G.box(F, 'jamb_top', (w, 0.12, 0.02), tm, (u, 0.05, h - 0.01))
        # slab, hinged at u + hinge*w/2, swinging into the room (towards -y local)
        hx = u + hinge * w / 2
        hr = G.root('door_hinge', (0, 0, 0)); parent_to(hr, F, (hx, 0.02, 0), 0)
        hr.rotation_euler = (0, 0, math.radians(open_deg) * (-hinge))
        sm = m(colour, 0.7); dk = m(TX._darker(colour, 0.85), 0.7)
        sx = -hinge
        if not slab:
            hr.scale = (0.0001, 0.0001, 0.0001); hr.location.z = -5
        G.box(hr, 'slab', (w - 0.01, 0.04, h - 0.01), sm, (sx * w / 2, 0, h / 2), bevel=0.004)
        rows = [(0.25, 0.62), (0.78, 0.62)] if panels == 4 else [(0.5, 1.2)]
        for (zf, ph) in rows:
            for cx in ((-0.2, 0.2) if panels == 4 else (0,)):
                pw = (w - 0.26) / (2 if panels == 4 else 1) - (0.04 if panels == 4 else 0)
                if glass and zf > 0.5:
                    gl = G.box(hr, 'door_glass', (pw, 0.045, ph * 0.8), m('#f6e2b0', 0.3), (sx * w / 2 + cx * w * 0.9, 0, h * zf))
                    continue
                G.box(hr, 'door_panel', (pw, 0.012, ph), dk, (sx * w / 2 + cx * w * 0.9, -0.022, h * zf), bevel=0.004)
                G.box(hr, 'door_panel_in', (pw - 0.05, 0.01, ph - 0.05), sm, (sx * w / 2 + cx * w * 0.9, -0.027, h * zf), bevel=0.003)
        km = MT.metal(knob, 0.35)
        kx = sx * (w - 0.08)
        G.cyl(hr, 'rose', 0.028, 0.01, km, (kx, -0.025, 0.98), rot=(math.radians(90), 0, 0), seg=14)
        G.ball(hr, 'knob', 0.03, km, (kx, -0.06, 0.98), seg=12, rings=8)
        G.rod(hr, (kx, -0.025, 0.98), (kx, -0.05, 0.98), 0.008, km, 'knob_neck', seg=8)
        if beyond == 'hall':
            hall = TX.plaster(beyond_col, amount=0.08)
            G.box(F, 'beyond_back', (w + 1.6, 0.05, h + 0.6), hall, (u, 1.5, (h + 0.6) / 2))
            G.box(F, 'beyond_side', (0.05, 1.36, h + 0.6), hall, (u - w / 2 - 0.5, 0.82, (h + 0.6) / 2))
            G.box(F, 'beyond_side2', (0.05, 1.36, h + 0.6), hall, (u + w / 2 + 0.5, 0.82, (h + 0.6) / 2))
            G.box(F, 'beyond_floor', (w + 1.6, 1.6, 0.02), floor_wood('#a87442', '#7c4f2c'), (u, 0.75, -0.008))
            G.box(F, 'beyond_base', (w + 1.6, 0.02, 0.1), tm, (u, 1.47, 0.05))
            fr = P2.frame2('beyond_frame', (0, 0, 0), 0, None, w_=0.3, h_=0.38, picture='flowers', seed=5)
            parent_to(fr, F, (u + 0.15, 1.47, 1.45))
            if beyond_light:
                if night:
                    G.point_light(F, 'beyond_lamp', (u + 0.2, 1.0, 2.2), 30, (1.0, 0.72, 0.45), 0.1)
                else:
                    G.area_light(F, 'beyond_sun', (u + 0.4, 0.8, h + 0.4), 140, 0.8, (1.0, 0.84, 0.62), rot=(math.radians(-30), 0, 0))
        elif beyond == 'outside':
            pl = G.plane(F, 'view', w * 3, h * 2.2, view_mat('street' if not night else 'garden', night), (u, 1.4, h * 0.75))
            no_shadow(pl)
        return hr

    # ------------------------------------------------ wall decor (u, z on a wall)
    def _on(self, wall, ob, u, z, off=0.0):
        return parent_to(ob, self.F[wall], (u, -off, z))

    def frame(self, wall, u, z, w=0.4, h=0.3, picture='landscape', moulding='#6a4024', seed=0, mat_border=True):
        fr = P2.frame2('frame', (0, 0, 0), 0, None, w_=w, h_=h, picture=picture, moulding=moulding, seed=seed, mat_border=mat_border)
        return self._on(wall, fr, u, z)

    def drawing(self, wall, u, z, seed=0, w=0.24, tilt=0.0):
        """kid crayon drawing taped to the wall"""
        img = TX.kid_drawing(seed)
        F = self.F[wall]
        mm = MT.image_mat('kid_draw_%d' % seed, img, img.shape[1], img.shape[0], 0.9, alpha=False)
        hgt = w * 256 / 192
        pl = G.plane(F, 'drawing', w, hgt, mm, (u, -0.004, z), rot=(0, math.radians(tilt), 0))
        for (dx, dz) in ((-w / 2 + 0.02, hgt / 2 - 0.01), (w / 2 - 0.02, hgt / 2 - 0.01)):
            G.box(F, 'tape', (0.05, 0.002, 0.018), m('#efe3b8', 0.6), (u + dx, -0.006, z + dz), rot=(0, math.radians(20 if dx < 0 else -20), 0))
        return pl

    def clock(self, wall, u, z, r=0.15, rim='#6a4024', hour=4.0, minute=10.0):
        P2.wall_clock2(self.F[wall], u, z, 0.0, r=r, rim=rim, hour=hour, minute=minute)

    def switch(self, wall, u, z=1.15):
        P2.switch2(self.F[wall], u, z, 0.0)

    def outlet(self, wall, u, z=0.3):
        P2.outlet2(self.F[wall], u, z, 0.0)

    def shelf(self, wall, u, z, w=0.8, books=6, seed=3, wood_='#7a4a2a'):
        sh = P2.wall_shelf2('shelf', (0, 0, 0), 0, None, w=w, books=books, seed=seed, wood=wood_)
        return self._on(wall, sh, u, z)

    def sconce(self, wall, u, z, on=True, power=14, shade='#f0dfbd'):
        sc = P.wall_lamp('sconce', (0, 0, 0), 0, None, on=on, power=power, shade=shade)
        if on:
            self.lamps.append(self.world(wall, u, 0.16, z))
        return self._on(wall, sc, u, z)

    def mirror(self, wall, u, z, w=0.5, h=0.75, frame='#b08a4a', oval=False):
        P2.mirror2(self.F[wall], u, z, 0.0, w=w, h=h, frame=frame, oval=oval)

    def poster(self, wall, u, z, w=0.42, h=0.58, kind='planet', seed=0, pins=True):
        img = poster_image(kind, seed)
        mm = MT.image_mat('poster_%s_%d' % (kind, seed), img, img.shape[1], img.shape[0], 0.9, alpha=False)
        G.plane(self.F[wall], 'poster', w, h, mm, (u, -0.004, z))
        if pins:
            for dx in (-w / 2 + 0.025, w / 2 - 0.025):
                G.ball(self.F[wall], 'pin', 0.008, m('#c4322a', 0.5), (u + dx, -0.008, z + h / 2 - 0.025), seg=8, rings=4)

    def board(self, wall, u, z, w=0.9, h=0.6, kind='cork', notes=8, seed=1):
        """cork board with pinned notes, or a chalk/white board"""
        F = self.F[wall]; rnd = random.Random(seed)
        fm = wood('#8a5a34', 2)
        surf = {'cork': MT.weave('#b98a5a', 400.0, bump=0.3), 'chalk': m('#2f4a3c', 0.9), 'white': m('#f2efe6', 0.4)}[kind]
        G.box(F, 'board', (w, 0.02, h), surf, (u, -0.012, z))
        for (dx, dz, ww, hh) in ((0, h / 2, w + 0.05, 0.025), (0, -h / 2, w + 0.05, 0.025), (w / 2, 0, 0.025, h), (-w / 2, 0, 0.025, h)):
            G.box(F, 'board_frame', (ww, 0.035, hh), fm, (u + dx, -0.018, z + dz), bevel=0.003)
        if kind == 'cork':
            cols = ['#f6e27a', '#f2b6c4', '#9fd0e8', '#fbf8f1', '#bfe3a8']
            for i in range(notes):
                nx = u + rnd.uniform(-w / 2 + 0.08, w / 2 - 0.08); nz = z + rnd.uniform(-h / 2 + 0.08, h / 2 - 0.08)
                G.box(F, 'note', (0.08, 0.002, 0.08 if i % 3 else 0.11), m(rnd.choice(cols), 0.8), (nx, -0.024, nz), rot=(0, math.radians(rnd.uniform(-8, 8)), 0))
                G.ball(F, 'pin', 0.007, m(rnd.choice(['#c4322a', '#2f6b9a', '#e8b23a']), 0.5), (nx, -0.028, nz + 0.03), seg=8, rings=4)
        elif kind == 'chalk':
            G.box(F, 'ledge', (w, 0.05, 0.02), fm, (u, -0.03, z - h / 2 - 0.01))
            for k in range(3):
                G.box(F, 'chalk_line', (rnd.uniform(0.2, 0.5), 0.002, 0.012), m('#e9e6dc', 0.9), (u - 0.15 + k * 0.05, -0.023, z + 0.15 - k * 0.12))
        else:
            G.box(F, 'ledge', (w, 0.05, 0.02), m('#b9bcc0', 0.5), (u, -0.03, z - h / 2 - 0.01))
            for k in range(3):
                G.box(F, 'marker_line', (rnd.uniform(0.2, 0.5), 0.002, 0.012), m(['#2f6b9a', '#c4322a', '#2f7a46'][k], 0.9), (u - 0.15 + k * 0.05, -0.023, z + 0.15 - k * 0.12))

    def calendar(self, wall, u, z):
        F = self.F[wall]
        G.box(F, 'cal_top', (0.28, 0.006, 0.2), MT.image_mat('cal_pic', _calpic(), 64, 48, 0.9, alpha=False), (u, -0.004, z + 0.11))
        G.box(F, 'cal_grid', (0.28, 0.006, 0.22), MT.image_mat('cal_grid', _calgrid(), 64, 48, 0.9, alpha=False), (u, -0.004, z - 0.11))
        G.ball(F, 'cal_nail', 0.006, m('#5a4a3a'), (u, -0.008, z + 0.22), seg=6, rings=4)

    def gallery(self, wall, u, z, seed=0, n=4, spread=1.0, pictures=('family', 'landscape', 'flowers', 'sunset'), moulding='#6a4024'):
        """a tidy cluster of frames around (u, z): sizes vary, edges aligned on a grid (not random clutter)"""
        layouts = [[(-0.28, 0.16, 0.34, 0.26), (0.18, 0.2, 0.3, 0.38), (-0.3, -0.2, 0.28, 0.34), (0.16, -0.22, 0.36, 0.26)],
                   [(-0.36, 0.0, 0.3, 0.4), (0.06, 0.13, 0.36, 0.26), (0.06, -0.17, 0.36, 0.24), (0.42, 0.0, 0.22, 0.3)]]
        lay = layouts[seed % 2][:n]
        for i, (dx, dz, w, h) in enumerate(lay):
            pic = pictures[(i + seed) % len(pictures)]
            if pic == 'drawing':
                self.drawing(wall, u + dx * spread, z + dz, seed=seed * 7 + i, w=w * 0.85)
            else:
                self.frame(wall, u + dx * spread, z + dz, w=w, h=h, picture=pic, seed=seed * 10 + i, moulding=moulding if i % 2 == 0 else '#2b2522')

    def hooks(self, wall, u, z, n=3, coats=('#c4532f', '#3f6b9a', '#e8b23a')):
        hk = P2.coat_hooks2('hooks', (0, 0, 0), 0, None, w=0.25 * n + 0.2, coats=coats)
        return self._on(wall, hk, u, z)

    # ------------------------------------------------ floor furniture against a wall
    def place(self, wall, ob, u, off, rot=0.0, z=0.0):
        """put a prop root (built facing -Y) against a wall: u along the wall, off = distance of its centre from the wall"""
        return parent_to(ob, self.F[wall], (u, -off, z), rot)


# ------------------------------------------------------------------ small images
def _calpic():
    a = np.ones((48, 64, 4)); a[..., :3] = _rgb('#8fbfe6'); a[30:, :, :3] = _rgb('#6a9a4e')
    a[10:20, 40:50, :3] = _rgb('#f6e27a'); return a


def _calgrid():
    a = np.ones((48, 64, 4)); a[..., :3] = _rgb('#fbf8f1')
    a[4:9, :, :3] = _rgb('#c4322a')
    for k in range(0, 64, 9):
        a[10:, k:k + 1, :3] = _rgb('#9a9086')
    for k in range(10, 48, 8):
        a[k:k + 1, :, :3] = _rgb('#9a9086')
    a[27:33, 20:27, :3] = _rgb('#f2b6c4'); return a


def poster_image(kind='planet', seed=0, W=192, H=264):
    rnd = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    pal = {'planet': ('#1f2a52', '#e9573f', '#f6c453'), 'band': ('#c4322a', '#f6e7c8', '#2b2522'), 'dino': ('#7ab8a0', '#3f6b45', '#f6e7c8'),
           'alphabet': ('#f6e7c8', '#c4322a', '#2f6b9a'), 'map': ('#9fd0e8', '#7aa64e', '#e9c46a'), 'food': ('#f6e7c8', '#c4532f', '#3f7a46'),
           'sport': ('#2f6b9a', '#f6e7c8', '#e8b23a'), 'heart': ('#f2b6c4', '#c4322a', '#fbf8f1'), 'rainbow': ('#fbf8f1', '#e9573f', '#2f6b9a'),
           'safety': ('#f6e7c8', '#2f7a46', '#c4322a'), 'menu': ('#2b2522', '#f6e7c8', '#e8b23a'), 'body': ('#f6efe2', '#c4532f', '#3f6b9a')}
    bg, c1, c2 = (_rgb(c) for c in pal.get(kind, pal['planet']))
    img = np.ones((H, W, 4)); img[..., :3] = bg
    if kind == 'planet':
        for _ in range(40):
            img[rnd.integers(0, H), rnd.integers(0, W), :3] = 1
        img[((xx - W * 0.5) ** 2 + (yy - H * 0.45) ** 2) < (W * 0.28) ** 2, :3] = c1
        ring = np.abs(((xx - W * 0.5) / 1.0) ** 2 + ((yy - H * 0.45) * 3.2) ** 2 - (W * 0.42) ** 2) < W * 9
        img[ring, :3] = c2
    elif kind in ('band', 'sport', 'menu', 'safety', 'food'):
        img[int(H * 0.08):int(H * 0.22), int(W * 0.1):int(W * 0.9), :3] = c1
        img[((xx - W * 0.5) ** 2 + (yy - H * 0.55) ** 2) < (W * 0.25) ** 2, :3] = c2
        for k in range(3):
            img[int(H * (0.8 + k * 0.05)):int(H * (0.82 + k * 0.05)), int(W * 0.15):int(W * 0.85), :3] = c1
    elif kind == 'dino':
        img[int(H * 0.75):, :, :3] = c1
        img[((xx - W * 0.45) / 1.6) ** 2 + (yy - H * 0.55) ** 2 < (W * 0.2) ** 2, :3] = c1 * 0.8
        img[(np.abs(xx - W * 0.72) < W * 0.05) & (yy > H * 0.25) & (yy < H * 0.55), :3] = c1 * 0.8
        img[((xx - W * 0.75) ** 2 + (yy - H * 0.25) ** 2) < (W * 0.07) ** 2, :3] = c1 * 0.8
    elif kind == 'alphabet':
        cols = [_rgb(c) for c in ('#c4322a', '#2f6b9a', '#e8b23a', '#3f7a46', '#7a3b52')]
        for i in range(4):
            for j in range(3):
                img[int(H * (0.08 + i * 0.22)):int(H * (0.25 + i * 0.22)), int(W * (0.08 + j * 0.3)):int(W * (0.32 + j * 0.3)), :3] = cols[(i + j) % 5]
    elif kind == 'map':
        for _ in range(6):
            cx, cy, r = rnd.uniform(0.1, 0.9) * W, rnd.uniform(0.1, 0.9) * H, rnd.uniform(0.08, 0.2) * W
            img[((xx - cx) ** 2 + ((yy - cy) * 1.4) ** 2) < r * r, :3] = c1
    elif kind == 'heart':
        x, y = (xx - W / 2) / (W * 0.3), -(yy - H * 0.45) / (W * 0.3)
        img[(x * x + y * y - 1) ** 3 - x * x * y ** 3 < 0, :3] = c1
    elif kind == 'rainbow':
        r = np.sqrt((xx - W / 2) ** 2 + (yy - H * 0.75) ** 2)
        for k, c in enumerate(('#e9573f', '#e8b23a', '#f6e27a', '#7aa64e', '#2f6b9a', '#7a3b52')):
            img[(r > W * (0.42 - k * 0.05)) & (r < W * (0.47 - k * 0.05)) & (yy < H * 0.75), :3] = _rgb(c)
    elif kind == 'body':
        img[((xx - W * 0.5) ** 2 + (yy - H * 0.2) ** 2) < (W * 0.1) ** 2, :3] = c1
        img[(np.abs(xx - W * 0.5) < W * 0.12) & (yy > H * 0.3) & (yy < H * 0.62), :3] = c2
        img[(np.abs(xx - W * 0.44) < W * 0.04) & (yy > H * 0.62) & (yy < H * 0.9), :3] = c2
        img[(np.abs(xx - W * 0.56) < W * 0.04) & (yy > H * 0.62) & (yy < H * 0.9), :3] = c2
    img[:6, :, :3] *= 0.9; img[-6:, :, :3] *= 0.9
    return img[::-1]


# ------------------------------------------------------------------ small props (surface dressing)
def vase_flowers(name, loc, coll=None, vase='#3f6b9a', flowers=('#e9573f', '#f6c453', '#f2b6c4'), n=5, seed=0):
    R = G.root(name, loc, 0, coll); rnd = random.Random(seed)
    G.cyl(R, 'vase', 0.05, 0.16, m(vase, 0.6), (0, 0, 0), r2=0.035, seg=16)
    for i in range(n):
        a = i * 2 * math.pi / n + rnd.uniform(-0.3, 0.3); r = rnd.uniform(0.02, 0.07)
        top = (math.cos(a) * r, math.sin(a) * r, 0.3 + rnd.uniform(-0.03, 0.05))
        G.rod(R, (0, 0, 0.15), top, 0.004, m('#4f7a3a'), 'stem', seg=5)
        G.ball(R, 'bloom', 0.026, m(flowers[i % len(flowers)], 0.8), top, seg=8, rings=6)
    for a in (0.6, 2.6):
        G.ball(R, 'leaf', 0.03, m('#4f7a3a'), (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.2), scale=(1, 0.4, 0.25), seg=8, rings=4)
    return R


def candle(name, loc, coll=None, col='#f2e8d2', h=0.12, lit=False):
    R = G.root(name, loc, 0, coll)
    G.cyl(R, 'holder', 0.04, 0.015, MT.metal('#b08a4a', 0.4), (0, 0, 0), seg=14)
    G.cyl(R, 'candle', 0.018, h, m(col, 0.7), (0, 0, 0.015), seg=12)
    if lit:
        G.ball(R, 'flame', 0.009, MT.emission('#ffcf7a', 12), (0, 0, 0.015 + h + 0.014), scale=(1, 1, 1.8), seg=8, rings=6)
        G.point_light(R, name + '_l', (0, 0, h + 0.05), 3, (1.0, 0.7, 0.4), 0.02)
    return R


def jar(name, loc, coll=None, col='#e9c46a', lid='#c4532f', h=0.14, r=0.045):
    R = G.root(name, loc, 0, coll)
    G.cyl(R, 'jar', r, h, m(col, 0.6), (0, 0, 0), seg=16)
    G.cyl(R, 'lid', r * 1.05, 0.025, m(lid, 0.6), (0, 0, h), seg=16)
    return R


def basket(name, loc, coll=None, col='#b98a4a', w=0.36, d=0.26, h=0.18, fill=None):
    R = G.root(name, loc, 0, coll)
    mm = MT.weave(col, 120.0, bump=0.4)
    G.box(R, 'basket', (w, d, h), mm, (0, 0, h / 2), bevel=0.015)
    G.box(R, 'rim', (w + 0.01, d + 0.01, 0.02), m(TX._darker(col, 0.8)), (0, 0, h), bevel=0.006)
    if fill:
        for i, c in enumerate(fill):
            G.ball(R, 'thing', 0.06, m(c), (-w / 3 + i * w / 3, 0, h), seg=10, rings=6)
    return R


def standing_frame(name, loc, rot=0, coll=None, picture='family', seed=0, w=0.14, h=0.18):
    R = G.root(name, loc, rot, coll)
    fm = wood('#6a4024', 1)
    G.box(R, 'sframe', (w + 0.03, 0.02, h + 0.03), fm, (0, 0, (h + 0.03) / 2), rot=(math.radians(-10), 0, 0), bevel=0.003)
    img = P._paint(picture, 96, int(96 * h / w), seed)
    G.plane(R, 'spic', w, h, MT.image_mat('spic_%s_%d' % (picture, seed), img, img.shape[1], img.shape[0], 0.9, alpha=False),
            (0, -0.012, (h + 0.03) / 2 + 0.002), rot=(math.radians(-10), 0, 0))
    return R


def radio(name, loc, rot=0, coll=None, col='#c4532f'):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'radio', (0.26, 0.1, 0.15), m(col, 0.7), (0, 0, 0.075), bevel=0.012)
    G.cyl(R, 'speaker', 0.045, 0.01, MT.weave('#3a302a', 300.0), (-0.06, -0.05, 0.075), rot=(math.radians(90), 0, 0), seg=16)
    G.box(R, 'dial', (0.08, 0.01, 0.04), m('#f2e8d2', 0.6), (0.06, -0.05, 0.09))
    G.cyl(R, 'knob', 0.012, 0.015, m('#2b2522'), (0.06, -0.055, 0.045), rot=(math.radians(90), 0, 0), seg=10)
    G.rod(R, (0.1, 0.02, 0.15), (0.16, 0.04, 0.32), 0.003, MT.metal('#b9bcc0'), 'antenna', seg=5)
    return R


def stack_books(name, loc, rot=0, coll=None, n=3, seed=0):
    R = G.root(name, loc, rot, coll); rnd = random.Random(seed); z = 0
    cols = ['#b8322a', '#2f4f6f', '#e9c46a', '#5c8f55', '#7a3b52', '#efe3c8']
    for i in range(n):
        t = rnd.uniform(0.025, 0.045)
        G.box(R, 'book', (rnd.uniform(0.17, 0.24), rnd.uniform(0.13, 0.17), t), m(rnd.choice(cols), 0.8), (rnd.uniform(-0.01, 0.01), 0, z + t / 2),
              rot=(0, 0, math.radians(rnd.uniform(-10, 10))), bevel=0.003)
        z += t
    return R


def table_lamp(name, loc, coll=None, body='#3f6b45', shade='#f3e6c9', on=True, power=16, lamps=None):
    R = P.table_lamp(name, loc, 0, coll, body=body, shade=shade, on=on, power=power)
    if on and lamps is not None:
        lamps.append(Vector(loc) + Vector((0, 0, 0.35)))
    return R


def plant(name, loc, coll=None, size=1.0, pot='#c4532f', seed=2):
    return P.plant(name, loc, 0, coll, size=size, pot=pot, seed=seed)


def rug(name, loc, rot=0, coll=None, w=1.6, d=1.1, kind='diamond', cols=('#7a2a2e', '#e9c46a', '#2f4f6f', '#3a2030')):
    if kind == 'braided':
        bc = cols if len(cols) >= 5 else ('#8a5a3e', '#d9bf8f', '#5f7a62', '#c98a5a', '#e9dcc0')
        return P.rug_braided(name, loc, rot, coll, rx=w / 2, ry=d / 2, cols=bc)
    R = G.root(name, loc, rot, coll)
    if kind == 'diamond':
        mm = TX.rug_diamond(*cols, size=(w, d), name='rugd_%s_%d' % (cols[0].lstrip('#'), int(w * 100)))
    else:
        mm = TX.rug_stripes(cols, size=(w, d), name='rugs_%s_%d' % (cols[0].lstrip('#'), int(w * 100)))
    G.box(R, 'rug', (w, d, 0.012), mm, (0, 0, 0.006))
    for sx in (-1, 1):
        for k in range(int(d / 0.03)):
            G.box(R, 'fringe', (0.04, 0.006, 0.003), m('#efe6d2', 0.9), (sx * (w / 2 + 0.02), -d / 2 + 0.015 + k * 0.03, 0.002))
    return R


def toys(name, loc, rot=0, coll=None, which=('truck', 'bear', 'ball', 'blocks', 'duck')):
    return P.toys(name, loc, rot, coll, which=which)


def mug(name, loc, col='#c4532f'):
    return P.mug(name, loc, 0, None, col=col)


def lamp_bulb_world(R):
    return R


# ------------------------------------------------------------------ cast: two kit characters for scale
CAST = {
    'dad': dict(kind='man', hair='short', outfit='tartan_shirt', skin='tan', colors=dict(tartan_base='#1f4a2c', bottom='#3f5a86', shoes='dark'), hair_col='dark_brown'),
    'mom': dict(kind='woman', hair='bun', outfit='sweater', skin='light', colors=dict(top='#c4532f', print='none', bottom='#3f5a86', shoes='dark'), hair_col='brown'),
    'boy': dict(kind='kid', hair='short', outfit='tshirt', skin='tan', colors=dict(top='#3f7fc8', print='none', bottom='#2a3550', shoes='kid', shoe='#f2efe8'), hair_col='black'),
    'girl': dict(kind='kid', hair='pigtails', outfit='sweater', skin='light', colors=dict(top='#c8261e', print='star', print_col='#f4efe6', bottom='#b8c0cc', shoes='kid', shoe='#d9a52a', tie='#e8b23a'), hair_col='brown'),
    'teen': dict(kind='teen', hair='short', outfit='hoodie', skin='olive', colors=dict(top='#3f6b45', bottom='#2a3550', shoes='kid', shoe='#f2efe8'), hair_col='dark_brown'),
    'teen_girl': dict(kind='teen', hair='ponytail', outfit='sweater', skin='brown', colors=dict(top='#5a2f9a', print='none', bottom='#3f5a86', shoes='kid', shoe='#f2efe8'), hair_col='black'),
    'grandma': dict(kind='grandma', hair='bun', outfit='cardigan', skin='light', colors=dict(top='#8a4fb0', bottom='#6b4a2e', shoes='dark'), hair_col='white', glasses=True),
    'grandpa': dict(kind='grandpa', hair='bald_fringe', outfit='sweater', skin='tan', colors=dict(top='#3f6b45', print='none', bottom='#6b4a2e', shoes='dark'), hair_col='gray', glasses=True),
    'toddler': dict(kind='toddler', hair='curly', outfit='overalls', skin='tan', colors=dict(top='#e8b23a', bottom='#3f5a86', shoes='kid', shoe='#c8261e'), hair_col='brown'),
    'baby': dict(kind='baby', hair='baby', outfit='onesie', skin='light', colors=dict(top='#f2b6c4'), hair_col='brown'),
    'kid_pj': dict(kind='kid', hair='short', outfit='pajamas', skin='tan', colors=dict(pj1='#3f6b9a', pj2='#f2efe8', shoes='socks', sock='#efe6d2'), hair_col='black'),
    'girl_pj': dict(kind='kid', hair='bob', outfit='pajamas', skin='light', colors=dict(pj1='#f2b6c4', pj2='#fbf8f1', shoes='socks', sock='#efe6d2'), hair_col='auburn'),
    'kid_winter': dict(kind='kid', hair='short', outfit='puffer', skin='tan', colors=dict(top='#c8261e', bottom='#2a3550', shoes='kid', shoe='#2b2522'), hair_col='black', wear=('beanie', 'scarf', 'mittens')),
    'dad_winter': dict(kind='man', hair='short', outfit='puffer', skin='tan', colors=dict(top='#2a3550', bottom='#3f5a86', shoes='dark'), hair_col='dark_brown', wear=('beanie', 'scarf')),
    'nurse': dict(kind='woman', hair='ponytail', outfit='tshirt', skin='brown', colors=dict(top='#5fa8a0', print='none', bottom='#5fa8a0', shoes='kid', shoe='#f2efe8'), hair_col='black'),
    'doctor': dict(kind='man', hair='short', outfit='cardigan', skin='light', colors=dict(top='#f2efe8', bottom='#2a3550', shoes='dark'), hair_col='brown', glasses=True),
    'clerk': dict(kind='teen', hair='ponytail', outfit='tshirt', skin='tan', colors=dict(top='#c4322a', print='none', bottom='#2a3550', shoes='dark'), hair_col='dark_brown', wear=('cap',)),
    'teacher': dict(kind='woman', hair='bob', outfit='cardigan', skin='olive', colors=dict(top='#3f6b45', bottom='#6b4a2e', shoes='dark'), hair_col='auburn', glasses=True),
}


def person(who, loc, yaw=0.0, expr="soft", name=None, **over):
    """kit character; OFF unless env PEOPLE=1 (Liyams Dec 8: rooms only, people only when needed)"""
    ANCH_LOG.append(dict(kind='stand', p=(loc[0], loc[1], 0.0), yaw=float(yaw), who=who))
    if os.environ.get("PEOPLE", "0") != "1":
        return None
    import people as PP, pose as PO
    from palette import SKIN, HAIR
    c = dict(CAST[who]); c.update(over)
    kw = dict(kind=c['kind'], hair=c['hair'], outfit=c['outfit'], skin=SKIN.get(c['skin'], c['skin']), colors=dict(c['colors']),
              hair_col=HAIR.get(c['hair_col'], c['hair_col']), expr=expr, loc=loc, yaw_deg=yaw)
    if c.get('glasses'):
        kw['glasses'] = True
    if c.get('wear'):
        kw['wear'] = tuple(c['wear'])
    p = PP.build_person(name or who, **kw)
    PO.relax(p)
    return p


def sit(p, seat, yaw=0.0):
    ANCH_LOG.append(dict(kind='seat', p=tuple(seat), yaw=float(yaw)))
    if p is None:
        return
    import motions as MO
    MO.sit_chair(p, 1, seat, yaw=yaw, dur=1)


def look(p, pt):
    if p is None:
        return
    import motions as MO
    MO.look_at(p, 1, pt, dur=1)


def finish_pose():
    bpy.context.scene.frame_set(3)


def camera(loc, aim, lens=30, fstop=4.0, focus=None):
    import render_util as RU
    return RU.camera(loc, aim, lens=lens, fstop=fstop, focus=focus or aim)


# ------------------------------------------------------------------ furniture made for rooms_v2
def bookcase(name, loc=(0, 0, 0), rot=0, coll=None, w=0.8, h=1.9, d=0.32, wood_='#7a4a2a', shelves=5, seed=0, extras=True):
    """open bookcase facing -Y: carcass with shelf lips, rows of books (some leaning), a plant / frame / box per row"""
    R = G.root(name, loc, rot, coll); wm = wood(wood_, seed); rnd = random.Random(seed)
    t = 0.025
    for sx in (-1, 1):
        G.box(R, 'side', (t, d, h), wm, (sx * (w / 2 - t / 2), 0, h / 2), bevel=0.003)
    G.box(R, 'top', (w + 0.03, d + 0.02, t), wm, (0, -0.01, h - t / 2), bevel=0.004)
    G.box(R, 'back', (w - 2 * t, 0.012, h - 0.1), m(TX._darker(wood_, 0.7)), (0, d / 2 - 0.006, h / 2 + 0.03))
    G.box(R, 'kick', (w - 2 * t, 0.02, 0.08), wm, (0, -d / 2 + 0.03, 0.04))
    cols = ['#b8322a', '#c94a3c', '#2f4f6f', '#e9c46a', '#5c8f55', '#efe3c8', '#7a3b52', '#c4532f', '#3f6b45']
    sh = (h - 0.12) / shelves
    for i in range(shelves):
        z = 0.08 + i * sh
        G.box(R, 'shelf', (w - 2 * t, d - 0.02, t), wm, (0, 0, z + t / 2), bevel=0.003)
        if i == shelves:
            continue
        x = -w / 2 + t + 0.02; stop = w / 2 - t - (0.2 if (extras and i % 2 == 0) else 0.02)
        while x < stop:
            bt = rnd.uniform(0.025, 0.045); bh = min(sh - 0.05, rnd.uniform(0.17, 0.26))
            if rnd.random() < 0.08 and x + bh < stop:              # one leaning book now and then
                G.box(R, 'book', (bt, d * 0.7, bh), m(rnd.choice(cols), 0.8), (x + 0.04, -0.02, z + t + bh / 2 - 0.02), rot=(0, math.radians(-18), 0), bevel=0.003)
                x += 0.08; continue
            G.box(R, 'book', (bt, d * 0.7, bh), m(rnd.choice(cols), 0.8), (x + bt / 2, -0.02, z + t + bh / 2), bevel=0.003)
            G.box(R, 'band', (bt + 0.001, 0.002, 0.012), m('#e9d9a8', 0.7), (x + bt / 2, -0.02 - d * 0.35 - 0.001, z + t + bh * 0.78))
            x += bt + 0.004
        if extras and i % 2 == 0 and i < shelves - 1:
            ex = w / 2 - t - 0.1
            k = (i // 2 + seed) % 3
            if k == 0:
                P.plant('shelf_plant', (ex, -0.02, z + t), 0, None, size=0.45, pot='#c4532f', seed=i).parent = R
            elif k == 1:
                standing_frame('shelf_frame', (ex, -0.02, z + t), 0, None, picture='family', seed=i).parent = R
            else:
                G.box(R, 'shelf_box', (0.15, 0.15, 0.11), m('#c79a62', 0.8), (ex, -0.02, z + t + 0.055), bevel=0.006)
    return R


def coffee_table(name, loc=(0, 0, 0), rot=0, coll=None, w=1.0, d=0.55, h=0.42, wood_='#6a4024'):
    R = G.root(name, loc, rot, coll); wm = wood(wood_, 3)
    G.box(R, 'top', (w, d, 0.04), wm, (0, 0, h - 0.02), bevel=0.006)
    G.box(R, 'apron', (w - 0.08, d - 0.08, 0.06), wm, (0, 0, h - 0.07), bevel=0.003)
    G.box(R, 'low_shelf', (w - 0.1, d - 0.1, 0.02), wm, (0, 0, 0.1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(R, 'leg', (0.045, 0.045, h - 0.04), wm, (sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), (h - 0.04) / 2), bevel=0.004)
    for k, c in enumerate(('#c4532f', '#2f4f6f', '#e9c46a')):
        G.box(R, 'magazine', (0.24, 0.3, 0.008), m(c, 0.8), (-w / 4 + k * 0.02, 0.01 * k, 0.115 + k * 0.009), rot=(0, 0, math.radians(8 * k - 6)))
    return R


def radiator(name, loc=(0, 0, 0), rot=0, coll=None, w=0.9, h=0.6, col='#efe4cc'):
    R = G.root(name, loc, rot, coll); mm = m(col, 0.55)
    n = int(w / 0.06)
    for i in range(n):
        G.box(R, 'fin', (0.045, 0.1, h), mm, (-w / 2 + 0.03 + i * w / n, 0, h / 2 + 0.1), bevel=0.012, seg=2)
    G.rod(R, (-w / 2, 0, 0.14), (w / 2, 0, 0.14), 0.012, mm, 'pipe', seg=8)
    for sx in (-1, 1):
        G.box(R, 'foot', (0.05, 0.12, 0.1), mm, (sx * (w / 2 - 0.08), 0, 0.05))
    return R


def throw_blanket(name, loc, rot=0, coll=None, col='#e9c46a', w=0.5, d=0.6):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'throw', (w, d, 0.03), MT.knit(col), (0, 0, 0.015), rot=(0, math.radians(4), 0), bevel=0.012)
    for k in range(int(w / 0.03)):
        G.box(R, 'tassel', (0.006, 0.04, 0.004), m(col), (-w / 2 + 0.015 + k * 0.03, -d / 2 - 0.02, 0.01))
    return R


def checker(c1, c2, size=0.3):
    return P2._checker(c1, c2, size)


def bunting(R_parent, p0, p1, n=11, cols=('#c4322a', '#e9c46a', '#2f6b9a', '#3f7a46', '#f2b6c4'), droop=0.12):
    """string of triangle flags between two world points"""
    pts = G.sag(Vector(p0), Vector(p1), n + 1, droop)
    G.tube(None, [tuple(p) for p in pts], 0.003, m('#efe6d2'), 'bunting_string')
    for i in range(n):
        a, b = Vector(pts[i]), Vector(pts[i + 1]); c = (a + b) / 2
        d = (b - a); ang = math.atan2(d.y, d.x)
        me = bpy.data.meshes.new('flag'); L = d.length * 0.45
        me.from_pydata([(-L, 0, 0), (L, 0, 0), (0, 0, -L * 1.6)], [], [(0, 1, 2)])
        ob = bpy.data.objects.new('flag', me); bpy.context.scene.collection.objects.link(ob)
        ob.location = c; ob.rotation_euler = (0, 0, ang)
        me.materials.append(m(cols[i % len(cols)], 0.85))


def bench(name, loc=(0, 0, 0), rot=0, coll=None, w=1.1, wood_='#8a5530', cushion='#2f4f55', cubbies=True):
    R = G.root(name, loc, rot, coll); wm = wood(wood_, 5)
    G.box(R, 'seat', (w, 0.4, 0.04), wm, (0, 0, 0.44), bevel=0.004)
    for sx in (-1, 1):
        G.box(R, 'side', (0.03, 0.38, 0.42), wm, (sx * (w / 2 - 0.015), 0, 0.21), bevel=0.003)
    G.box(R, 'cushion', (w - 0.08, 0.36, 0.06), MT.weave(cushion, 200.0), (0, 0, 0.49), bevel=0.02, seg=2)
    if cubbies:
        n = 3
        G.box(R, 'shelf', (w - 0.06, 0.36, 0.02), wm, (0, 0, 0.12))
        for i in range(1, n):
            G.box(R, 'divider', (0.02, 0.36, 0.3), wm, (-w / 2 + w * i / n, 0, 0.28))
        sc = ['#c4532f', '#2f4f6f', '#e9c46a', '#3f7a46', '#7a3b52', '#2b2522']
        for i in range(n):
            cx = -w / 2 + w * (i + 0.5) / n
            for k in (-1, 1):                                   # a pair of shoes per cubby
                G.box(R, 'shoe', (0.08, 0.22, 0.07), m(sc[(i * 2 + (k > 0)) % len(sc)], 0.7), (cx + k * 0.06, -0.02, 0.17), bevel=0.025, seg=2)
    return R


def shoes_pair(name, loc, rot=0, coll=None, col='#c4532f', size=1.0):
    R = G.root(name, loc, rot, coll)
    for k in (-1, 1):
        G.box(R, 'shoe', (0.09 * size, 0.24 * size, 0.08 * size), m(col, 0.7), (k * 0.06 * size, 0, 0.04 * size), rot=(0, 0, math.radians(k * 6)), bevel=0.03 * size, seg=2)
        G.box(R, 'sole', (0.095 * size, 0.245 * size, 0.02 * size), m('#f2efe8', 0.7), (k * 0.06 * size, 0, 0.01 * size), rot=(0, 0, math.radians(k * 6)), bevel=0.006)
    return R


def umbrella_stand(name, loc, coll=None):
    R = G.root(name, loc, 0, coll)
    G.cyl(R, 'stand', 0.12, 0.5, m('#2f4f55', 0.7), (0, 0, 0), seg=18, cap=True)
    for k, (c, a) in enumerate((('#c4322a', 0.2), ('#2b2522', -0.25), ('#e9c46a', 0.05))):
        G.rod(R, (0.03 * k - 0.03, 0, 0.1), (0.03 * k - 0.03 + math.sin(a) * 0.2, 0, 0.85), 0.03, m(c, 0.7), 'brolly', seg=8)
        G.tube(R, [(0.03 * k - 0.03 + math.sin(a) * 0.2, 0, 0.85), (0.03 * k - 0.03 + math.sin(a) * 0.2, 0, 0.95), (0.03 * k + 0.03 + math.sin(a) * 0.2, 0, 0.95)], 0.008, m('#5a3a22', 0.6), 'handle')
    return R


def beanbag(name, loc, coll=None, col='#c4532f'):
    R = G.root(name, loc, 0, coll)
    G.ball(R, 'beanbag', 0.42, MT.weave(col, 200.0, bump=0.2), (0, 0, 0.24), scale=(1, 1, 0.6), seg=16, rings=10)
    G.ball(R, 'beanbag_back', 0.32, MT.weave(col, 200.0, bump=0.2), (0, 0.2, 0.42), scale=(1.1, 0.6, 0.8), seg=14, rings=8)
    return R


def toaster(name, loc, rot=0, coll=None, col='#c4322a'):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'toaster', (0.26, 0.15, 0.18), m(col, 0.5), (0, 0, 0.09), bevel=0.03, seg=2)
    for sx in (-0.05, 0.05):
        G.box(R, 'slot', (0.03, 0.11, 0.005), m('#2b2522'), (sx, 0, 0.181))
    G.box(R, 'lever', (0.02, 0.02, 0.04), m('#2b2522'), (0.135, 0, 0.12))
    return R


def glass_milk(name, loc, coll=None, full=True):
    R = G.root(name, loc, 0, coll)
    G.cyl(R, 'glass', 0.035, 0.12, m('#f6f4ee', 0.3), (0, 0, 0), seg=18)
    return R


def cereal_box(name, loc, rot=0, coll=None, col='#e9c46a', band='#c4322a'):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'cbox', (0.2, 0.07, 0.28), m(col, 0.7), (0, 0, 0.14), bevel=0.004)
    G.box(R, 'cband', (0.201, 0.071, 0.07), m(band, 0.7), (0, 0, 0.19))
    G.ball(R, 'cbowl_pic', 0.04, m('#f6efe2'), (0, -0.036, 0.09), scale=(1, 0.1, 0.6), seg=10, rings=6)
    return R


def party_hat(name, loc, coll=None, col='#2f6b9a'):
    R = G.root(name, loc, 0, coll)
    G.cyl(R, 'hat', 0.06, 0.16, MT.stripes(col, '#f6e7c8', freq=40.0, axis='Z'), (0, 0, 0), r2=0.004, seg=14)
    G.ball(R, 'pom', 0.018, m('#e9c46a'), (0, 0, 0.165), seg=8, rings=6)
    return R


def tv_set(name, loc=(0, 0, 0), rot=0, coll=None, on=True, night=False, console=True):
    """low wood media cabinet + flat TV (screen glows when on) + console + game boxes"""
    R = G.root(name, loc, rot, coll); wm = wood('#6a4024', 6)
    G.box(R, 'cabinet', (1.4, 0.42, 0.5), wm, (0, 0, 0.3), bevel=0.006)
    for sx in (-1, 1):
        G.box(R, 'cab_door', (0.44, 0.01, 0.36), m('#5a361e', 0.7), (sx * 0.45, -0.215, 0.3), bevel=0.004)
        G.cyl(R, 'cab_knob', 0.012, 0.016, MT.metal('#c9a45a'), (sx * 0.3, -0.225, 0.3), rot=(math.radians(90), 0, 0), seg=10)
    G.box(R, 'open_shelf', (0.42, 0.38, 0.2), m('#2b1e16', 0.8), (0, -0.02, 0.38))
    for sx in (-1, 1):
        G.box(R, 'leg', (0.04, 0.04, 0.05), wm, (sx * 0.65, 0, 0.025))
    G.box(R, 'tv_frame', (1.1, 0.05, 0.64), m('#1d1d20', 0.5), (0, 0.05, 0.92 + 0.32), bevel=0.01)
    scr = MT.emission('#7fb6e0', 2.2 if night else 1.4) if on else m('#141416', 0.35)
    if on:
        img = P._paint('cartoon', 256, 150, 3)
        scr = MT.image_mat('tv_screen', img, img.shape[1], img.shape[0], 0.4, alpha=False, emit=2.0 if night else 1.2)
    G.plane(R, 'tv_screen', 1.04, 0.58, scr, (0, 0.022, 1.24))
    G.box(R, 'tv_stand', (0.3, 0.18, 0.02), m('#1d1d20'), (0, 0.05, 0.56))
    G.box(R, 'tv_neck', (0.06, 0.04, 0.1), m('#1d1d20'), (0, 0.06, 0.6))
    if console:
        G.box(R, 'console', (0.32, 0.22, 0.07), m('#e8e4dc', 0.5), (0, -0.02, 0.31), bevel=0.012)
        G.ball(R, 'console_led', 0.006, MT.emission('#5fd36a', 8), (0.12, -0.132, 0.32), seg=6, rings=4)
        for k, c in enumerate(('#c4322a', '#2f6b9a', '#3f7a46', '#e9c46a')):
            G.box(R, 'game_box', (0.015, 0.13, 0.17), m(c, 0.7), (0.56 + k * 0.02, -0.02, 0.64), bevel=0.002)
    if on:
        G.area_light(R, 'tv_glow', (0, -0.1, 1.24), 25 if night else 8, 1.0, (0.6, 0.75, 1.0), rot=(math.radians(90), 0, 0), sy=0.55)
    return R


def pouf(name, loc, coll=None, col='#2f6b9a', r=0.3, h=0.36):
    R = G.root(name, loc, 0, coll)
    G.cyl(R, 'pouf', r, h, MT.knit(col), (0, 0, 0), seg=24)
    G.torus(R, 'pouf_seam', r, 0.012, m(TX._darker(col, 0.8)), (0, 0, h), seg=24, rseg=6)
    return R


def floor_cushion(name, loc, rot=0, coll=None, col='#c4532f', s=0.5):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'cushion', (s, s, 0.12), MT.weave(col, 200.0), (0, 0, 0.06), bevel=0.04, seg=3)
    G.cyl(R, 'button', 0.015, 0.01, m(TX._darker(col, 0.7)), (0, 0, 0.12), seg=10)
    return R


def coat(parent, x, y, z_hook, col, length=0.78, kind='coat'):
    """hanging coat that reads as clothing: narrow shoulders, wider hem, sleeves, collar, buttons, pocket"""
    cm = MT.weave(col, 180.0, bump=0.2); dk = m(TX._darker(col, 0.78))
    top = z_hook - 0.08
    me = bpy.data.meshes.new('coat_body')
    sw, hw, d = 0.15, 0.2, 0.07
    vs = [(-sw, -d, top), (sw, -d, top), (hw, -d, top - length), (-hw, -d, top - length),
          (-sw, d, top), (sw, d, top), (hw, d, top - length), (-hw, d, top - length)]
    fs = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (4, 5, 1, 0), (3, 2, 6, 7)]
    me.from_pydata(vs, [], fs)
    ob = bpy.data.objects.new('coat_body', me); bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent; ob.location = (x, y, 0); me.materials.append(cm)
    bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = 0.02; bv.segments = 2
    for sx in (-1, 1):
        G.box(parent, 'sleeve', (0.07, 0.1, length * 0.72), cm, (x + sx * (sw + 0.03), y, top - length * 0.38), rot=(0, math.radians(sx * 5), 0), bevel=0.025, seg=2)
        G.box(parent, 'cuff', (0.075, 0.105, 0.05), dk, (x + sx * (sw + 0.045), y, top - length * 0.72), bevel=0.01)
    if kind == 'hood':
        G.ball(parent, 'hood', 0.11, cm, (x, y + 0.02, top - 0.04), scale=(1.1, 0.6, 0.9), seg=12, rings=8)
    else:
        for sx in (-1, 1):
            G.box(parent, 'collar', (0.11, 0.02, 0.12), dk, (x + sx * 0.06, y - d - 0.005, top - 0.06), rot=(0, math.radians(sx * 28), 0), bevel=0.006)
    G.box(parent, 'placket', (0.012, 0.006, length - 0.1), dk, (x, y - d - 0.004, top - length / 2 - 0.04))
    for k in range(4):
        G.cyl(parent, 'button', 0.011, 0.006, m('#2b2522', 0.6), (x + 0.025, y - d - 0.006, top - 0.15 - k * 0.15), rot=(math.radians(90), 0, 0), seg=10)
    for sx in (-1, 1):
        G.box(parent, 'pocket', (0.09, 0.006, 0.012), dk, (x + sx * 0.1, y - d - 0.004, top - length * 0.62))


def coat_rack(name, loc=(0, 0, 0), rot=0, coll=None, w=1.2, coats=(('#2f6b9a', 'coat'), ('#e9c46a', 'hood'), ('#3f7a46', 'coat')), wood_='#6a4024', bag=True):
    R = G.root(name, loc, rot, coll); wm = wood(wood_, 8); brass = MT.metal('#c9a45a', 0.35)
    G.box(R, 'board', (w, 0.025, 0.13), wm, (0, -0.0125, 0), bevel=0.004)
    n = len(coats) + (1 if bag else 0)
    for i in range(n):
        x = -w / 2 + w * (i + 0.5) / n
        G.tube(R, [(x, -0.025, 0.01), (x, -0.07, 0.0), (x, -0.08, 0.04)], 0.006, brass, 'hook')
        if i < len(coats):
            coat(R, x, -0.1, 0.0, coats[i][0], kind=coats[i][1], length=0.72 if i % 2 else 0.8)
    if bag:
        x = -w / 2 + w * (n - 0.5) / n
        G.box(R, 'tote', (0.3, 0.05, 0.34), MT.weave('#d9c49a', 160.0), (x, -0.09, -0.3), bevel=0.01)
        G.tube(R, [(x - 0.08, -0.09, -0.13), (x, -0.08, 0.0), (x + 0.08, -0.09, -0.13)], 0.008, MT.weave('#d9c49a'), 'tote_handle')
    return R


def turned_spindle(parent, x, y, z0, z1, r=0.014, mat=None, name='spindle'):
    """a turned rail: rod + two beads + a ring (crib / chair spindles)"""
    G.rod(parent, (x, y, z0), (x, y, z1), r, mat, name, seg=8)
    for f in (0.22, 0.78):
        G.ball(parent, name + '_bead', r * 1.7, mat, (x, y, z0 + (z1 - z0) * f), scale=(1, 1, 0.8), seg=8, rings=6)


def crib2(name, loc=(0, 0, 0), rot=0, coll=None, wood_='#efe4cc', blanket='#9fc4a8', mobile=True, w=1.25, d=0.68, h=0.98):
    """crib with turned rails, corner posts with finials, mattress, knitted blanket, plush; optional hanging mobile"""
    R = G.root(name, loc, rot, coll); wm = m(wood_, 0.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.box(R, 'post', (0.05, 0.05, h), wm, (sx * w / 2, sy * d / 2, h / 2), bevel=0.006)
            G.ball(R, 'finial', 0.035, wm, (sx * w / 2, sy * d / 2, h + 0.03), seg=10, rings=6)
    for sy in (-1, 1):
        G.box(R, 'rail_top', (w, 0.045, 0.04), wm, (0, sy * d / 2, h - 0.05), bevel=0.006)
        G.box(R, 'rail_bot', (w, 0.045, 0.06), wm, (0, sy * d / 2, 0.3), bevel=0.006)
        for k in range(11):
            turned_spindle(R, -w / 2 + 0.09 + k * (w - 0.18) / 10, sy * d / 2, 0.33, h - 0.07, 0.011, wm)
    for sx in (-1, 1):
        G.box(R, 'end_panel', (0.03, d, h * 0.62), wm, (sx * w / 2, 0, 0.3 + h * 0.31), bevel=0.006)
        G.box(R, 'end_arch', (0.035, d - 0.05, 0.1), wm, (sx * w / 2, 0, 0.3 + h * 0.62 + 0.03), bevel=0.02)
    G.box(R, 'mattress', (w - 0.06, d - 0.06, 0.12), m('#f4efe4', 0.8), (0, 0, 0.39), bevel=0.02, seg=2)
    G.box(R, 'blanket', (w * 0.55, d - 0.08, 0.04), MT.knit(blanket), (w * 0.17, 0, 0.47), bevel=0.015)
    G.box(R, 'baby_pillow', (0.22, 0.32, 0.05), m('#fbf8f1', 0.8), (-w / 2 + 0.17, 0, 0.47), bevel=0.02)
    G.ball(R, 'plush_head', 0.06, m('#b98a5a', 0.9), (-w / 2 + 0.2, d / 4, 0.55), seg=12, rings=8)
    G.ball(R, 'plush_body', 0.075, m('#b98a5a', 0.9), (-w / 2 + 0.2, d / 4, 0.48), seg=12, rings=8)
    if mobile:
        G.rod(R, (w / 2 + 0.02, -d / 2, h), (w / 2 + 0.02, -d / 2, h + 0.55), 0.01, wm, 'mobile_pole', seg=8)
        G.rod(R, (w / 2 + 0.02, -d / 2, h + 0.55), (w / 4, 0, h + 0.55), 0.008, wm, 'mobile_arm', seg=8)
        for k, c in enumerate(('#e9c46a', '#f2b6c4', '#9fc4e0', '#c4532f')):
            a = k * math.pi / 2
            px, py = w / 4 + math.cos(a) * 0.15, math.sin(a) * 0.15
            G.rod(R, (w / 4, 0, h + 0.55), (px, py, h + 0.42), 0.002, m('#efe6d2'), 'mobile_string', seg=4)
            G.ball(R, 'mobile_star', 0.035, m(c, 0.8), (px, py, h + 0.39), seg=8, rings=6)
    return R


def rocker2(name, loc=(0, 0, 0), rot=0, coll=None, wood_='#7a4a2a', cushion='#c4532f'):
    """crisp rocking chair facing -Y: curved rockers, spindle back, seat cushion"""
    R = G.root(name, loc, rot, coll); wm = wood(wood_, 9)
    for sx in (-1, 1):
        pts = [(sx * 0.24, -0.42 + k * 0.84 / 8, 0.03 + 0.06 * ((k - 4) / 4) ** 2) for k in range(9)]
        G.tube(R, pts, 0.018, wm, 'rocker')
        for sy, hh in ((-0.2, 0.45), (0.2, 0.45)):
            G.box(R, 'leg', (0.04, 0.04, hh), wm, (sx * 0.22, sy, 0.05 + hh / 2), bevel=0.004)
        G.box(R, 'back_post', (0.045, 0.045, 0.62), wm, (sx * 0.22, 0.22, 0.78), rot=(math.radians(-8), 0, 0), bevel=0.005)
        G.box(R, 'arm', (0.05, 0.46, 0.035), wm, (sx * 0.25, 0.0, 0.7), bevel=0.006)
        G.box(R, 'arm_post', (0.035, 0.035, 0.22), wm, (sx * 0.25, -0.2, 0.59), bevel=0.004)
    G.box(R, 'seat', (0.5, 0.46, 0.04), wm, (0, 0, 0.5), bevel=0.005)
    G.box(R, 'cushion', (0.44, 0.4, 0.06), MT.weave(cushion, 200.0), (0, 0, 0.55), bevel=0.02, seg=2)
    G.box(R, 'crest', (0.5, 0.05, 0.1), wm, (0, 0.26, 1.06), rot=(math.radians(-8), 0, 0), bevel=0.01)
    for k in range(5):
        G.rod(R, (-0.16 + k * 0.08, 0.22, 0.53), (-0.16 + k * 0.08, 0.265, 1.02), 0.011, wm, 'back_spindle', seg=8)
    return R


def letters(parent, word, u, z, size=0.16, cols=('#c4532f', '#e9c46a', '#3f7a46', '#2f6b9a')):
    """painted wooden letters on a wall frame (nursery name)"""
    n = len(word)
    for i, ch in enumerate(word):
        t = G.text(parent, ch, size, m(cols[i % len(cols)], 0.7), (u - (n - 1) * size * 0.4 + i * size * 0.8, -0.01, z), extrude=0.012)


def pennant(parent, u, z, text='GO!', col='#c4322a'):
    me = bpy.data.meshes.new('pennant')
    me.from_pydata([(0, 0, 0.1), (0, 0, -0.1), (0.5, 0, 0)], [], [(0, 1, 2)])
    ob = bpy.data.objects.new('pennant', me); bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent; ob.location = (u - 0.25, -0.005, z); me.materials.append(m(col, 0.8))
    G.text(parent, text, 0.06, m('#f6e7c8', 0.7), (u - 0.08, -0.008, z - 0.005))


def guitar(name, loc, rot=0, coll=None, col='#b8452e'):
    R = G.root(name, loc, rot, coll)
    G.ball(R, 'body_low', 0.19, m(col, 0.6), (0, 0, 0.28), scale=(1, 0.3, 1), seg=16, rings=8)
    G.ball(R, 'body_up', 0.14, m(col, 0.6), (0, 0, 0.52), scale=(1, 0.3, 1), seg=16, rings=8)
    G.cyl(R, 'hole', 0.05, 0.01, m('#2b1e16'), (0, -0.058, 0.44), rot=(math.radians(90), 0, 0), seg=16)
    G.box(R, 'neck', (0.05, 0.03, 0.5), wood('#5a361e'), (0, -0.01, 0.88))
    G.box(R, 'head', (0.08, 0.035, 0.14), wood('#3a2418'), (0, -0.01, 1.18), bevel=0.006)
    return R


def dollhouse(name, loc, rot=0, coll=None):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'dh_body', (0.5, 0.3, 0.5), m('#f2b6c4', 0.7), (0, 0, 0.25), bevel=0.006)
    me = bpy.data.meshes.new('dh_roof')
    me.from_pydata([(-0.28, -0.17, 0.5), (0.28, -0.17, 0.5), (0, -0.17, 0.72), (-0.28, 0.17, 0.5), (0.28, 0.17, 0.5), (0, 0.17, 0.72)], [],
                   [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
    ob = bpy.data.objects.new('dh_roof', me); bpy.context.scene.collection.objects.link(ob); ob.parent = R; me.materials.append(m('#c4532f', 0.7))
    for (x, z) in ((-0.12, 0.35), (0.12, 0.35), (0.12, 0.12)):
        G.box(R, 'dh_win', (0.1, 0.01, 0.1), m('#9fc4e0', 0.5), (x, -0.152, z))
    G.box(R, 'dh_door', (0.09, 0.01, 0.16), m('#3f7a46', 0.6), (-0.12, -0.152, 0.08))
    return R


def stars_ceiling(R, x0, x1, y0, y1, z, n=30, seed=3, glow=True):
    rnd = random.Random(seed)
    for _ in range(n):
        G.ball(R, 'star', 0.015, MT.emission('#e9f0a8', 3.0) if glow else m('#e9e6b8'), (rnd.uniform(x0, x1), rnd.uniform(y0, y1), z - 0.005), scale=(1, 1, 0.2), seg=6, rings=4)


def washer(name, loc=(0, 0, 0), rot=0, coll=None, col='#efe9de', dryer=False):
    """front-load washer / dryer facing -Y (loc = front centre at the floor, back at +0.6)"""
    R = G.root(name, loc, rot, coll); bm = m(col, 0.5)
    G.box(R, 'body', (0.6, 0.6, 0.85), bm, (0, 0.3, 0.425), bevel=0.012)
    G.box(R, 'panel', (0.6, 0.02, 0.12), m('#dcd6c8', 0.5), (0, -0.005, 0.76), bevel=0.004)
    for k in range(3):
        G.cyl(R, 'knob', 0.022, 0.02, m('#9a9086', 0.5), (-0.2 + k * 0.08, -0.02, 0.76), rot=(math.radians(90), 0, 0), seg=12)
    G.box(R, 'display', (0.12, 0.01, 0.05), MT.emission('#7fd0a0', 1.5), (0.17, -0.016, 0.76))
    G.torus(R, 'door_ring', 0.2, 0.03, m('#b9bcc0', 0.4), (0, -0.01, 0.4), rot=(math.radians(90), 0, 0), seg=28, rseg=8)
    G.cyl(R, 'door_glass', 0.18, 0.02, m('#3a4a5a' if not dryer else '#2b2522', 0.3), (0, -0.005, 0.4), rot=(math.radians(90), 0, 0), seg=28)
    if not dryer:
        G.ball(R, 'clothes', 0.13, MT.weave('#c4532f'), (0, 0.06, 0.38), scale=(1, 0.5, 0.8), seg=10, rings=6)
    return R


def laundry_basket(name, loc, rot=0, coll=None, col='#efe4cc', cloth=('#2f6b9a', '#c4532f', '#f2ead8', '#e9c46a')):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'basket', (0.55, 0.4, 0.3), MT.weave(col, 90.0, bump=0.5), (0, 0, 0.15), bevel=0.03)
    for i, c in enumerate(cloth):
        G.box(R, 'cloth', (0.3, 0.25, 0.05), MT.weave(c, 180.0), (-0.1 + 0.07 * i, 0.03 * (i % 2), 0.29 + 0.025 * i), rot=(0.2 * i, 0.15, 0.5 * i), bevel=0.02)
    for sx in (-1, 1):
        G.box(R, 'handle_hole', (0.012, 0.12, 0.04), m('#2b2522'), (sx * 0.276, 0, 0.24))
    return R


def ironing_board(name, loc, rot=0, coll=None, col='#7fb3a8'):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'board', (1.2, 0.36, 0.03), MT.gingham('#f4efe4', col, freq=24.0, name='iron_ging'), (0, 0, 0.88), bevel=0.012)
    for s in (-1, 1):
        G.rod(R, (-0.35, s * 0.12, 0.86), (0.35, s * 0.12, 0.0), 0.012, MT.metal('#b9bcc0'), 'leg', seg=8)
        G.rod(R, (0.35, s * 0.12, 0.86), (-0.35, s * 0.12, 0.0), 0.012, MT.metal('#b9bcc0'), 'leg', seg=8)
    G.box(R, 'iron', (0.22, 0.11, 0.1), m('#c4532f', 0.5), (-0.4, 0, 0.95), bevel=0.03)
    return R


def drying_rack(name, loc, rot=0, coll=None, cloth=('#e9c46a', '#2f6b9a', '#f2b6c4')):
    R = G.root(name, loc, rot, coll); wm = wood('#c9a06a', 3)
    for s in (-1, 1):
        G.rod(R, (s * 0.35, -0.3, 0), (s * 0.35, 0.0, 1.0), 0.012, wm, 'frame', seg=8)
        G.rod(R, (s * 0.35, 0.3, 0), (s * 0.35, 0.0, 1.0), 0.012, wm, 'frame', seg=8)
    for k, z in enumerate((0.35, 0.6, 0.85)):
        for s in (-1, 1):
            y = s * 0.3 * (1 - z)
            G.rod(R, (-0.35, y, z), (0.35, y, z), 0.008, wm, 'bar', seg=6)
    for i, c in enumerate(cloth):
        G.box(R, 'hung', (0.28, 0.01, 0.35), MT.weave(c, 180.0), (-0.2 + i * 0.2, -0.05, 0.66), bevel=0.004)
    return R


def office_chair(name, loc, rot=0, coll=None, col='#2b2522'):
    R = G.root(name, loc, rot, coll); fm = m(col, 0.6)
    for k in range(5):
        a = k * 2 * math.pi / 5
        G.box(R, 'star', (0.3, 0.04, 0.03), fm, (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.07), rot=(0, 0, a))
        G.ball(R, 'caster', 0.025, fm, (math.cos(a) * 0.29, math.sin(a) * 0.29, 0.025), seg=8, rings=6)
    G.cyl(R, 'gas', 0.025, 0.35, MT.metal('#9a9ea2'), (0, 0, 0.08), seg=10)
    G.box(R, 'seat', (0.48, 0.46, 0.08), MT.weave('#3f5a6a', 200.0), (0, 0, 0.47), bevel=0.03, seg=2)
    G.box(R, 'back', (0.44, 0.07, 0.5), MT.weave('#3f5a6a', 200.0), (0, 0.22, 0.8), rot=(math.radians(-8), 0, 0), bevel=0.03, seg=2)
    return R


def monitor(name, loc, rot=0, coll=None, on=True, img_kind='landscape'):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'mon', (0.56, 0.03, 0.34), m('#1d1d20', 0.5), (0, 0.02, 0.32), bevel=0.008)
    img = P._paint(img_kind, 192, 112, 4)
    G.plane(R, 'mon_screen', 0.52, 0.3, MT.image_mat('mon_' + img_kind, img, img.shape[1], img.shape[0], 0.4, alpha=False, emit=1.2 if on else 0.0), (0, 0.0, 0.32))
    G.box(R, 'mon_neck', (0.05, 0.04, 0.14), m('#1d1d20'), (0, 0.04, 0.09)); G.box(R, 'mon_foot', (0.22, 0.16, 0.015), m('#1d1d20'), (0, 0.02, 0.008))
    G.box(R, 'keyboard', (0.42, 0.14, 0.02), m('#e8e4dc', 0.5), (0, -0.22, 0.01), bevel=0.005)
    G.box(R, 'mouse', (0.06, 0.1, 0.03), m('#e8e4dc', 0.5), (0.3, -0.22, 0.015), bevel=0.012)
    return R


def filing_cabinet(name, loc=(0, 0, 0), rot=0, coll=None, col='#7a8a6a', n=3):
    R = G.root(name, loc, rot, coll); fm = m(col, 0.55)
    G.box(R, 'cab', (0.45, 0.55, 0.32 * n), fm, (0, 0.27, 0.16 * n), bevel=0.006)
    for k in range(n):
        G.box(R, 'drawer', (0.4, 0.01, 0.27), m(TX._darker(col, 0.92), 0.55), (0, -0.005, 0.16 + k * 0.32), bevel=0.004)
        G.box(R, 'pull', (0.12, 0.025, 0.02), MT.metal('#b9bcc0'), (0, -0.02, 0.24 + k * 0.32), bevel=0.004)
        G.box(R, 'label', (0.08, 0.005, 0.035), m('#fbf8f1'), (0, -0.012, 0.2 + k * 0.32))
    return R


def cardboard_box(name, loc, rot=0, coll=None, size=(0.5, 0.4, 0.38), col='#c79a62', label=None, open_=False, tape=True):
    R = G.root(name, loc, rot, coll); bm = MT.weave(col, 60.0, bump=0.08)
    w, d, h = size
    G.box(R, 'cbox', (w, d, h), bm, (0, 0, h / 2), bevel=0.004)
    if tape and not open_:
        G.box(R, 'tape', (0.06, d + 0.004, 0.003), m('#d9b07a', 0.4), (0, 0, h + 0.001))
        G.box(R, 'tape_f', (0.06, 0.003, 0.12), m('#d9b07a', 0.4), (0, -d / 2 - 0.001, h - 0.06))
    if open_:
        for s in (-1, 1):
            G.box(R, 'flap', (w, 0.005, d * 0.45), bm, (0, s * (d / 2 + d * 0.2), h + d * 0.12), rot=(math.radians(s * 60), 0, 0))
    if label:
        G.text(R, label, 0.05, m('#2b2522', 0.8), (0.04, -d / 2 - 0.002, h * 0.45), font='C:/Windows/Fonts/segoepr.ttf', extrude=0.0)
    return R


def trunk(name, loc, rot=0, coll=None, col='#2f4f55'):
    R = G.root(name, loc, rot, coll)
    G.box(R, 'trunk', (0.8, 0.45, 0.42), m(col, 0.7), (0, 0, 0.21), bevel=0.01)
    G.box(R, 'lid', (0.82, 0.47, 0.08), m(col, 0.7), (0, 0, 0.44), bevel=0.02)
    for sx in (-0.3, 0.3):
        G.box(R, 'strap', (0.05, 0.48, 0.5), wood('#6a4024'), (sx, 0, 0.24), bevel=0.003)
    G.box(R, 'lock', (0.07, 0.02, 0.07), MT.metal('#c9a45a'), (0, -0.235, 0.38))
    return R


def paint_can(name, loc, coll=None, col='#2f6b9a', r=0.085, h=0.19):
    R = G.root(name, loc, 0, coll)
    G.cyl(R, 'can', r, h, MT.metal('#b9bcc0', 0.45), (0, 0, 0), seg=16)
    G.cyl(R, 'label', r + 0.002, h * 0.55, m(col, 0.7), (0, 0, h * 0.2), seg=16, cap=False)
    G.torus(R, 'handle', r * 0.9, 0.003, MT.metal('#9a9ea2'), (0, 0, h), rot=(math.radians(90), 0, 0), seg=16, rseg=4, arc=math.pi)
    return R


# ------------------------------------------------------------------ outdoor
def bush(name, loc, r=0.45, col='#4f7a3a', coll=None, flowers=None, seed=0):
    R = G.root(name, loc, 0, coll); rnd = random.Random(seed)
    for k in range(4):
        G.ball(R, 'bush', r * rnd.uniform(0.6, 0.85), MT.matte(col, 0.85, 0.1), (rnd.uniform(-r * 0.5, r * 0.5), rnd.uniform(-r * 0.3, r * 0.3), r * rnd.uniform(0.45, 0.8)), seg=12, rings=8)
    for k in range(int(flowers and 8 or 0)):
        a = rnd.uniform(0, 6.28)
        G.ball(R, 'flower', 0.035, m(flowers[k % len(flowers)], 0.7), (math.cos(a) * r * 0.7, math.sin(a) * r * 0.5 - r * 0.2, r * rnd.uniform(0.6, 1.1)), seg=8, rings=6)
    return R


def ground(mat, cx=0.0, cy=0.0, w=30.0, d=30.0):
    return G.box(None, 'ground', (w, d, 0.04), mat, (cx, cy, -0.02))


def house_front(name, x0, x1, y, h=3.0, siding_col='#e6d2a8', trim=TRIM, windows=(), door=None, door_col='#2f6b6b', night=False,
                roof_col='#7a3a2a', found=0.45, eave=True, shutters='#2f4f55', boxes=True, view_kind='interior', extra_holes=()):
    """flat house front facing -Y at y (built as a Room back wall so windows/doors cut real holes).
    windows = [(u, z, w, h)], door = u (front door at the foundation height)."""
    r = Room(name, W=x1 - x0, D=0.5, H=h, WY=y, wall=P2.siding(siding_col), floor=None, walls=('back',), ceiling_on=False, floor_on=False)
    r.R.location.x = (x0 + x1) / 2
    for (u, z, ww, hh) in windows:
        r.holes['back'].append((u, ww, z - hh / 2, z + hh / 2))
        F = r.F['back']; tm = m(trim, 0.6)
        pl = G.plane(F, 'view', ww, hh, view_mat(view_kind, night, 1, strength=0.35 if not night else 2.2), (u, 0.06, z))
        for sx in (-1, 1):
            G.box(F, 'casing', (0.09, 0.05, hh + 0.12), tm, (u + sx * (ww / 2 + 0.045), -0.025, z), bevel=0.005)
            if shutters:
                G.box(F, 'shutter', (ww * 0.45, 0.035, hh + 0.05), MT.stripes(shutters, TX._darker(shutters, 0.8), freq=30.0, axis='Z', name='shutter_' + shutters.lstrip('#')),
                      (u + sx * (ww / 2 + 0.09 + ww * 0.225), -0.02, z), bevel=0.004)
        G.box(F, 'head', (ww + 0.26, 0.06, 0.1), tm, (u, -0.03, z + hh / 2 + 0.07), bevel=0.006)
        G.box(F, 'sill', (ww + 0.24, 0.12, 0.05), tm, (u, -0.05, z - hh / 2 - 0.025), bevel=0.006)
        G.box(F, 'muntin', (0.03, 0.03, hh), tm, (u, 0.03, z)); G.box(F, 'muntin_h', (ww, 0.03, 0.03), tm, (u, 0.03, z))
        if boxes:
            G.box(F, 'flower_box', (ww + 0.1, 0.18, 0.16), wood('#8a5530', 2), (u, -0.12, z - hh / 2 - 0.13), bevel=0.006)
            for k in range(6):
                G.ball(F, 'box_flower', 0.05, m(('#e9573f', '#f6c453', '#f2b6c4')[k % 3], 0.7), (u - ww / 2 + 0.08 + k * (ww - 0.06) / 5, -0.12, z - hh / 2 - 0.03), seg=8, rings=6)
                G.ball(F, 'box_leaf', 0.06, m('#4f7a3a', 0.8), (u - ww / 2 + 0.12 + k * (ww - 0.06) / 5, -0.1, z - hh / 2 - 0.06), seg=8, rings=6)
    if door is not None:
        r.holes['back'].append((door, 0.95, found - 0.02, found + 2.1))
    r.holes['back'].extend(extra_holes)
    r.build()
    F = r.F['back']
    a, b = r.span('back')
    G.box(F, 'foundation', (b - a + 0.24, 0.08, found), m('#8a8076', 0.9), ((a + b) / 2, -0.04, found / 2))
    for u_ in (a - 0.02, b + 0.02):
        G.box(F, 'corner_board', (0.12, 0.06, h - found), m(trim, 0.6), (u_, -0.03, found + (h - found) / 2), bevel=0.004)
    if eave:
        G.box(F, 'fascia', (b - a + 0.6, 0.5, 0.16), m(trim, 0.6), ((a + b) / 2, -0.2, h + 0.05), bevel=0.006)
        G.box(F, 'gutter', (b - a + 0.6, 0.1, 0.08), MT.metal('#b9bcc0', 0.5), ((a + b) / 2, -0.46, h + 0.06), bevel=0.01)
        G.box(F, 'roof', (b - a + 0.6, 3.0, 0.08), MT.stripes(roof_col, TX._darker(roof_col, 0.82), freq=7.0, axis='Z', name='shingle_' + roof_col.lstrip('#')),
              ((a + b) / 2, 1.2, h + 0.9), rot=(math.radians(-35), 0, 0))
    if door is not None:
        D = P2.front_door2(F, door, 0.0, colour=door_col, w=0.95, h=2.1, glass=True, inside_light=night)
        D.location.z += found
        for o in [o for o in bpy.data.objects if o.parent == F and o.name.startswith(('casing', 'pediment', 'threshold')) and abs(o.location.x - door) < 0.7]:
            o.location.z += found
    return r


def lawn(snow=False):
    if snow:
        return MT.matte('#eef0f2', 0.9, 0.04)
    return MT.matte('#6f8c3c', 0.95, 0.16)


def path_slabs(x, y0, y1, w=0.9, mat=None):
    mat = mat or P2.concrete('#c9c2b4')
    n = int((y1 - y0) / 0.62)
    for i in range(n):
        G.box(None, 'path_slab', (w, 0.58, 0.04), mat, (x, y0 + 0.31 + i * 0.62, 0.02), bevel=0.006)


def picnic_table(name, loc, rot=0, coll=None, col='#9a6a3e'):
    R = G.root(name, loc, rot, coll); wm = wood(col, 2)
    for k in range(4):
        G.box(R, 'top_board', (1.6, 0.17, 0.04), wm, (0, -0.27 + k * 0.18, 0.75), bevel=0.004)
    for s in (-1, 1):
        G.box(R, 'seat', (1.6, 0.25, 0.04), wm, (0, s * 0.62, 0.45), bevel=0.004)
        for sx in (-0.6, 0.6):
            G.box(R, 'leg', (0.05, 0.07, 0.95), wm, (sx, s * 0.25, 0.4), rot=(math.radians(s * 32), 0, 0))
    return R


def swing_set(name, loc, rot=0, coll=None, col='#c4322a', seats=2):
    R = G.root(name, loc, rot, coll); fm = m(col, 0.55)
    W = 2.6
    G.rod(R, (-W / 2, 0, 2.2), (W / 2, 0, 2.2), 0.045, fm, 'beam', seg=12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            G.rod(R, (sx * W / 2, 0, 2.2), (sx * (W / 2 + 0.15), sy * 0.8, 0.0), 0.04, fm, 'a_leg', seg=10)
    for k in range(seats):
        x = -W / 4 + k * W / 2
        for dx in (-0.2, 0.2):
            G.rod(R, (x + dx, 0, 2.18), (x + dx, 0, 0.5), 0.006, MT.metal('#9a9ea2'), 'chain', seg=5)
        G.box(R, 'swing_seat', (0.48, 0.2, 0.03), m('#2b2522', 0.7), (x, 0, 0.49), bevel=0.01)
    return R


def slide(name, loc, rot=0, coll=None, col='#2f6b9a', chute='#e9c46a'):
    R = G.root(name, loc, rot, coll); fm = m(col, 0.55)
    for sx in (-0.3, 0.3):
        for sy in (0.0, 0.6):
            G.box(R, 'tower_post', (0.08, 0.08, 1.6), fm, (sx, sy, 0.8), bevel=0.006)
    G.box(R, 'platform', (0.7, 0.7, 0.06), wood('#8a5530'), (0, 0.3, 1.25), bevel=0.006)
    G.box(R, 'roof', (0.8, 0.8, 0.05), m('#c4322a', 0.6), (0, 0.3, 1.9), bevel=0.01)
    for k in range(5):
        G.box(R, 'ladder_rung', (0.5, 0.04, 0.03), fm, (0, 0.9 + k * 0.05, 0.25 * (k + 1)))
    ang = math.atan2(1.25, 1.9)
    G.box(R, 'chute', (0.5, 2.25, 0.04), m(chute, 0.5), (0, -0.95, 0.63), rot=(-ang, 0, 0), bevel=0.01)
    for sx in (-1, 1):
        G.box(R, 'chute_side', (0.04, 2.25, 0.12), m(chute, 0.5), (sx * 0.26, -0.95, 0.69), rot=(-ang, 0, 0), bevel=0.01)
    return R


def park_bench(name, loc, rot=0, coll=None, col='#3f6b45'):
    R = G.root(name, loc, rot, coll)
    for k in range(3):
        G.box(R, 'slat', (1.5, 0.11, 0.035), wood('#9a6a3e', k), (0, -0.12 + k * 0.13, 0.45), bevel=0.004)
    for k in range(2):
        G.box(R, 'back_slat', (1.5, 0.035, 0.1), wood('#9a6a3e', k + 4), (0, 0.24, 0.62 + k * 0.15), rot=(math.radians(-12), 0, 0), bevel=0.004)
    for sx in (-0.65, 0.65):
        G.box(R, 'iron_leg', (0.05, 0.45, 0.45), m(col, 0.5), (sx, 0.04, 0.22), bevel=0.01)
        G.box(R, 'iron_back', (0.05, 0.05, 0.45), m(col, 0.5), (sx, 0.25, 0.68), rot=(math.radians(-12), 0, 0))
    return R


def snowman(name, loc, coll=None):
    R = G.root(name, loc, 0, coll); s = m('#f4f6f8', 0.9)
    for (r, z) in ((0.32, 0.3), (0.24, 0.78), (0.17, 1.13)):
        G.ball(R, 'snow', r, s, (0, 0, z), seg=16, rings=10)
    G.cyl(R, 'carrot', 0.03, 0.14, m('#e9732a'), (0, -0.16, 1.14), rot=(math.radians(90), 0, 0), r2=0.004, seg=8)
    for sx in (-0.06, 0.06):
        G.ball(R, 'coal', 0.02, m('#2b2522'), (sx, -0.15, 1.2), seg=6, rings=4)
    G.torus(R, 'scarf', 0.17, 0.04, m('#c4322a'), (0, 0, 0.98), seg=16, rseg=6)
    G.cyl(R, 'hat', 0.12, 0.2, m('#2b2522'), (0, 0, 1.27), seg=14); G.cyl(R, 'brim', 0.18, 0.02, m('#2b2522'), (0, 0, 1.27), seg=14)
    for sx in (-1, 1):
        G.rod(R, (sx * 0.2, 0, 0.82), (sx * 0.5, 0, 1.0), 0.015, wood('#5a361e'), 'stick_arm', seg=6)
    return R


def sled(name, loc, rot=0, coll=None, col='#c4322a'):
    R = G.root(name, loc, rot, coll)
    for k in range(4):
        G.box(R, 'sled_slat', (0.09, 0.9, 0.02), wood('#b98552', k), (-0.15 + k * 0.1, 0, 0.14), bevel=0.004)
    for sx in (-0.2, 0.2):
        G.tube(R, [(sx, -0.45, 0.08), (sx, 0.4, 0.04), (sx, 0.55, 0.15)], 0.012, m(col, 0.5), 'runner')
    return R


def hydrant(name, loc, coll=None):
    R = G.root(name, loc, 0, coll); hm = m('#c4322a', 0.5)
    G.cyl(R, 'h_body', 0.1, 0.55, hm, (0, 0, 0), seg=14); G.ball(R, 'h_top', 0.1, hm, (0, 0, 0.55), scale=(1, 1, 0.7), seg=14, rings=8)
    for sx in (-1, 1):
        G.cyl(R, 'h_nozzle', 0.04, 0.08, hm, (sx * 0.12, 0, 0.4), rot=(0, math.radians(90), 0), seg=10)
    return R


def mailbox(name, loc, rot=0, coll=None, col='#2f4f6f'):
    return P2.mailbox2(name, loc, rot, coll, colour=col)


# ================================================================== OUTDOOR v2 (Dec 8 polish: grass, leaves, trees, backdrop, bus)
import bmesh
from mathutils import noise as _nz

_OC = {}
def _tone(h, k):
    c = [min(255, int(int(h[i:i + 2], 16) * k)) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(c)


def _node(nt, kind, **inp):
    n = nt.nodes.new(kind)
    for k, v in inp.items():
        n.inputs[k].default_value = v
    return n


def _mix(nt, fac, a, b, blend='MIX'):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend
    for i, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, (float, int)):
            mx.inputs[i].default_value = v
        elif isinstance(v, tuple):
            mx.inputs[i].default_value = v
        else:
            nt.links.new(v, mx.inputs[i])
    return mx.outputs[2]


def _ramp(nt, src, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*MT.lin(stops[0][1]), 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*MT.lin(stops[-1][1]), 1)
    for p, h in stops[1:-1]:
        e = cr.elements.new(p); e.color = (*MT.lin(h), 1)
    nt.links.new(src, r.inputs[0])
    return r.outputs[0]


def grass_mat(snow=False, base='#6f8c3c', stripes=True):
    """lawn: big soft patches (two greens + a sun-dried tone), faint mowing stripes, fine blade speckle + bump.
    Flat matte (rough 0.95, low spec)."""
    key = ('grass', snow, base, stripes)
    if key in _OC:
        return _OC[key]
    mat, nt, b = MT._new('grass_v2_%s%s' % (base.lstrip('#'), '_snow' if snow else ''), 0.95, spec=0.15)
    pos = MT._posnode(nt)
    if snow:
        big = _node(nt, 'ShaderNodeTexNoise', Scale=0.4, Detail=3.0); nt.links.new(pos, big.inputs['Vector'])
        col = _ramp(nt, big.outputs['Fac'], [(0.35, '#dfe6ee'), (0.65, '#f4f6f8')])
        fine = _node(nt, 'ShaderNodeTexNoise', Scale=9.0, Detail=4.0); nt.links.new(pos, fine.inputs['Vector'])
        bp = _node(nt, 'ShaderNodeBump', Strength=0.25, Distance=0.02); nt.links.new(fine.outputs['Fac'], bp.inputs['Height'])
    else:
        dk = _tone(base, 0.78); lt = _tone(base, 1.16)
        big = _node(nt, 'ShaderNodeTexNoise', Scale=0.22, Detail=3.0, Distortion=0.4); nt.links.new(pos, big.inputs['Vector'])
        col = _ramp(nt, big.outputs['Fac'], [(0.32, dk), (0.5, base), (0.7, lt)])
        dry = _node(nt, 'ShaderNodeTexNoise', Scale=0.6, Detail=2.0); nt.links.new(pos, dry.inputs['Vector'])
        dryf = _ramp(nt, dry.outputs['Fac'], [(0.6, '#000000'), (0.78, '#4d4d4d')])
        col = _mix(nt, dryf, col, (*MT.lin('#9c9a4a'), 1))
        if stripes:
            wv = _node(nt, 'ShaderNodeTexWave', Scale=0.11, Distortion=0.0)
            wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.wave_profile = 'SIN'
            nt.links.new(pos, wv.inputs['Vector'])
            sf = _ramp(nt, wv.outputs['Fac'], [(0.45, '#000000'), (0.55, '#141414')])
            col = _mix(nt, sf, col, (*MT.lin(lt), 1))
        # blade speckle
        vor = _node(nt, 'ShaderNodeTexVoronoi', Scale=55.0); nt.links.new(pos, vor.inputs['Vector'])
        bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(vor.outputs['Color'], bw.inputs[0])
        spk = _ramp(nt, bw.outputs[0], [(0.0, '#c9c9c9'), (1.0, '#ffffff')])
        col = _mix(nt, 1.0, col, spk, 'MULTIPLY')
        bp = _node(nt, 'ShaderNodeBump', Strength=0.35, Distance=0.01); nt.links.new(vor.outputs['Distance'], bp.inputs['Height'])
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    _OC[key] = mat
    return mat


def leaf_mat(h="#5a8a40", snow=False, scale=8.0):
    """foliage: voronoi leaf-clump cells (light/dark per clump) + clump bump; snow settles on up-facing parts."""
    key = ('leaf', h, snow, scale)
    if key in _OC:
        return _OC[key]
    mat, nt, b = MT._new('leaf_%s%s' % (h.lstrip('#'), '_s' if snow else ''), 0.9, spec=0.15)
    pos = MT._posnode(nt)
    vor = _node(nt, "ShaderNodeTexVoronoi", Scale=scale); vor.feature = "SMOOTH_F1"; nt.links.new(pos, vor.inputs["Vector"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(vor.outputs["Color"], bw.inputs[0])
    col = _ramp(nt, bw.outputs[0], [(0.0, _tone(h, 0.92)), (0.5, h), (1.0, _tone(h, 1.08))])
    big = _node(nt, "ShaderNodeTexNoise", Scale=0.8, Detail=2.0); nt.links.new(pos, big.inputs["Vector"])
    col = _mix(nt, 0.5, col, _ramp(nt, big.outputs["Fac"], [(0.3, _tone(h, 0.85)), (0.7, _tone(h, 1.1))]))
    edge = _ramp(nt, vor.outputs["Distance"], [(0.4, "#ffffff"), (0.8, "#e0e0e0")])   # faint gaps between leaf clusters
    col = _mix(nt, 1.0, col, edge, 'MULTIPLY')
    inv = _node(nt, 'ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(vor.outputs['Distance'], inv.inputs[1])
    bp = _node(nt, 'ShaderNodeBump', Strength=0.4, Distance=0.03); nt.links.new(inv.outputs[0], bp.inputs['Height'])
    if snow:
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(geo.outputs['Normal'], sp.inputs[0])
        sf = _ramp(nt, sp.outputs['Z'], [(0.2, '#000000'), (0.45, '#ffffff')])
        col = _mix(nt, sf, col, (*MT.lin('#f2f4f7'), 1))
    nt.links.new(col, b.inputs['Base Color']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    _OC[key] = mat
    return mat


CLUMP_FACET = 34    # foliage: soft low-poly (16 deg read as crumpled paper up close)


def clump(parent, name, r, mat, loc, scale=(1, 1, 1), seed=0, lumpy=0.18, sub=3):
    """organic foliage clump: icosphere with noise-pushed verts (irregular silhouette), smooth shaded"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    off = Vector((seed * 3.17, seed * 1.31, seed * 2.07))
    for v in bm.verts:
        n = v.co.normalized()
        d = _nz.noise(n * 1.6 + off) * 0.6 + _nz.noise(n * 4.0 + off) * 0.4
        v.co = n * r * (1 + lumpy * d)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = G._obj(parent, name, me, mat, loc, (0, 0, 0), scale); ob['facet_deg'] = CLUMP_FACET
    return ob


def tree(name, loc=(0, 0, 0), rot=0, coll=None, h=5.0, leaf='#5a8a40', snow=False, kind='round', seed=None):
    """storybook tree: tapered trunk with two forks, crown of 8-11 lumpy leaf clumps (darker inside/below,
    lighter on top). kind 'round' | 'tall' (poplar) | 'bare' (winter branches)."""
    rnd = random.Random(seed if seed is not None else (hash(name) & 0xffff))
    R = G.root(name, loc, rot, coll)
    bark = MT.noisy('#5e3d26', '#7a5236', 9.0, 0.9, name='bark')
    tr = 0.1 + h * 0.022
    G.cyl(R, 'trunk', tr, h * 0.55, bark, (0, 0, 0), r2=tr * 0.6, seg=12)
    G.cyl(R, 'root_flare', tr * 1.5, 0.18, bark, (0, 0, 0), r2=tr, seg=12)
    top = Vector((0, 0, h * 0.55))
    for k in range(3 if kind != 'bare' else 5):
        a = rnd.uniform(0, 6.28) + k * 2.1; ln = h * rnd.uniform(0.18, 0.28)
        end = top + Vector((math.cos(a) * ln * 0.7, math.sin(a) * ln * 0.7, ln * 0.8))
        G.tube(R, [tuple(top - Vector((0, 0, h * 0.08))), tuple(end)], tr * 0.45, bark, 'branch')
        if kind == 'bare':
            for j in range(3):
                b2 = end + Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0.3, 0.8))) * h * 0.18
                G.tube(R, [tuple(end), tuple(b2)], tr * 0.18, bark, 'twig')
    if kind == 'bare':
        return R
    lm = leaf_mat(leaf, snow); lm_dk = leaf_mat(_tone(leaf, 0.8), snow); lm_lt = leaf_mat(_tone(leaf, 1.12), snow)
    cz = h * (0.68 if kind == 'round' else 0.62)
    rx, rz = (h * 0.24, h * 0.2) if kind == 'round' else (h * 0.13, h * 0.32)
    cr = h * (0.17 if kind == 'round' else 0.12)
    n = 11 if kind == 'round' else 9
    clump(R, 'crown_core', cr * 1.35, lm_dk, (0, 0, cz), seed=rnd.randint(0, 99), lumpy=0.12)
    for i in range(n):
        a = i / n * 6.283 + rnd.uniform(-0.3, 0.3)
        el = rnd.uniform(-0.55, 0.8)
        p = Vector((math.cos(a) * math.cos(el) * rx, math.sin(a) * math.cos(el) * rx, math.sin(el) * rz + cz))
        mat = lm_lt if el > 0.35 else (lm_dk if el < -0.2 else lm)
        clump(R, "crown", cr * rnd.uniform(0.8, 1.1), mat, tuple(p), seed=rnd.randint(0, 999), lumpy=0.2, sub=4)
    clump(R, 'crown_top', cr * 0.95, lm_lt, (rnd.uniform(-0.2, 0.2), 0, cz + rz * 0.95), seed=rnd.randint(0, 99))
    return R


def bush2(name, loc, r=0.45, col='#4f7a3a', coll=None, flowers=None, seed=0, snow=False):
    """leafy shrub: 4-6 lumpy clumps + scattered flower heads (5-petal discs with a centre)"""
    R = G.root(name, loc, 0, coll); rnd = random.Random(seed)
    lm = leaf_mat(col, snow, scale=11.0); lt = leaf_mat(_tone(col, 1.12), snow, scale=11.0)
    for k in range(5):
        p = (rnd.uniform(-r * 0.55, r * 0.55), rnd.uniform(-r * 0.3, r * 0.3), r * rnd.uniform(0.45, 0.75))
        clump(R, 'bush', r * rnd.uniform(0.55, 0.75), lt if p[2] > r * 0.62 else lm, p, scale=(1, 1, 0.85), seed=seed * 7 + k, lumpy=0.22, sub=3)
    if flowers and not snow:
        for k in range(14):
            a = rnd.uniform(0, 6.28); e = rnd.uniform(0.0, 1.1)
            p = Vector((math.cos(a) * math.cos(e) * r * 0.85, math.sin(a) * math.cos(e) * r * 0.6, r * 0.55 + math.sin(e) * r * 0.55))
            fc = flowers[k % len(flowers)]
            G.ball(R, 'flower', 0.04, m(fc, 0.75), tuple(p), scale=(1, 1, 0.6), seg=10, rings=6)
            G.ball(R, 'flower_eye', 0.014, m('#f6d36b' if fc != '#f6c453' else '#c4532f', 0.7), tuple(p + p.normalized() * 0.02), seg=6, rings=4)
    return R


def blade_mat(col="#6f8c3c"):
    """grass blade: ground green at the root -> sunlit yellow-green at the tip (by world height)"""
    key = ("blade", col)
    if key in _OC:
        return _OC[key]
    mat, nt, b = MT._new("blade_" + col.lstrip("#"), 0.9, spec=0.15)
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(MT._posnode(nt), sp.inputs[0])
    nt.links.new(_ramp(nt, sp.outputs["Z"], [(0.0, _tone(col, 0.85)), (0.07, _tone(col, 1.15)), (0.12, "#a8b860")]), b.inputs["Base Color"])
    _OC[key] = mat
    return mat


def grass_tufts(x0, x1, y0, y1, n=2500, seed=1, col="#6f8c3c", h=(0.03, 0.08), snow=False, z=0.0):
    """one mesh of thin grass blades (3-blade tufts) scattered over a patch, for foreground ground detail"""
    rnd = random.Random(seed); verts = []; faces = []
    for i in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
        for j in range(3):
            a = rnd.uniform(0, 3.14); hh = rnd.uniform(*h); w = rnd.uniform(0.006, 0.011)
            lean = Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), 1)) * hh
            dx, dy = math.cos(a) * w, math.sin(a) * w
            bx, by = x + rnd.uniform(-0.015, 0.015), y + rnd.uniform(-0.015, 0.015)
            k = len(verts)
            verts += [(bx - dx, by - dy, 0), (bx + dx, by + dy, 0), (bx + lean.x, by + lean.y, lean.z)]
            faces.append((k, k + 1, k + 2))
    me = bpy.data.meshes.new('grass_tufts'); me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new('grass_tufts', me); bpy.context.scene.collection.objects.link(ob); ob.location.z = z
    gm = MT.matte("#eef0f2", 0.9, 0.05) if snow else blade_mat(col)
    me.materials.append(gm)
    return ob


def backdrop(y, x0=-30, x1=30, seed=4, snow=False, night=False, hills=True, n=16):
    """far distance: soft rolling hill + a hazy treeline (bluer, lighter, less contrast = aerial perspective)"""
    rnd = random.Random(seed)
    haze = '#7f9a78' if not snow else '#cfd8e0'
    if night:
        haze = '#1a2630'
    if hills:
        hm = MT.matte('#8aa36a' if not snow else '#e4e9ee', 0.95, 0.04) if not night else m('#0e1418')
        for k in range(3):
            G.ball(None, 'hill', 1.0, hm, (x0 + (x1 - x0) * (k + 0.5) / 3 + rnd.uniform(-3, 3), y + 6 + k * 2, -2.0),
                   scale=(rnd.uniform(14, 20), 6, rnd.uniform(3.2, 4.4)), seg=32, rings=16)
    lm = leaf_mat(haze, snow, scale=1.6)
    for k in range(n):
        x = x0 + (x1 - x0) * k / (n - 1) + rnd.uniform(-1, 1)
        s = rnd.uniform(1.6, 2.8)
        clump(None, 'far_tree', s, lm, (x, y + rnd.uniform(-1, 1), s * 0.9 + rnd.uniform(-0.3, 0.3)), scale=(1, 0.8, 1.15), seed=k + seed * 11, lumpy=0.22, sub=2)


# route the old helpers + the shared grass strip to the new look (rooms_v2 only)
def lawn(snow=False):
    return grass_mat(snow)


def bush(name, loc, r=0.45, col='#4f7a3a', coll=None, flowers=None, seed=0):
    return bush2(name, loc, r, col, coll, flowers, seed)


P2.grass = lambda snow=False: grass_mat(snow, stripes=False)


def school_bus(name, loc=(0, 0, 0), rot=0, coll=None, door_open=True, snow=False, number='27', lights_on=False):
    """classic yellow school bus, front (engine hood) at +X, door on the +Y side behind the front wheel.
    Rounded roof, 9 window bays a side with yellow pillars, 3 black rub rails, SCHOOL BUS lettering,
    folding glass door (open = dark entry + steps), mirrors, amber/red warning lights, dual rear wheels."""
    R = G.root(name, loc, rot, coll)
    yel = MT.matte('#efb21a', 0.55, 0.03); blk = MT.matte('#1f1d1c', 0.6, 0.03); glass = MT.matte('#2c3a48', 0.55, 0.04)
    chrome = MT.metal('#c7cacd', 0.35); tyre = MT.matte('#1b1a19', 0.85, 0.03); hub = MT.matte('#d8d4cc', 0.5)
    L0, L1, Wd = -4.3, 3.0, 2.4
    cx = (L0 + L1) / 2; Lb = L1 - L0
    G.box(R, 'lower', (Lb, Wd, 1.3), yel, (cx, 0, 1.15), bevel=0.06, seg=2)
    G.box(R, 'upper', (Lb, Wd - 0.06, 0.9), yel, (cx, 0, 2.2), bevel=0.04, seg=2)
    G.box(R, 'roof', (Lb + 0.02, Wd - 0.04, 0.34), yel, (cx, 0, 2.72), bevel=0.15, seg=4)
    G.box(R, 'roof_cap', (Lb - 0.3, Wd - 0.5, 0.06), MT.matte('#f4efe4', 0.6), (cx, 0, 2.9), bevel=0.03)
    if snow:
        G.box(R, 'roof_snow', (Lb - 0.2, Wd - 0.3, 0.1), MT.matte('#f4f6f8', 0.9, 0.03), (cx, 0, 2.93), bevel=0.05, seg=3)
    for z in (0.78, 1.2, 1.62):
        G.box(R, 'rub_rail', (Lb + 0.02, Wd + 0.03, 0.055), blk, (cx, 0, z), bevel=0.01)
    G.box(R, 'skirt', (Lb - 0.2, Wd - 0.1, 0.25), blk, (cx, 0, 0.55))
    # windows both sides
    bay = (Lb - 1.4) / 9
    for s in (-1, 1):
        for k in range(9):
            x = L0 + 0.5 + bay * (k + 0.5)
            G.box(R, 'bus_window', (bay - 0.12, 0.03, 0.62), glass, (x, s * (Wd / 2 - 0.02), 2.2), bevel=0.02)
            G.box(R, 'win_split', (bay - 0.12, 0.035, 0.03), yel, (x, s * (Wd / 2 - 0.015), 2.3))
        G.box(R, 'sill_line', (Lb - 1.2, 0.04, 0.04), blk, (cx - 0.2, s * (Wd / 2), 1.86))
        # lettering + number on the window band below
        t = G.text(R, 'SCHOOL BUS', 0.3, blk, (cx - 0.3, s * (Wd / 2 + 0.003), 2.6), rot=(math.radians(90), 0, 0 if s < 0 else math.pi), font='C:/Windows/Fonts/arialbd.ttf')
        G.text(R, number, 0.22, blk, (L0 + 0.6, s * (Wd / 2 + 0.003), 1.42), rot=(math.radians(90), 0, 0 if s < 0 else math.pi), font='C:/Windows/Fonts/arialbd.ttf')
        G.box(R, 'side_reflector', (0.1, 0.02, 0.06), MT.emission('#ff9a2a', 1.5), (L1 - 0.3, s * (Wd / 2 + 0.01), 1.0))
        G.box(R, 'side_reflector', (0.1, 0.02, 0.06), MT.emission('#ff3a2a', 1.5), (L0 + 0.2, s * (Wd / 2 + 0.01), 1.0))
    # wheels with arches
    for x, dual in ((L1 - 0.65, False), (L0 + 1.4, True)):
        for s in (-1, 1):
            G.cyl(R, 'wheel_arch', 0.6, 0.04, blk, (x, s * (Wd / 2 + 0.005), 0.6), rot=(math.radians(90), 0, 0), seg=28)
            G.cyl(R, 'tyre', 0.5, 0.32 if not dual else 0.5, tyre, (x, s * (Wd / 2 - 0.22), 0.5), rot=(math.radians(90), 0, 0), seg=28)
            G.cyl(R, 'hub', 0.26, 0.04, hub, (x, s * (Wd / 2 - 0.04 + 0.02), 0.5), rot=(math.radians(90), 0, 0), seg=20)
            G.cyl(R, 'hub_cap', 0.1, 0.06, chrome, (x, s * (Wd / 2 - 0.02 + 0.03), 0.5), rot=(math.radians(90), 0, 0), seg=14)
    # hood + front
    G.box(R, 'hood', (1.35, Wd - 0.3, 0.95), yel, (L1 + 0.6, 0, 1.15), bevel=0.14, seg=3)
    G.box(R, 'hood_top', (1.2, Wd - 0.5, 0.06), yel, (L1 + 0.6, 0, 1.64), bevel=0.03)
    G.box(R, 'grille', (0.04, 1.0, 0.55), MT.stripes('#d8d4cc', '#5a5650', freq=24.0, axis='Z', name='grille'), (L1 + 1.28, 0, 1.15), bevel=0.01)
    G.box(R, 'bumper', (0.2, Wd + 0.05, 0.24), blk, (L1 + 1.35, 0, 0.62), bevel=0.04)
    for s in (-1, 1):
        G.cyl(R, 'headlight', 0.12, 0.06, MT.emission('#fff1c8', 3.0 if lights_on else 0.6), (L1 + 1.29, s * 0.78, 1.2), rot=(0, math.radians(90), 0), seg=18)
        G.cyl(R, 'headlight_rim', 0.15, 0.04, chrome, (L1 + 1.27, s * 0.78, 1.2), rot=(0, math.radians(90), 0), seg=18)
        G.ball(R, 'fender', 0.55, yel, (L1 + 0.55, s * (Wd / 2 - 0.25), 0.75), scale=(1.3, 0.55, 0.7), seg=20, rings=10)
        # mirror on a bent arm
        G.tube(R, [(L1 + 0.05, s * (Wd / 2 - 0.05), 2.2), (L1 + 0.35, s * (Wd / 2 + 0.25), 2.25), (L1 + 0.4, s * (Wd / 2 + 0.3), 1.95)], 0.02, blk, 'mirror_arm')
        G.box(R, 'mirror', (0.08, 0.22, 0.36), blk, (L1 + 0.42, s * (Wd / 2 + 0.32), 1.9), bevel=0.03)
        for k, c in enumerate(('#ff9a2a', '#e8382a')):
            for xx in (L1 + 0.02, L0 - 0.02):
                G.cyl(R, 'warn_light', 0.09, 0.04, MT.emission(c, 4.0 if lights_on else 0.8), (xx, s * (0.55 + k * 0.25), 2.68), rot=(0, math.radians(90), 0), seg=14)
                G.cyl(R, 'warn_hood', 0.12, 0.05, blk, (xx, s * (0.55 + k * 0.25), 2.68), rot=(0, math.radians(90), 0), seg=14)
    G.box(R, 'windshield', (0.04, Wd - 0.3, 0.8), glass, (L1 + 0.01, 0, 2.2), bevel=0.02)
    G.box(R, 'windshield_split', (0.05, 0.05, 0.8), yel, (L1 + 0.02, 0, 2.2))
    G.box(R, 'dest_sign', (0.04, 1.2, 0.18), blk, (L1 + 0.02, 0, 2.72), bevel=0.01)
    G.text(R, 'SCHOOL BUS', 0.11, MT.emission('#ffc84a', 1.6), (L1 + 0.05, 0, 2.72), rot=(math.radians(90), 0, math.radians(90)), font='C:/Windows/Fonts/arialbd.ttf')
    # door on +Y behind the front wheel
    dx0, dx1 = L1 - 1.25, L1 - 0.05
    if door_open:
        G.box(R, 'door_void', (dx1 - dx0, 0.05, 1.85), MT.matte('#2a2420', 0.9), ((dx0 + dx1) / 2, Wd / 2 + 0.005, 1.48))
        G.box(R, 'step1', (dx1 - dx0 - 0.1, 0.35, 0.06), blk, ((dx0 + dx1) / 2, Wd / 2 - 0.12, 0.62))
        G.box(R, 'step2', (dx1 - dx0 - 0.1, 0.35, 0.06), blk, ((dx0 + dx1) / 2, Wd / 2 - 0.4, 0.95))
        G.box(R, 'step_edge', (dx1 - dx0 - 0.1, 0.04, 0.03), MT.matte('#f2c94c', 0.6), ((dx0 + dx1) / 2, Wd / 2 + 0.04, 0.66))
        for k, x in enumerate((dx0 + 0.08, dx1 - 0.08)):
            G.box(R, 'door_leaf', (0.06, 0.5, 1.8), glass, (x, Wd / 2 + 0.25, 1.5), rot=(0, 0, math.radians(80 if k else -80)), bevel=0.01)
        G.rod(R, (dx0 + 0.25, Wd / 2 - 0.2, 0.7), (dx0 + 0.25, Wd / 2 - 0.2, 2.1), 0.02, chrome, 'grab_rail', seg=8)
    else:
        for k in range(2):
            x = dx0 + (dx1 - dx0) * (0.25 + k * 0.5)
            G.box(R, 'door_leaf', ((dx1 - dx0) / 2 - 0.04, 0.04, 1.8), glass, (x, Wd / 2 + 0.01, 1.5), bevel=0.01)
    G.box(R, 'door_frame', (dx1 - dx0 + 0.1, 0.03, 0.08), blk, ((dx0 + dx1) / 2, Wd / 2 + 0.02, 2.42))
    # rear: emergency door + tail lights
    G.box(R, 'rear_door', (0.03, 1.0, 1.9), yel, (L0 - 0.01, 0, 1.55), bevel=0.01)
    G.box(R, 'rear_glass', (0.04, 0.8, 0.7), glass, (L0 - 0.015, 0, 2.15), bevel=0.01)
    for s in (-1, 1):
        G.cyl(R, 'tail', 0.1, 0.04, MT.emission('#e8382a', 2.0), (L0 - 0.02, s * 0.95, 1.0), rot=(0, math.radians(90), 0), seg=16)
    return R


# ============================================================ POLISH 2 (Dec 8): wingback, afghan, house bodies, garage bits
def prism(parent, name, prof, thick, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.012):
    """extrude a side profile [(y, z), ...] across X (thickness thick, centred), soft bevelled edges"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    a = [bm.verts.new((-thick / 2, y, z)) for y, z in prof]
    b = [bm.verts.new((thick / 2, y, z)) for y, z in prof]
    bm.faces.new(a); bm.faces.new(b)
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = G._obj(parent, name, me, mat, loc, rot)
    if bevel:
        bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 2; bv.limit_method = 'ANGLE'
    return ob


def granny_mat(cols=('#c4322a', '#e9c46a', '#2f6b9a', '#3f7a46', '#e9573f', '#f2b6c4', '#7a3a6a'), border='#2b2522', sq=0.09, name='granny'):
    """crocheted granny-square afghan: grid of squares with concentric colour rings + dark border, faint stitch bump"""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    N, P_ = 8, 48; S = N * P_
    rnd = random.Random(5)
    img = np.zeros((S, S, 4), np.float32); img[..., 3] = 1
    yy, xx = np.mgrid[0:P_, 0:P_]
    ring = np.maximum(np.abs(xx - (P_ - 1) / 2), np.abs(yy - (P_ - 1) / 2))      # 0 centre .. ~23.5 edge
    for i in range(N):
        for j in range(N):
            cs = rnd.sample(cols, 3)
            tile = np.zeros((P_, P_, 3), np.float32)
            for lim, c in ((24, border), (20, '#efe4cc'), (15, cs[0]), (10, cs[1]), (5, cs[2])):
                mask = ring < lim
                tile[mask] = np.array(_rgb(c))
            img[i * P_:(i + 1) * P_, j * P_:(j + 1) * P_, :3] = tile
    im = bpy.data.images.new(name, S, S, alpha=False); im.pixels.foreach_set(img.ravel()); im.pack()
    mat, nt, b = MT._new(name, 0.95, 0.3)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / (sq * N),) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; tx.interpolation = 'Closest'; tx.projection = 'BOX'; tx.projection_blend = 0.3
    nt.links.new(mp.outputs['Vector'], tx.inputs['Vector']); nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    mat.name = name
    return mat


def wingback(name, loc=(0, 0, 0), rot=0, coll=None, colour='#7a3a4a', wood_='#5a361e', afghan=True, ottoman=True):
    """proper wingback armchair (front -Y, loc = floor centre): each wing is ONE piece with the arm - it rises from the
    back, sweeps forward and curves down into a rolled arm. Camel-top back, loose seat cushion, piping, turned legs,
    optional granny-square afghan over the back + matching ottoman."""
    R = G.root(name, loc, rot, coll)
    fab = MT.weave(colour, 150.0, bump=0.2); pip = m(_tone(colour, 0.72), 0.8); wd = wood(wood_, 3)
    for sx in (-1, 1):
        for sy, h in ((-0.33, 0.13), (0.33, 0.13)):
            G.cyl(R, 'leg', 0.028, h, wd, (sx * 0.34, sy, 0), r2=0.018, seg=10)
            G.cyl(R, 'leg_cap', 0.034, 0.02, wd, (sx * 0.34, sy, h - 0.01), seg=10)
    G.box(R, 'base', (0.8, 0.78, 0.27), fab, (0, 0.0, 0.25), bevel=0.035, seg=3)
    G.box(R, 'base_welt', (0.81, 0.79, 0.018), pip, (0, 0.0, 0.125), bevel=0.008)
    G.box(R, 'seat', (0.62, 0.68, 0.13), fab, (0, -0.06, 0.445), bevel=0.05, seg=3)
    G.box(R, 'seat_pipe', (0.63, 0.69, 0.014), pip, (0, -0.06, 0.505), bevel=0.007)
    tilt = (math.radians(-8), 0, 0)
    G.box(R, 'back', (0.7, 0.16, 0.76), fab, (0, 0.32, 0.76), rot=tilt, bevel=0.04, seg=3)
    G.cyl(R, 'camel_top', 0.085, 0.7, fab, (-0.35, 0.37, 1.12), rot=(0, math.radians(90), 0), seg=18)
    G.box(R, 'back_cushion', (0.58, 0.13, 0.6), fab, (0, 0.2, 0.8), rot=tilt, bevel=0.055, seg=3)
    prof = [(0.4, 0.12), (0.4, 1.08), (0.33, 1.16), (0.2, 1.15), (0.1, 1.08), (0.03, 0.97), (-0.01, 0.84),
            (-0.04, 0.73), (-0.1, 0.68), (-0.3, 0.665), (-0.38, 0.655), (-0.42, 0.6), (-0.42, 0.12)]
    for sx in (-1, 1):
        S = G.root(name + '_side', (sx * 0.37, 0, 0), sx * 3.0); S.parent = R
        prism(S, 'wing_arm', prof, 0.12, fab, bevel=0.02)
        G.cyl(S, 'arm_roll', 0.06, 0.5, fab, (sx * 0.035, -0.42, 0.62), rot=(math.radians(-90), 0, 0), seg=16)
        G.cyl(S, 'arm_scroll', 0.064, 0.025, pip, (sx * 0.035, -0.425, 0.62), rot=(math.radians(90), 0, 0), seg=16)
        pts = [(sx * 0.064, y, z) for (y, z) in ((0.33, 1.165), (0.2, 1.155), (0.1, 1.088), (0.03, 0.978), (-0.01, 0.846),
                                                (-0.04, 0.738), (-0.1, 0.69))]
        G.tube(S, pts, 0.009, pip, 'wing_piping')
    if afghan:
        am = granny_mat()
        A = G.root(name + '_afghan', (0.06, 0, 0), 0); A.parent = R
        G.box(A, 'afghan_top', (0.5, 0.24, 0.022), am, (0, 0.36, 1.2), rot=(math.radians(-12), 0, 0), bevel=0.01)
        G.box(A, 'afghan_front', (0.5, 0.022, 0.42), am, (0, 0.115, 0.97), rot=tilt, bevel=0.01)
        G.cyl(A, 'afghan_fold', 0.035, 0.5, am, (-0.25, 0.17, 1.17), rot=(0, math.radians(90), 0), seg=10)
        G.box(R, 'crochet_pillow', (0.3, 0.1, 0.28), am, (0.12, 0.08, 0.66), rot=(math.radians(-20), math.radians(10), math.radians(-6)), bevel=0.04, seg=3)
        for k in range(17):
            G.box(A, 'tassel', (0.008, 0.008, 0.05), m('#c4322a' if k % 2 else '#e9c46a'), (-0.24 + k * 0.03, 0.085, 0.735), rot=tilt)
    if ottoman:
        O = G.root(name + '_ottoman', (0.05, -0.85, 0), 4); O.parent = R
        for sx in (-1, 1):
            for sy in (-1, 1):
                G.cyl(O, 'leg', 0.024, 0.1, wd, (sx * 0.22, sy * 0.15, 0), r2=0.016, seg=10)
        G.box(O, 'ottoman', (0.56, 0.42, 0.24), fab, (0, 0, 0.21), bevel=0.05, seg=3)
        G.box(O, 'ottoman_pipe', (0.57, 0.43, 0.014), pip, (0, 0, 0.32), bevel=0.007)
        for bx in (-0.14, 0.0, 0.14):
            for by in (-0.08, 0.08):
                G.ball(O, 'tuft_button', 0.012, pip, (bx + (0.07 if by > 0 else -0.07), by, 0.333), scale=(1, 1, 0.5), seg=8, rings=4)
    return R


def gable_body(name, x0, x1, y, h, depth=6.0, pitch=33, siding=None, roof_col='#7a3a2a', trim=TRIM, over=0.35, chimney=True):
    """house body behind a house_front (use eave=False there): side walls, gable triangles, two-slope shingled roof
    with overhangs, rake + fascia boards, gutter, ridge cap, chimney"""
    R = G.root(name + '_body', ((x0 + x1) / 2, y, 0), 0)
    W = x1 - x0; half = depth / 2; p = math.radians(pitch); rise = math.tan(p) * half
    sm = siding or m('#e2c896'); tm = m(trim, 0.6)
    for sx in (-1, 1):
        G.box(R, 'side_wall', (0.12, depth, h), sm, (sx * (W / 2 - 0.06), half, h / 2))
        prism(R, 'gable', [(0.0, h), (depth, h), (half, h + rise)], 0.12, sm, loc=(sx * (W / 2 - 0.06), 0, 0), bevel=0)
    G.box(R, 'back_wall', (W, 0.12, h), sm, (0, depth - 0.06, h / 2))
    sl = half / math.cos(p) + over
    shingle = MT.stripes(roof_col, TX._darker(roof_col, 0.82), freq=7.0, axis='Z', name='shingle_' + roof_col.lstrip('#'))
    cz = (2 * h + rise - over * math.sin(p)) / 2 + 0.06
    for s, cy in ((1, (half - over * math.cos(p)) / 2), (-1, half + (half + over * math.cos(p)) / 2)):
        G.box(R, 'roof', (W + 2 * over, sl, 0.09), shingle, (0, cy, cz), rot=(s * p, 0, 0), bevel=0.01)
        for sx in (-1, 1):
            G.box(R, 'rake', (0.07, sl, 0.16), tm, (sx * (W / 2 + over - 0.035), cy, cz - 0.07), rot=(s * p, 0, 0), bevel=0.004)
        ey = -over * math.cos(p) if s > 0 else depth + over * math.cos(p)
        G.box(R, 'fascia', (W + 2 * over, 0.05, 0.18), tm, (0, ey, h - over * math.sin(p) - 0.02), bevel=0.004)
        G.box(R, 'gutter', (W + 2 * over, 0.1, 0.08), MT.metal('#b9bcc0', 0.5), (0, ey - s * 0.06, h - over * math.sin(p) - 0.04), bevel=0.01)
    G.box(R, 'ridge', (W + 2 * over, 0.2, 0.08), m(TX._darker(roof_col, 0.7), 0.8), (0, half, h + rise + 0.1), bevel=0.02)
    if chimney:
        G.box(R, 'chimney', (0.5, 0.5, 1.6), m('#9a4a3a', 0.85), (W * 0.28, half + 0.9, h + rise - 0.1), bevel=0.01)
        G.box(R, 'chimney_cap', (0.6, 0.6, 0.08), m('#6a6460', 0.8), (W * 0.28, half + 0.9, h + rise + 0.72), bevel=0.01)
    return R


def neighbour(name, x0, x1, y, h=3.3, col='#c9a27a', roof='#5a3a2a', night=False, door=True, depth=7.0, seed=0):
    """quick full house (front + body) for wide outdoor shots: two windows, door, flower boxes, bush"""
    W = x1 - x0
    win = ((-W * 0.3, 1.9, 0.85, 1.05), (W * 0.3, 1.9, 0.85, 1.05))
    house_front(name, x0, x1, y, h=h, siding_col=col, roof_col=roof, door=0.0 if door else None, door_col=('#2f6b6b', '#c4322a', '#3f6b45', '#2f4f6f')[seed % 4],
                night=night, windows=win, found=0.35, eave=False)
    gable_body(name, x0, x1, y, h, depth=depth, pitch=32, siding=P2.siding(col), roof_col=roof, chimney=seed % 2 == 0)
    bush(name + '_bush', ((x0 + x1) / 2 - W * 0.3, y - 0.5, 0), r=0.45, flowers=('#f2b6c4', '#fbf8f1'), seed=seed)
