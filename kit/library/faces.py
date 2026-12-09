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


EYES = ('open', 'blink', 'happy', 'glad', 'sad', 'worried', 'surprised', 'sleepy', 'angry', 'teary', 'cry', 'wink', 'brave', 'thinking', 'shock',
        'confused', 'annoyed', 'scared', 'squint', 'proud', 'heart', 'determined')
MOUTHS = ('flat', 'soft', 'smile', 'grin', 'laugh', 'frown', 'wobble', 'cry_open', 'O', 'whistle', 'talk_a', 'talk_e', 'talk_o', 'talk_m', 'tense', 'firm',
          'smirk', 'side', 'scream', 'yawn', 'pout', 'yuck', 'grit')   # any mouth + '_blush' = rosy cheeks
EXPR = {
    'neutral': ('open', 'flat'), 'soft': ('open', 'soft'), 'smile': ('open', 'smile'), 'grin': ('glad', 'grin'),
    'laugh': ('glad', 'laugh'), 'laugh_closed': ('happy', 'laugh'), 'joy': ('happy', 'smile'),
    'sad': ('sad', 'frown_blush'), 'teary': ('teary', 'wobble'), 'cry': ('cry', 'cry_open'),
    'surprised': ('surprised', 'O'), 'worried': ('worried', 'flat'), 'angry': ('angry', 'frown_blush'),
    'sleepy': ('sleepy', 'flat'), 'eyes_closed': ('blink', 'soft'), 'asleep': ('blink', 'flat'),
    'whistle': ('open', 'whistle'), 'wink': ('wink', 'smile'),
    'talk_a': ('open', 'talk_a'), 'talk_e': ('open', 'talk_e'), 'talk_o': ('open', 'talk_o'),
    # Dec 8
    'smirk': ('open', 'smirk'), 'confused': ('confused', 'side'), 'annoyed': ('annoyed', 'flat'),
    'scared': ('scared', 'tense'), 'scream': ('shock', 'scream'), 'disgusted': ('squint', 'yuck'),
    'embarrassed': ('happy', 'wobble_blush'), 'shy': ('open', 'soft_blush'), 'blush': ('open', 'smile_blush'),
    'proud': ('proud', 'smile'), 'love': ('heart', 'smile_blush'), 'yawn': ('blink', 'yawn'),
    'pout': ('sad', 'pout'), 'determined': ('determined', 'firm'),
    # Dec 9 (calm faces)
    'brave_smile': ('brave', 'soft'), 'thinking': ('thinking', 'side'),
}
OLD_EXPR = {   # what these names showed before the Dec 9 redo (used when LEGACY is on)
    'scared': ('scared', 'wobble'), 'scream': ('scared', 'scream'), 'determined': ('determined', 'grit'),
}

_cache = {}


def image(kind, state, pixels_fn):
    key = f'face_{kind}_{state}'
    if key in bpy.data.images:
        return bpy.data.images[key]
    im = bpy.data.images.new(key, W, H, alpha=True)
    im.pixels.foreach_set(pixels_fn().ravel()); im.pack()
    return im


# ================================================================== Dec 9: calm, hand-drawn faces (parametric)
# Liyams: the old faces felt "AI heavy" (emoji shapes, mirror symmetry, floating brows, one line weight, loud).
# Every eye / mouth state is now a small set of numbers; the painter draws small calm dot eyes, brows that sit close
# and press on the eyes, upper + lower EYELIDS that carry the feeling, a small tapered mouth, and built-in asymmetry.
# Because states are numbers, motions can blend them (brows lead, lids follow, mouth last, ease + overshoot).
# The old painters stay: LEGACY=True (or env FACES_LEGACY=1) brings the whole old look back; EMOJI=True brings back
# only the emoji extras (heart eyes, white panic eyes, > < squint, zigzag mouths) - both OFF by default.
import os
LEGACY = os.environ.get('FACES_LEGACY') == '1'
EMOJI = False
EMOJI_EYES = ('heart', 'scared', 'worried', 'surprised', 'squint')
EMOJI_MOUTHS = ('wobble', 'yuck')

ERX, ERY = 4.9, 6.6          # eye oval radii: solid black ovals, taller than wide (tinyplanetlab close-ups)
BROW_X, BROW_Y0 = 18.8, 12.6  # brows sit just above the eyes
BROW_W, BROW_TH, BROW_ARCH = 8.2, 2.7, 0.9   # long soft-arched brows (Liyams: no short brows)

EYE_FIELDS = ('by_l', 'by_r', 'bt_l', 'bt_r', 'lt_l', 'lt_r', 'ls_l', 'ls_r', 'lb_l', 'lb_r', 'sz', 'tear')
BROW_FIELDS = ('by_l', 'by_r', 'bt_l', 'bt_r')


def _ep(by=(0.0, 0.0), bt=(0.0, 0.0), lt=(0.08, 0.12), ls=(0.0, 0.0), lb=(0.04, 0.04), sz=1.0, tear=0.0):
    """by: brow up/down per side, bt: brow tilt (+ = inner end up), lt: upper lid drop 0..1, ls: lid slant
    (+ = outer side lower / sad, - = inner side lower / angry), lb: lower lid push up 0..1 (real smile), sz: eye size"""
    return dict(by_l=by[0], by_r=by[1], bt_l=bt[0], bt_r=bt[1], lt_l=lt[0], lt_r=lt[1], ls_l=ls[0], ls_r=ls[1],
                lb_l=lb[0], lb_r=lb[1], sz=sz, tear=tear)


EYE_P = {   # (l, r) pairs are never equal on purpose: one brow higher, one eye a touch more closed
    'open': _ep(by=(0.0, 0.45), bt=(2, -1), lt=(0.08, 0.13)),
    'look': _ep(by=(0.0, 0.45), bt=(2, -1), lt=(0.08, 0.13)),
    'blink': _ep(by=(0.0, 0.4), bt=(2, -1), lt=(1.0, 1.0), lb=(0.0, 0.0)),
    'happy': _ep(by=(2.0, 2.5), bt=(3, 0), lt=(0.3, 0.26), lb=(0.78, 0.84)),
    'glad': _ep(by=(1.6, 2.0), bt=(4, 1), lt=(0.06, 0.04), lb=(0.24, 0.28)),   # smiling open eyes: lower lids pushed up
    'sad': _ep(by=(0.5, 1.0), bt=(16, 12), lt=(0.36, 0.44), ls=(0.55, 0.5), lb=(0.02, 0.04), sz=0.95),
    'worried': _ep(by=(1.3, 1.8), bt=(13, 18), lt=(0.12, 0.2), ls=(0.35, 0.3), lb=(0.14, 0.1), sz=0.92),
    'surprised': _ep(by=(3.0, 3.5), bt=(5, 2), lt=(0.0, 0.0), lb=(0.0, 0.0), sz=1.12),
    'sleepy': _ep(by=(-0.6, -0.2), bt=(3, 1), lt=(0.62, 0.55), ls=(0.15, 0.12), lb=(0.05, 0.05)),
    'angry': _ep(by=(-2.3, -1.8), bt=(-20, -15), lt=(0.32, 0.26), ls=(-0.75, -0.6), lb=(0.16, 0.12), sz=0.95),
    'teary': _ep(by=(0.8, 1.2), bt=(17, 13), lt=(0.3, 0.38), ls=(0.5, 0.45), lb=(0.12, 0.14), sz=0.95, tear=1.0),
    'cry': _ep(by=(0.4, 0.9), bt=(19, 15), lt=(0.62, 0.7), ls=(0.4, 0.4), lb=(0.4, 0.36), tear=2.0),
    'wink': _ep(by=(0.6, 0.1), bt=(2, -2), lt=(0.1, 0.34), lb=(0.06, 0.72)),
    'confused': _ep(by=(2.4, -0.7), bt=(8, -10), lt=(0.04, 0.3), ls=(0.0, -0.25), lb=(0.02, 0.12)),
    'annoyed': _ep(by=(-0.9, -0.3), bt=(-6, -2), lt=(0.52, 0.44), ls=(-0.12, 0.0), lb=(0.08, 0.06)),
    'scared': _ep(by=(3.8, 4.4), bt=(24, 27), lt=(0.0, 0.0), lb=(0.06, 0.09), sz=1.06),   # Dec 9 redo: brows shot up + pinched, lower lids tense
    'shock': _ep(by=(5.0, 5.5), bt=(13, 16), lt=(0.0, 0.0), lb=(0.0, 0.0), sz=1.18),    # scream: widest eyes, brows way up
    'squint': _ep(by=(-1.3, -0.8), bt=(-8, -4), lt=(0.56, 0.62), lb=(0.36, 0.4)),
    'proud': _ep(by=(1.9, 1.4), bt=(0, -3), lt=(0.55, 0.6), lb=(0.48, 0.46)),
    'heart': _ep(by=(2.2, 2.6), bt=(5, 3), lt=(0.3, 0.28), lb=(0.74, 0.8)),
    'determined': _ep(by=(-2.1, -1.4), bt=(-17, -11), lt=(0.34, 0.27), ls=(-0.5, -0.4), lb=(0.24, 0.18), sz=0.95),   # Dec 9 redo: focused, pressed in
    # new (Dec 9)
    'brave': _ep(by=(1.0, 1.4), bt=(11, 8), lt=(0.1, 0.15), ls=(0.25, 0.2), lb=(0.24, 0.2)),
    'thinking': _ep(by=(2.0, 0.2), bt=(6, -4), lt=(0.1, 0.22), lb=(0.06, 0.1)),
}

MOUTH_FIELDS = ('c', 'w', 'o', 'th', 'x', 'tl', 'teeth', 'tongue', 'rnd')


def _mp(c=0.0, w=3.0, o=0.0, th=0.8, x=0.0, tl=0.0, teeth=0.0, tongue=0.0, rnd=0.0):
    """c: curve (+ smile / - frown), w: half width, o: how open, th: line weight, x: shift to one side,
    tl: one corner higher than the other, teeth / tongue 0..1, rnd: 0 = D shape, 1 = round O"""
    return dict(c=c, w=w, o=o, th=th, x=x, tl=tl, teeth=teeth, tongue=tongue, rnd=rnd)


MOUTH_P = {   # small and quiet by default; open mouths are a little heavier
    'flat': _mp(c=0.15, w=2.5, th=0.8, x=0.3, tl=0.18),
    'soft': _mp(c=0.95, w=3.1, th=0.8, x=0.2, tl=0.22),
    'smile': _mp(c=1.9, w=4.1, th=0.9, x=0.3, tl=0.4),
    'grin': _mp(c=1.6, w=4.6, o=3.0, th=0.95, x=0.2, tl=0.3, teeth=1.0, tongue=0.3),
    'laugh': _mp(c=1.8, w=5.2, o=4.8, th=1.0, x=0.2, tl=0.3, teeth=1.0, tongue=1.0),
    'frown': _mp(c=-1.4, w=3.2, th=0.85, x=-0.2, tl=-0.35),
    'wobble': _mp(c=-0.95, w=2.6, th=0.8, x=0.4, tl=0.45),
    'cry_open': _mp(c=-1.5, w=3.6, o=2.4, th=0.95, x=0.3, tl=0.35, tongue=0.8),
    'O': _mp(w=1.5, o=3.0, rnd=1.0, tongue=0.6, x=0.15),
    'whistle': _mp(w=0.9, o=1.6, rnd=1.0, x=0.3),
    'talk_a': _mp(c=0.4, w=2.7, o=2.4, tongue=0.8, rnd=0.3),
    'talk_e': _mp(c=0.6, w=3.3, o=1.2, teeth=1.0),
    'talk_o': _mp(w=1.2, o=2.2, rnd=1.0),
    'talk_m': _mp(c=0.15, w=2.4, th=1.1),
    'smirk': _mp(c=1.1, w=3.0, x=0.9, tl=0.95, th=0.85),
    'side': _mp(c=-0.2, w=1.9, x=1.7, tl=-0.35),
    'scream': _mp(c=-0.3, w=4.6, o=10.5, th=1.0, x=0.25, tl=0.3, rnd=0.6, teeth=0.7, tongue=1.0),   # Dec 9 redo: big tall open
    'tense': _mp(c=-0.25, w=5.0, o=2.6, th=1.0, x=0.3, tl=-0.35, teeth=2.0),   # scared: nervous toothy grimace (ref: outfits)
    'firm': _mp(c=-0.45, w=2.7, th=1.3, x=0.5, tl=0.5),   # determined: pressed, one corner tighter
    'yawn': _mp(w=1.9, o=4.2, rnd=1.0, tongue=1.0),
    'pout': _mp(c=-1.1, w=1.7, th=1.15, x=0.15),
    'yuck': _mp(c=-0.7, w=3.1, x=0.5, tl=-0.8, th=0.9),
    'grit': _mp(c=0.1, w=3.0, o=1.3, teeth=2.0),
}


MOUTH_TH = 1.15   # mouth lines have weight (refs; scales with MOUTH_K2)
MOUTH_K2 = 2.75   # new mouths ~35% larger than the old MOUTH_K = 2 lines (refs: keytohope frown, outfits grin)


def _stroke(c, cx, cy, w, th, rot, arch):
    """hand-drawn stroke: gentle arch, thick in the middle, thinner at the tips"""
    co, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    dx, dy = c.X - cx, c.Y - cy
    xr = dx * co + dy * si; yr = -dx * si + dy * co
    t = np.clip(xr / w, -1, 1)
    thick = th * (1 - 0.22 * t * t)
    band = 1 - _sm(thick * 0.5, thick * 0.5 + 0.3, np.abs(yr - arch * (1 - t * t)))
    return band * (1 - _sm(w - 0.3, w + 0.3, np.abs(xr)))


def paint_eyes_p(p, brow_col=BROW):
    c = Canvas()
    for side, sx in (('l', -1), ('r', 1)):
        cx = sx * EX; rx, ry = ERX * p['sz'], ERY * p['sz']
        lt, lb, ls = p['lt_' + side], p['lb_' + side], p['ls_' + side]
        u = c.X - cx; v = c.Y - EY
        slope = -sx * ls * 0.45 * min(1.0, 0.3 + lt * 2.0)
        top = ry * (1 - 2 * lt) + slope * u
        bot = -ry + 2 * ry * lb + 0.9 * ry * lb * (1 - np.clip(u / rx, -1, 1) ** 2)
        vis = c.ell(cx, EY, rx, ry, soft=0.35) * _sm(-0.25, 0.25, top - v) * _sm(-0.25, 0.25, v - bot)
        top0 = ry * (1 - 2 * lt); bot0 = -ry + 2 * ry * lb + 0.9 * ry * lb
        h = top0 - bot0                                              # how open the eye is at its centre
        lash = 1 - _sm(0.8, 1.7, h)                                  # nearly closed -> a lash line takes over
        c.put(vis, EYE, 1 - lash * 0.6)
        if lash > 0.01:
            k = max(-1.0, min(1.0, (lb - lt * 0.7) * 3.0))
            curve = -1.6 * k if k > 0 else 0.9 * (-k)                # smile-closed = arch, sleepy-closed = soft dip
            ymid = EY + max(-1.8, min(1.2, (top0 + bot0) / 2)) + (0.5 * abs(curve) if curve < 0 else -0.2)
            c.put(c.arc(cx, ymid, rx * 1.05, curve, 1.15, soft=0.3), EYE, lash)
        if p['tear'] > 0.01 and (side == 'r' or p['tear'] > 1.5):
            c.put(c.ell(cx + sx * 1.6, EY - ry - 1.2, 0.85, 1.25, soft=0.35), TEAR, min(1.0, p['tear']) * 0.9)
            if p['tear'] > 1.5 and side == 'l':
                c.put(c.ell(cx + sx * 1.4, EY - ry - 4.5, 0.55, 3.0, soft=0.45), TEAR, 0.6)
        # brow: short tapered arch, close to the eye; tilt + height carry the feeling
        bt = p['bt_' + side]
        c.put(_stroke(c, sx * BROW_X, EY + BROW_Y0 + p['by_' + side], BROW_W, BROW_TH, -sx * bt, BROW_ARCH), brow_col)
    return c.rgba()


BLUSH_ON = ('embarrassed', 'shy', 'blush', 'love')


def paint_mouth_p(p, blush=False):
    c = Canvas()
    if blush:
        for sx in (-1, 1):
            c.put(c.ell(sx * 23.5, -15.0, 5.2, 3.0, soft=1.5), BLUSH, 0.7)
    c.X = c.X / MOUTH_K2; c.Y = MY + (c.Y - MY) / MOUTH_K2           # new mouths a bit bigger than the old thin lines
    w = p['w']; dx = c.X - p['x']; t = np.clip(dx / w, -1, 1)
    o = p['o']
    yline = MY + p['c'] * (t * t) - p['c'] * 0.4 + p['tl'] * t * 0.5
    inside = np.abs(dx) < w
    closed_a = 1 - _sm(0.2, 0.55, o)
    if closed_a > 0.01:
        thick = p['th'] * MOUTH_TH * (1 - 0.35 * t * t)
        band = (1 - _sm(thick * 0.5, thick * 0.5 + 0.3, np.abs(c.Y - yline))) * (1 - _sm(w - 0.3, w + 0.3, np.abs(dx)))
        c.put(band, MOUTH, closed_a)
    if o > 0.15:
        top = yline + 0.22 * o
        bottom = top - o * (1 - t * t)
        dshape = _sm(-0.3, 0.3, top - c.Y) * _sm(-0.3, 0.3, c.Y - bottom) * inside
        roundm = c.ell(p['x'], MY - 0.1 * o, max(w, 0.6), 0.5 * o + 0.35, soft=0.35)
        reg = dshape * (1 - p['rnd']) + roundm * p['rnd']
        oa = _sm(0.15, 0.45, o)
        c.put(reg, INSIDE, oa)
        if p['tongue'] > 0.01:
            c.put(reg * c.ell(p['x'], MY - 0.55 * o, w * 0.5, 0.28 * o + 0.3, soft=0.5), TONGUE, p['tongue'] * oa)
        if p['teeth'] > 1.5:                                     # clenched / nervous grimace: dark rim, teeth inside
            cy = MY + p['c'] * 0.3; rot = p['tl'] * 6.0
            outer = c.sell(p['x'], cy, w, 0.5 * o + 0.45, n=3.2, rot=rot, soft=0.3)
            inner = c.sell(p['x'], cy, w - 0.55, 0.5 * o - 0.05, n=3.2, rot=rot, soft=0.25)
            c.put(outer, MOUTH, oa); c.put(inner, TEETH, oa)
            c.put(inner * (1 - _sm(0.12, 0.32, np.abs(c.Y - cy))), '#b9aea0', oa)
            for k in (-0.45, 0.0, 0.45):
                c.put(inner * (1 - _sm(0.1, 0.28, np.abs(c.X - (p['x'] + k * w)))), '#b9aea0', oa * 0.8)
        elif p['teeth'] > 0.01:
            ttop = top if p['rnd'] < 0.5 else MY - 0.1 * o + 0.5 * o + 0.35
            c.put(reg * _sm(-0.75, -0.45, c.Y - ttop), TEETH, p['teeth'] * oa)
    return c.rgba()


def _qkey(p, fields, q=0.04):
    return '_'.join('%d' % round(p[k] / q) for k in fields)


def eye_params(state):
    return EYE_P.get(state)


def mouth_params(state):
    base = state[:-6] if state.endswith('_blush') else state
    return MOUTH_P.get(base)


def _use_old_eyes(state):
    return LEGACY or state not in EYE_P or (EMOJI and state in EMOJI_EYES)


def _use_old_mouth(state):
    base = state[:-6] if state.endswith('_blush') else state
    return LEGACY or base not in MOUTH_P or (EMOJI and base in EMOJI_MOUTHS)


def eyes_img(state):
    if _use_old_eyes(state):
        return image('eyes', state, lambda: paint_eyes(state))
    return image('eyes', 'v2_' + state, lambda: paint_eyes_p(EYE_P[state]))


def mouth_img(state):
    if _use_old_mouth(state):
        return image('mouth', state, lambda: paint_mouth(state))
    base = state[:-6] if state.endswith('_blush') else state
    return image('mouth', 'v2_' + state, lambda: paint_mouth_p(MOUTH_P[base], state.endswith('_blush')))


def eyes_img_p(p):
    """image for blended eye numbers (motions face handler); cached on quantised values"""
    return image('eyes', 'v2b_' + _qkey(p, EYE_FIELDS), lambda: paint_eyes_p(p))


def mouth_img_p(p, blush=False):
    return image('mouth', 'v2b_%d_' % int(blush) + _qkey(p, MOUTH_FIELDS), lambda: paint_mouth_p(p, blush))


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
        eyes, mouth = OLD_EXPR[expr] if (LEGACY and expr in OLD_EXPR) else EXPR[expr]
    if eyes:
        face['eyes'].image = eyes_img(eyes)
    if mouth:
        face['mouth'].image = mouth_img(mouth)


def set_gaze(face, dx_deg=0.0, dy_deg=0.0):
    """eyes look left/right/up/down (degrees on the head). + dx = character's left (screen right when facing camera)"""
    face['gaze'].inputs['Location'].default_value = (-dx_deg / 360.0, -dy_deg / 180.0, 0)
