"""Maybeville painted faces: 3 texture layers on a lon/lat sphere UV (front = -Y).
  base  (per character): skin, blush, nose shade, optional beard / freckles
  eyes  (shared, RGBA):  eyes + brows + tears  -> EYES states
  mouth (shared, RGBA):  mouth shapes          -> MOUTHS states
EXPR maps an expression name to (eyes, mouth). Gaze = UV offset on the eye layer (eyes look around).
Coordinates while painting: X = lon*cos(lat) (deg), Y = lat (deg); face centre (0,0), +Y up."""
import math
import numpy as np
import bpy

W, H = 1024, 512
SX, YOFF = 0.9, 2.0   # tinyplanetlab layout: features closer together and higher on the egg head (Dec 3 rebuild)
_grid = None


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def _XY():
    global _grid
    if _grid is None:
        v, u = np.mgrid[0:H, 0:W]
        lon = (u / (W - 1) - 0.5) * 360.0; lat = (v / (H - 1) - 0.5) * 180.0
        _grid = (lon * np.cos(np.radians(lat)) / SX, lat - YOFF, np.abs(lon) < 100)
    return _grid


def _sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


class Canvas:
    def __init__(self, base=None):
        self.X, self.Y, self.front = _XY()
        self.rgb = np.zeros((H, W, 3)); self.a = np.zeros((H, W))
        if base is not None:
            self.rgb[:] = hexc(base); self.a[:] = 1

    def put(self, alpha, col, opacity=1.0):
        al = np.clip(alpha, 0, 1) * opacity * self.front
        c = hexc(col)
        out_a = al + self.a * (1 - al)
        self.rgb = (self.rgb * (self.a * (1 - al))[..., None] + c * al[..., None]) / np.maximum(out_a, 1e-6)[..., None]
        self.a = out_a

    def cut(self, alpha):
        """erase (used for eyelids cutting the eye oval)"""
        self.a = self.a * (1 - np.clip(alpha, 0, 1))

    # shapes -----------------------------------------------------------
    def sell(self, cx, cy, rx, ry, n=3.0, rot=0.0, soft=0.4):
        """superellipse (rounded rectangle) - the angular tinyplanetlab eye / brow shape"""
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        dx, dy = self.X - cx, self.Y - cy
        xr, yr = dx * c + dy * s, -dx * s + dy * c
        d = (np.abs(xr / rx) ** n + np.abs(yr / ry) ** n) ** (1.0 / n)
        e = soft / max(min(rx, ry), 0.3)
        return 1 - _sm(1 - e, 1 + e, d)

    def ell(self, cx, cy, rx, ry, rot=0.0, soft=0.5):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        dx, dy = self.X - cx, self.Y - cy
        xr, yr = dx * c + dy * s, -dx * s + dy * c
        d = np.sqrt((xr / rx) ** 2 + (yr / ry) ** 2)
        e = soft / max(min(rx, ry), 0.3)
        return 1 - _sm(1 - e, 1 + e, d)

    def arc(self, cx, cy, w, curve, th, soft=0.45, wob=0.0):
        """band along y = cy + curve*(dx/w)^2 (+wobble), |dx| < w.  curve>0: U (smile), <0: n (frown / happy eye)"""
        dx = self.X - cx
        yc = cy + curve * (dx / w) ** 2 + wob * np.sin(dx * 1.4)
        band = 1 - _sm(th * 0.5, th * 0.5 + soft, np.abs(self.Y - yc))
        ends = 1 - _sm(w - soft, w + soft, np.abs(dx))
        return band * ends

    def below(self, cx, cy, w, curve):
        """region under the curve y = cy + curve*(dx/w)^2 (to make open mouths)"""
        dx = self.X - cx
        return _sm(-0.4, 0.4, (cy + curve * (dx / w) ** 2) - self.Y)

    def rgba(self):
        return np.concatenate([self.rgb, self.a[..., None]], axis=2).astype(np.float32)


# ------------------------------------------------------------------ base layer (per character)
def paint_base(skin='#d48850', blush=0.0, beard=None, stubble=False, freckles=False, wrinkles=False):
    c = Canvas(skin)
    for sx in (-1, 1):
        c.put(c.ell(sx * 23, -9, 6.5, 4.5, soft=4.0), '#f08a7e', blush)
    pass                                                                # no painted nose (tinyplanetlab faces have none)
    if freckles:
        rng = np.random.default_rng(3)
        for _ in range(14):
            sx = rng.choice([-1, 1]); c.put(c.ell(sx * rng.uniform(14, 28), rng.uniform(-8, -1), 0.55, 0.55, soft=0.3), '#b0704f', 0.7)
    if wrinkles:
        for sx in (-1, 1):
            c.put(c.arc(sx * 25, 4, 2.2, -0.8, 0.5, soft=0.35), '#b98266', 0.6)   # crow's feet
            c.put(c.arc(sx * 8, -13, 3.0, 1.2, 0.5, soft=0.35), '#c08a70', 0.5)   # smile lines
    if beard:
        bd = c.ell(0, -26, 33, 17, soft=2.0) * (c.Y < -9)
        side = c.ell(0, -16, 36, 18, soft=1.6) * (np.abs(c.X) > 27) * (c.Y < 0)
        c.put(np.maximum(bd, side), beard, 0.5 if stubble else 0.96)
        if not stubble:
            c.put(c.ell(0, -13.5, 8.5, 2.6, soft=1.0), beard)
            c.put(c.ell(0, -21, 7.5, 3.6, soft=1.0), '#c98a72', 0.75)          # lip patch so the mouth reads
    return c.rgba()


# ------------------------------------------------------------------ eyes layer
EYE = '#0d0b0a'; BROW = '#1e0f08'
EYE_K = 3.5     # big flat black eyes (user screenshots Dec 3)
TEAR = '#8fc6ee'
EX, EY = 19.0, -4.0


def paint_eyes(state='open', brow_col=BROW):
    """REMODEL Dec 4 from a tinyplanetlab channel scan: solid black ovals (a bit taller than wide), WHITE eyes with a
    black pupil for nervous / surprised, thin ^^ arcs for happy, thin short brows set a little higher."""
    c = Canvas()
    tilt, by, brx, bth = -3, 14.5, 6.2, 1.25
    X0, Y0 = c.X, c.Y
    if state in ('sad', 'teary', 'worried'):
        tilt, by = 16, 15.0
    elif state == 'surprised':
        tilt, by = 2, 17.0
    elif state == 'angry':
        tilt, by = -18, 12.5
    elif state in ('sleepy', 'blink', 'happy', 'cry'):
        by = 13.5
    elif state == 'scared':
        tilt, by = 20, 17.0
    elif state == 'annoyed':
        tilt, by = -6, 12.8
    elif state == 'squint':
        tilt, by = -14, 12.3
    elif state == 'proud':
        tilt, by = -2, 16.0
    elif state == 'heart':
        tilt, by = 4, 16.5
    elif state == 'determined':
        tilt, by = -16, 12.8
    brow = {-1: (by, tilt), 1: (by, tilt)}
    if state == 'confused':                                   # one brow up, one brow down
        brow = {-1: (17.2, 10), 1: (12.6, -12)}
    for sx in (-1, 1):
        cx = sx * EX
        c.X = cx + (X0 - cx) / EYE_K; c.Y = EY + (Y0 - EY) / EYE_K
        if state in ('open', 'sad', 'angry', 'teary', 'look', 'confused', 'determined'):
            ry = 1.55 if state == 'angry' else 1.75 if state == 'determined' else 2.0
            c.put(c.sell(cx, EY, 1.55, ry, n=2.0, soft=0.12), EYE)                # solid black oval
            if state == 'teary':
                c.put(c.ell(cx, EY - 2.6, 1.9, 0.6, soft=0.4), TEAR, 0.9)
        elif state in ('worried', 'surprised'):
            big = 1.15 if state == 'surprised' else 1.0
            c.put(c.ell(cx, EY + 0.2, 2.2 * big, 2.4 * big, soft=0.15), '#fbf8f2')  # white eye
            c.put(c.arc(cx, EY + 0.2, 2.2 * big, 0, 0.35, soft=0.1) * 0, EYE)
            c.put(c.ell(cx, EY + 0.2, 2.2 * big + 0.25, 2.4 * big + 0.25, soft=0.15) * (1 - c.ell(cx, EY + 0.2, 2.2 * big, 2.4 * big, soft=0.15)), EYE)  # thin dark rim
            c.put(c.ell(cx, EY + 0.1, 0.85, 1.0, soft=0.12), EYE)                  # black pupil
        elif state == 'sleepy':
            c.put(c.sell(cx, EY - 0.6, 1.55, 1.2, n=2.0, soft=0.12) * (c.Y < EY - 0.1), EYE)
            c.put(c.arc(cx, EY - 0.1, 1.9, 0.0, 0.45, soft=0.25), EYE)
        elif state == 'blink':
            c.put(c.arc(cx, EY - 0.4, 1.9, 0.5, 0.5, soft=0.25), EYE)
        elif state == 'happy':
            c.put(c.arc(cx, EY + 0.4, 2.0, -1.4, 0.55, soft=0.25), EYE)              # thin ^^
        elif state == 'cry':
            c.put(c.arc(cx, EY - 0.2, 2.0, 0.8, 0.55, soft=0.25), EYE)
            c.put(c.ell(cx, EY - 7.5, 0.6, 5.5, soft=0.5), TEAR, 0.75)
        elif state == 'annoyed':                                   # half-closed: flat lid across the top of the eye
            c.put(c.sell(cx, EY, 1.55, 2.0, n=2.0, soft=0.12) * _sm(0.35, -0.05, c.Y - (EY + 0.2)), EYE)
            c.put(c.arc(cx, EY + 0.25, 2.0, 0.0, 0.5, soft=0.2), EYE)
        elif state == 'scared':                                    # white eyes, tiny pupils
            c.put(c.ell(cx, EY + 0.3, 2.3, 2.5, soft=0.15), '#fbf8f2')
            c.put(c.ell(cx, EY + 0.3, 2.55, 2.75, soft=0.15) * (1 - c.ell(cx, EY + 0.3, 2.3, 2.5, soft=0.15)), EYE)
            c.put(c.ell(cx, EY + 0.2, 0.55, 0.65, soft=0.12), EYE)
        elif state == 'squint':                                    # screwed-up > < eyes
            c.put(c.arc(cx, EY - 0.1, 1.9, -0.2 * sx, 0.55, soft=0.25), EYE)
            c.put(c.arc(cx, EY + 0.45, 1.6, 0.9, 0.45, soft=0.25) * (np.abs(c.X - cx) < 1.4), EYE)
        elif state == 'proud':                                     # content closed eyes (flat-bottomed arcs)
            c.put(c.arc(cx, EY + 0.2, 2.0, -1.0, 0.55, soft=0.25), EYE)
        elif state == 'heart':                                     # heart eyes
            HC = '#d9334a'
            lobes = np.maximum(c.ell(cx - 0.8, EY + 0.55, 1.05, 1.0, soft=0.15), c.ell(cx + 0.8, EY + 0.55, 1.05, 1.0, soft=0.15))
            tri = _sm(-0.15, 0.15, (c.Y - (EY - 2.2)) * 0.82 - np.abs(c.X - cx)) * _sm(0.15, -0.15, c.Y - (EY + 0.6))
            c.put(np.maximum(lobes, tri), HC)
        elif state == 'wink':
            if sx < 0:
                c.put(c.sell(cx, EY, 1.55, 2.0, n=2.0, soft=0.12), EYE)
            else:
                c.put(c.arc(cx, EY + 0.4, 2.0, -1.4, 0.55, soft=0.25), EYE)
        c.X, c.Y = X0, Y0
        bby, btl = brow[sx]
        c.put(c.sell(sx * 19.5, bby, brx, bth, n=4.0, rot=-sx * btl, soft=0.15), brow_col)   # thin short brow
    return c.rgba()


# ------------------------------------------------------------------ mouth layer
MOUTH = '#1a0f0c'; INSIDE = '#2e1210'; TONGUE = '#7a3a30'; TEETH = '#fbf6ee'; LIP = '#d27f72'
MY = -33.0


MOUTH_K = 2.0   # tinyplanetlab mouths are small thin lines


BLUSH = '#ee8a86'


def paint_mouth(state='soft'):
    c = Canvas()
    if state.endswith('_blush'):                              # Dec 8: rosy cheeks under the eyes (soft, flat)
        state = state[:-6]
        for sx in (-1, 1):
            c.put(c.ell(sx * 24.0, -15.5, 5.6, 3.3, soft=1.4), BLUSH, 0.85)
    c.X = c.X / MOUTH_K; c.Y = MY + (c.Y - MY) / MOUTH_K
    if state == 'flat':
        c.put(c.arc(0, MY, 3.4, 0.2, 0.85), MOUTH)                 # short thin line
    elif state == 'soft':
        c.put(c.arc(0, MY, 4.4, 1.5, 0.85), MOUTH)                 # small soft curve
    elif state == 'smile':
        c.put(c.arc(0, MY, 6.5, 2.8, 0.95), MOUTH)                 # wider thin smile
    elif state in ('grin', 'laugh'):
        rx, depth = (7.0, 5.5) if state == 'grin' else (9.0, 8.0)
        top = MY + 2.2
        reg = c.below(0, top, rx, 1.6) * c.ell(0, top - depth * 0.35, rx, depth * 0.75)
        c.put(reg, INSIDE)                                                  # open D mouth, dark inside
        c.put(reg * c.ell(0, top - depth * 0.7, rx * 0.4, depth * 0.22, soft=0.8), '#8a2e26', 0.8)
        c.put(reg * _sm(-1.9, -1.4, c.Y - top), TEETH)                     # white top teeth band
        c.put(c.arc(0, top, rx, 1.6, 0.7), MOUTH)
    elif state == 'frown':
        c.put(c.arc(0, MY + 2.0, 6.0, -2.6, 1.3), MOUTH)
    elif state == 'wobble':
        c.put(c.arc(0, MY + 2.0, 6.5, -2.2, 1.2, wob=0.45), MOUTH)
    elif state == 'cry_open':
        reg = c.ell(0, MY, 6.2, 3.6) * (1 - c.below(0, MY + 3.2, 6.2, -3.0) * 0)
        reg = reg * _sm(-0.4, 0.4, c.Y - (MY - 3.0 + 1.6 * (c.X / 6.2) ** 2))
        c.put(reg, INSIDE); c.put(reg * c.ell(0, MY - 2.0, 3.0, 1.4, soft=0.8), TONGUE)
    elif state == 'O':
        c.put(c.ell(0, MY, 3.0, 3.8), INSIDE); c.put(c.ell(0, MY - 1.8, 1.8, 1.2, soft=0.6), TONGUE)
    elif state == 'whistle':
        c.put(c.ell(0, MY + 0.5, 3.7, 3.3, soft=0.8), LIP)
        c.put(c.ell(0, MY + 0.5, 1.5, 1.6), INSIDE)
    elif state == 'talk_a':
        c.put(c.ell(0, MY - 0.5, 4.2, 3.6), INSIDE); c.put(c.ell(0, MY - 2.2, 2.6, 1.3, soft=0.6), TONGUE)
    elif state == 'talk_e':
        reg = c.ell(0, MY, 5.8, 1.9); c.put(reg, INSIDE); c.put(reg * (c.Y > MY), TEETH)
    elif state == 'talk_o':
        c.put(c.ell(0, MY, 2.4, 2.8), INSIDE)
    elif state == 'smirk':                                     # one-sided half smile
        dx = c.X - 1.2
        yc = MY + 0.28 * dx + 1.3 * (dx / 4.6) ** 2
        band = 1 - _sm(0.45, 0.9, np.abs(c.Y - yc)); ends = 1 - _sm(4.2, 4.8, np.abs(dx))
        c.put(band * ends, MOUTH)
    elif state == 'side':                                      # short line pushed to one side (unsure)
        c.put(c.arc(1.8, MY + 0.3, 2.6, -0.35, 0.85), MOUTH)
    elif state == 'scream':
        reg = c.ell(0, MY - 1.6, 5.6, 7.6); c.put(reg, INSIDE)
        c.put(reg * c.ell(0, MY - 6.2, 3.6, 2.2, soft=0.6), TONGUE)
        c.put(reg * _sm(-0.8, -0.3, c.Y - (MY + 4.3)), TEETH)
    elif state == 'yawn':
        reg = c.ell(0, MY - 0.8, 3.4, 5.0); c.put(reg, INSIDE)
        c.put(reg * c.ell(0, MY - 3.8, 2.4, 1.5, soft=0.6), TONGUE)
    elif state == 'pout':                                      # lips pushed out, corners down
        c.put(c.ell(0, MY + 0.4, 4.2, 2.8, soft=0.7), LIP)
        c.put(c.arc(0, MY + 0.8, 3.2, -1.2, 0.8), MOUTH)
    elif state == 'yuck':                                      # wavy grimace, tongue out
        c.put(c.ell(1.2, MY - 2.2, 2.4, 2.4, soft=0.5) * _sm(0.2, -0.2, c.Y - MY), '#d9707a')
        c.put(c.arc(0, MY, 6.0, -0.8, 0.9, wob=0.5), MOUTH)
    elif state == 'grit':                                      # clenched teeth
        reg = c.sell(0, MY, 5.6, 1.7, n=4.0, soft=0.25)
        c.put(c.sell(0, MY, 6.1, 2.2, n=4.0, soft=0.25), MOUTH)
        c.put(reg, TEETH)
        c.put(reg * (1 - _sm(0.12, 0.35, np.abs(c.Y - MY))), '#c9bfb2')
    elif state == 'talk_m':
        c.put(c.arc(0, MY, 4.0, 0.4, 1.4), MOUTH)
    return c.rgba()


EYES = ('open', 'blink', 'happy', 'sad', 'worried', 'surprised', 'sleepy', 'angry', 'teary', 'cry', 'wink',
        'confused', 'annoyed', 'scared', 'squint', 'proud', 'heart', 'determined')
MOUTHS = ('flat', 'soft', 'smile', 'grin', 'laugh', 'frown', 'wobble', 'cry_open', 'O', 'whistle', 'talk_a', 'talk_e', 'talk_o', 'talk_m',
          'smirk', 'side', 'scream', 'yawn', 'pout', 'yuck', 'grit')   # any mouth + '_blush' = rosy cheeks
EXPR = {
    'neutral': ('open', 'flat'), 'soft': ('open', 'soft'), 'smile': ('open', 'smile'), 'grin': ('open', 'grin'),
    'laugh': ('open', 'laugh'), 'laugh_closed': ('happy', 'laugh'), 'joy': ('happy', 'smile'),
    'sad': ('sad', 'frown'), 'teary': ('teary', 'wobble'), 'cry': ('cry', 'cry_open'),
    'surprised': ('surprised', 'O'), 'worried': ('worried', 'flat'), 'angry': ('angry', 'frown'),
    'sleepy': ('sleepy', 'flat'), 'eyes_closed': ('blink', 'soft'), 'asleep': ('blink', 'flat'),
    'whistle': ('open', 'whistle'), 'wink': ('wink', 'smile'),
    'talk_a': ('open', 'talk_a'), 'talk_e': ('open', 'talk_e'), 'talk_o': ('open', 'talk_o'),
    # Dec 8
    'smirk': ('open', 'smirk'), 'confused': ('confused', 'side'), 'annoyed': ('annoyed', 'flat'),
    'scared': ('scared', 'wobble'), 'scream': ('scared', 'scream'), 'disgusted': ('squint', 'yuck'),
    'embarrassed': ('happy', 'wobble_blush'), 'shy': ('open', 'soft_blush'), 'blush': ('open', 'smile_blush'),
    'proud': ('proud', 'smile'), 'love': ('heart', 'smile_blush'), 'yawn': ('blink', 'yawn'),
    'pout': ('sad', 'pout'), 'determined': ('determined', 'grit'),
}

_cache = {}


def image(kind, state, pixels_fn):
    key = f'face_{kind}_{state}'
    if key in bpy.data.images:
        return bpy.data.images[key]
    im = bpy.data.images.new(key, W, H, alpha=True)
    im.pixels.foreach_set(pixels_fn().ravel()); im.pack()
    return im


def eyes_img(state):
    return image('eyes', state, lambda: paint_eyes(state))


def mouth_img(state):
    return image('mouth', state, lambda: paint_mouth(state))


def face_material(name, base_pixels):
    """material with base + eyes + mouth layers; returns (material, handles dict)"""
    base = bpy.data.images.new(name + '_base', W, H, alpha=False)
    base.pixels.foreach_set(base_pixels.ravel()); base.pack()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.75   # natural finish, no shine (user Dec 4)
    try:
        b.inputs['Subsurface Weight'].default_value = 0.0; b.inputs['Specular IOR Level'].default_value = 0.2
    except Exception:
        pass
    uv = nt.nodes.new('ShaderNodeUVMap')
    gaze = nt.nodes.new('ShaderNodeMapping'); gaze.vector_type = 'POINT'
    nt.links.new(uv.outputs[0], gaze.inputs[0])
    tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = base; tb.interpolation = 'Cubic'
    te = nt.nodes.new('ShaderNodeTexImage'); te.image = eyes_img('open'); te.interpolation = 'Cubic'; te.extension = 'CLIP'
    tm = nt.nodes.new('ShaderNodeTexImage'); tm.image = mouth_img('soft'); tm.interpolation = 'Cubic'
    nt.links.new(uv.outputs[0], tb.inputs[0]); nt.links.new(gaze.outputs[0], te.inputs[0]); nt.links.new(uv.outputs[0], tm.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'
    nt.links.new(te.outputs['Alpha'], m1.inputs[0]); nt.links.new(tb.outputs['Color'], m1.inputs[6]); nt.links.new(te.outputs['Color'], m1.inputs[7])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'
    nt.links.new(tm.outputs['Alpha'], m2.inputs[0]); nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(tm.outputs['Color'], m2.inputs[7])
    nt.links.new(m2.outputs[2], b.inputs['Base Color'])
    return m, dict(eyes=te, mouth=tm, gaze=gaze, base=tb)


def set_expr(face, expr=None, eyes=None, mouth=None):
    """face = handles dict from face_material. expr name from EXPR, or eyes/mouth states directly"""
    if expr:
        eyes, mouth = EXPR[expr]
    if eyes:
        face['eyes'].image = eyes_img(eyes)
    if mouth:
        face['mouth'].image = mouth_img(mouth)


def set_gaze(face, dx_deg=0.0, dy_deg=0.0):
    """eyes look left/right/up/down (degrees on the head). + dx = character's left (screen right when facing camera)"""
    face['gaze'].inputs['Location'].default_value = (-dx_deg / 360.0, -dy_deg / 180.0, 0)
