"""Reel-style painted textures (Dec 4 furniture study): numpy-made images mapped in WORLD space with box projection,
so they tile at a real size on any object (no UV work). Wood grain, plank floors, patterned rugs, motif wallpaper,
tiles, kid drawings. All matte (shine only on glass/metal/screens).
    import tex2 as TX;  m = TX.pine()  /  TX.rug_diamond('#7a2a2e', '#e9c46a', '#2f4f6f')  ..."""
import math
import numpy as np
import bpy
import mats as MT

_cache = {}


def _rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def _img(name, arr):
    """arr (H, W, 3|4) top-down sRGB 0..1 -> packed Blender image"""
    H, W = arr.shape[:2]
    if arr.shape[2] == 3:
        arr = np.concatenate([arr, np.ones((H, W, 1))], 2)
    im = bpy.data.images.get(name) or bpy.data.images.new(name, W, H, alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(arr[::-1]).astype(np.float32).ravel())
    im.pack()
    return im


def _mat(name, arr, size, rough=0.8, bump=0.0, spec=0.25):
    """world-space box-projected image material; size = metres covered by one image tile"""
    key = (name, size, rough, bump)
    if key in _cache:
        return _cache[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Specular IOR Level'].default_value = spec
    except Exception:
        pass
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0 / size,) * 3
    nt.links.new(geo.outputs['Position'], mp.inputs['Vector'])
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = _img(name, arr); tx.projection = 'BOX'; tx.projection_blend = 0.15
    tx.interpolation = 'Linear'
    nt.links.new(mp.outputs[0], tx.inputs['Vector']); nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    if bump:
        bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tx.outputs['Color'], bw.inputs[0])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.002
        nt.links.new(bw.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    _cache[key] = m
    return m


def _noise(H, W, scale, seed=0, octaves=3):
    rnd = np.random.default_rng(seed); out = np.zeros((H, W))
    for o in range(octaves):
        s = max(2, int(scale * 2 ** o))
        g = rnd.random((s + 1, s + 1))
        y = np.linspace(0, s, H, endpoint=False); x = np.linspace(0, s, W, endpoint=False)
        yi, xi = y.astype(int), x.astype(int); fy, fx = (y - yi)[:, None], (x - xi)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[yi][:, xi]; b = g[yi][:, xi + 1]; c = g[yi + 1][:, xi]; d = g[yi + 1][:, xi + 1]
        out += ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy) / 2 ** o
    out -= out.min(); return out / max(out.max(), 1e-6)


def _grain(H, W, light, dark, seed=0, lines=30, figure=0.22):
    """long straight grain along X with wavy figure + darker late-wood lines (the reel kitchen-table look)"""
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    warp = _noise(H, W, 3, seed) * figure + _noise(H, W, 9, seed + 1) * 0.08
    t = (y * lines + warp * 6.0) % 1.0
    late = np.clip(1.0 - np.abs(t - 0.5) * 8.0, 0, 1) ** 1.5          # thin dark rings
    fine = _noise(H, W, 40, seed + 2) * 0.15
    k = np.clip(late * 0.75 + fine, 0, 1)[..., None]
    return _rgb(light)[None, None] * (1 - k) + _rgb(dark)[None, None] * k


def pine(light='#dba15e', dark='#a9672f', size=0.9, seed=0):
    """light honey wood with strong visible grain (tables, shelves, desks)"""
    return _mat('pine_%s_%d' % (light.lstrip('#'), seed), _grain(512, 1024, light, dark, seed), size, 0.6, 0.15)


def walnut(light='#8a5530', dark='#5a3418', size=0.9, seed=1):
    return _mat('walnut_%s_%d' % (light.lstrip('#'), seed), _grain(512, 1024, light, dark, seed, lines=44), size, 0.6, 0.15)


def floor_boards(light='#c0874e', dark='#8a5530', board=0.14, length=1.2, size=2.4, seed=3):
    """plank floor: per-board tint, grain, dark seams, staggered butt joints (image = size x size m)"""
    N = 1024; px = N / size; img = np.zeros((N, N, 3)); rnd = np.random.default_rng(seed)
    rows = int(round(size / board)); bh = N / rows
    for r in range(rows):
        y0, y1 = int(r * bh), int((r + 1) * bh)
        off = rnd.uniform(0, length)
        x = -off
        while x < size:
            xa, xb = max(0, int(x * px)), min(N, int((x + length) * px))
            if xb > xa:
                tint = rnd.uniform(0.85, 1.1)
                g = _grain(y1 - y0, xb - xa, light, dark, int(rnd.integers(1e6)), lines=6, figure=0.4) * tint
                img[y0:y1, xa:xb] = np.clip(g, 0, 1)
                img[y0:y1, max(0, xb - 2):xb] = _rgb('#3a2414')
            x += length
        img[y0:y0 + 2, :] = _rgb('#3a2414')
    return _mat('boards_%s_%d' % (light.lstrip('#'), seed), img, size, 0.7, 0.3)


def _diamond_field(H, W, cells):
    y = np.linspace(0, cells[1], H)[:, None]; x = np.linspace(0, cells[0], W)[None, :]
    return np.abs((x % 1) - 0.5) + np.abs((y % 1) - 0.5)               # 0 at cell centre, 1 at corners


def rug_diamond(base='#7a2a2e', c1='#e9c46a', c2='#2f4f6f', border='#3a2030', size=(2.0, 1.4), name='rug_diamond'):
    """the hallway / photo-reel rug: border bands + rows of nested diamonds. Returns (material, w, h) — put it on a flat
    box of exactly size (map is per object, so the pattern fits the rug)."""
    W, H = 800, int(800 * size[1] / size[0]); img = np.zeros((H, W, 3)) + _rgb(base)
    d = _diamond_field(H, W, (4, max(2, round(4 * size[1] / size[0]))))
    img[(d < 0.42) & (d > 0.3)] = _rgb(c1); img[(d < 0.22) & (d > 0.12)] = _rgb(c2); img[d < 0.06] = _rgb(c1)
    b = int(W * 0.06); b2 = int(W * 0.025)
    for a, col in ((b, border), (b2, c1)):
        img[:a] = img[-a:] = _rgb(col); img[:, :a] = img[:, -a:] = _rgb(col)
    img[b:b + b2], img[-b - b2:-b] = _rgb(c1), _rgb(c1)
    img[:, b:b + b2], img[:, -b - b2:-b] = _rgb(c1), _rgb(c1)
    img *= (0.92 + 0.08 * _noise(H, W, 60, 5))[..., None]               # woven unevenness
    return obj_image_mat(name, img, rough=0.95, bump=0.25)


def rug_stripes(cols=('#efe6d2', '#2f4f6f', '#e9c46a', '#c4532f'), widths=(6, 1, 1, 1), size=(1.0, 2.6), name='rug_stripes'):
    """runner with stripes across the length (the 'clothes you didn't like' hallway runner)"""
    W, H = 400, int(400 * size[1] / size[0]); img = np.zeros((H, W, 3))
    pattern = []
    for c, w in zip(cols, widths):
        pattern += [c] * w
    seq = pattern + pattern[::-1]
    for i in range(W):
        img[:, i] = _rgb(seq[int(i / W * len(seq) * 3) % len(seq)])
    img *= (0.92 + 0.08 * _noise(H, W, 50, 7))[..., None]
    return obj_image_mat(name, img, rough=0.95, bump=0.25)


def obj_image_mat(name, arr, rough=0.9, bump=0.0):
    """image stretched once over an object's Generated coords (top face = whole rug)"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = _img(name, arr)
    nt.links.new(tc.outputs['Generated'], tx.inputs['Vector']); nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    if bump:
        bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tx.outputs['Color'], bw.inputs[0])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        nt.links.new(bw.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def wallpaper_motif(base='#e9b45a', motif='#f6e7c8', accent='#7a4a2a', size=0.45, kind='sprig', name=None):
    """small repeating motif on a warm ground (the christmas / clothes reels): sprig | dot | star | stripe"""
    N = 512; img = np.zeros((N, N, 3)) + _rgb(base)
    img *= (0.94 + 0.06 * _noise(N, N, 8, 11))[..., None]
    yy, xx = np.mgrid[0:N, 0:N] / N
    for (cx, cy) in ((0.25, 0.25), (0.75, 0.75)):
        dx, dy = xx - cx, yy - cy
        if kind == 'dot':
            img[dx * dx + dy * dy < 0.035 ** 2] = _rgb(motif)
        elif kind == 'star':
            a = np.arctan2(dy, dx); r = np.sqrt(dx * dx + dy * dy)
            img[r < 0.04 * (0.6 + 0.4 * np.cos(5 * a))] = _rgb(motif)
        elif kind == 'stripe':
            img[(np.abs(xx - cx) < 0.04)] = _rgb(motif)
        else:                                                        # sprig: stem + 3 little leaves
            img[(np.abs(dx) < 0.006) & (dy > -0.05) & (dy < 0.05)] = _rgb(accent)
            for (ox, oy, s) in ((-0.025, -0.03, 1), (0.025, -0.01, -1), (-0.02, 0.025, 1)):
                ex, ey = dx - ox, dy - oy
                img[(ex / 0.022) ** 2 + (ey / 0.011) ** 2 < 1] = _rgb(motif)
    return _mat(name or 'wp_%s_%s' % (kind, base.lstrip('#')), img, size, 0.85, 0.05)


def tiles_square(c='#3f7a52', grout='#d9d0bc', tile=0.1, size=0.6, var=0.08, name=None):
    """square glazed tiles (green backsplash in the 'text you back' reel), per-tile tint, grout lines"""
    N = 600; img = np.zeros((N, N, 3)); n = int(round(size / tile)); t = N // n; rnd = np.random.default_rng(4)
    for i in range(n):
        for j in range(n):
            img[i * t:(i + 1) * t, j * t:(j + 1) * t] = _rgb(c) * rnd.uniform(1 - var, 1 + var)
    g = max(2, t // 14)
    for k in range(n + 1):
        img[max(0, k * t - g):k * t + g, :] = _rgb(grout); img[:, max(0, k * t - g):k * t + g] = _rgb(grout)
    return _mat(name or 'tiles_%s' % c.lstrip('#'), np.clip(img, 0, 1), size, 0.35, 0.2, spec=0.4)


def plaster(base='#c8693e', size=1.6, amount=0.12, name=None):
    """warm mottled plaster (living-room terracotta, chocolate reel walls)"""
    N = 512; n = _noise(N, N, 3, 21) * 0.7 + _noise(N, N, 14, 22) * 0.3
    img = _rgb(base)[None, None] * (1 - amount + 2 * amount * n[..., None])
    return _mat(name or 'plaster_%s' % base.lstrip('#'), np.clip(img, 0, 1), size, 0.9, 0.08)


def kid_drawing(seed=0, W=192, H=256):
    """crayon drawing on white paper: house, sun, stick family, scribbled grass (array for MT.image_mat)"""
    rnd = np.random.default_rng(seed); img = np.ones((H, W, 3)) * _rgb('#fbf8f1')
    yy, xx = np.mgrid[0:H, 0:W]

    def line(x0, y0, x1, y1, col, w=2.5):
        d = np.abs((y1 - y0) * xx - (x1 - x0) * yy + x1 * y0 - y1 * x0) / max(math.hypot(x1 - x0, y1 - y0), 1e-6)
        t = ((xx - x0) * (x1 - x0) + (yy - y0) * (y1 - y0)) / max((x1 - x0) ** 2 + (y1 - y0) ** 2, 1e-6)
        img[(d < w) & (t > 0) & (t < 1)] = _rgb(col)
    sx, sy = W * 0.78, H * 0.18
    img[(xx - sx) ** 2 + (yy - sy) ** 2 < (W * 0.09) ** 2] = _rgb('#f2c94c')
    for a in range(8):
        line(sx, sy, sx + math.cos(a * 0.785) * W * 0.16, sy + math.sin(a * 0.785) * W * 0.16, '#f2c94c', 2)
    hx, hy, hw = W * 0.18, H * 0.5, W * 0.38
    for (a, b_, c, d) in ((hx, hy, hx + hw, hy), (hx, hy, hx, hy + hw), (hx + hw, hy, hx + hw, hy + hw), (hx, hy + hw, hx + hw, hy + hw)):
        line(a, b_, c, d, '#c4322a', 3)
    line(hx - 10, hy + 2, hx + hw / 2, hy - hw * 0.6, '#3f6b9a', 3); line(hx + hw / 2, hy - hw * 0.6, hx + hw + 10, hy + 2, '#3f6b9a', 3)
    for k, col in enumerate(('#2f7a46', '#c4532f', '#7a3b52')):
        px = W * (0.66 + k * 0.1); py = H * 0.62
        img[(xx - px) ** 2 + (yy - py) ** 2 < 36] = _rgb(col)
        line(px, py + 6, px, py + 30, col, 2); line(px - 8, py + 14, px + 8, py + 14, col, 2)
        line(px, py + 30, px - 6, py + 44, col, 2); line(px, py + 30, px + 6, py + 44, col, 2)
    for i in range(40):
        x = rnd.uniform(0, W); line(x, H * 0.93, x + rnd.uniform(-4, 4), H * 0.86, '#5fa83a', 1.6)
    return np.concatenate([img, np.ones((H, W, 1))], 2)[::-1]


def _darker(h, k=0.62):
    c = _rgb(h) * k; return '#%02x%02x%02x' % tuple(int(v * 255) for v in c)


def grain(h, size=0.9, seed=0):
    """generic wood with visible grain in the given base colour (furniture default)"""
    name = 'grain_%s_%d' % (h.lstrip('#'), seed)
    key = (name, size, 0.55, 0.12)
    if key in _cache:                       # Dec 9: skip regenerating the 512x1024 grain image (was ~0.2 s per call)
        return _cache[key]
    return _mat(name, _grain(512, 1024, h, _darker(h), seed), size, 0.55, 0.12)
