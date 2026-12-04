"""Shared materials for the Maybeville library (flat, matte, with ONE pattern where it is seen).
Body patterns use GENERATED coords x object size, so they stick to a moving skinned body."""
import math
import bpy
import numpy as np

_cache = {}


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(h):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in hexc(h))


def _new(name, rough=0.8, sheen=0.0, spec=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Specular IOR Level'].default_value = spec
        if sheen:
            b.inputs['Sheen Weight'].default_value = sheen
    except Exception:
        pass
    return m, m.node_tree, b


def solid(h, rough=0.8, sheen=0.0, name=None, metal=0.0):
    key = ('solid', h, rough, sheen, metal)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name or 'm_' + h.lstrip('#'), rough, sheen)
    b.inputs['Base Color'].default_value = (*lin(h), 1); b.inputs['Metallic'].default_value = metal
    _cache[key] = m
    return m


def emission(h, strength, name=None):
    key = ('emit', h, strength)
    if key in _cache:
        return _cache[key]
    m = bpy.data.materials.new(name or 'e_' + h.lstrip('#')); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(h), 1); e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
    _cache[key] = m
    return m


def _coords(nt, dims=None, src='Generated'):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if dims is None:
        return tc.outputs[src if src != 'Generated' else 'Object']
    mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = dims
    nt.links.new(tc.outputs['Generated'], mu.inputs[0])
    return mu.outputs[0]


def _bands(nt, vec, base, bands, axes=('X', 'Z')):
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(vec, sp.inputs[0])
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*lin(base), 1); last = rgb.outputs[0]
    for (h, fq, wd, st) in bands:
        facs = []
        for ax in axes:
            mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = fq
            fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
            lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = wd
            nt.links.new(sp.outputs[ax], mu.inputs[0]); nt.links.new(mu.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], lt.inputs[0])
            facs.append(lt.outputs[0])
        if len(facs) == 2:
            ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
            nt.links.new(facs[0], ad.inputs[0]); nt.links.new(facs[1], ad.inputs[1]); f = ad.outputs[0]
        else:
            f = facs[0]
        ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = st * (0.5 if len(facs) == 2 else 1.0); ml.use_clamp = True
        nt.links.new(f, ml.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        nt.links.new(ml.outputs[0], mx.inputs[0]); nt.links.new(last, mx.inputs[6]); mx.inputs[7].default_value = (*lin(h), 1)
        last = mx.outputs[2]
    return last


def tartan(base='#1f4a2c', dims=None, name='tartan', bands=None, scale=1.0):
    bands = bands or [('#14253d', 9.0, 0.38, 1.0), ('#0f2a18', 9.0, 0.12, 1.2), ('#c9b36a', 18.0, 0.045, 0.9), ('#8a2a22', 4.5, 0.03, 0.8)]
    bands = [(h, f * scale, w, s) for (h, f, w, s) in bands]
    m, nt, b = _new(name, 0.9, 0.3)
    nt.links.new(_bands(nt, _coords(nt, dims), base, bands), b.inputs['Base Color'])
    return m


def gingham(c1='#ffffff', c2='#7fa6d6', dims=None, freq=10.0, name='gingham'):
    m, nt, b = _new(name, 0.85, 0.2)
    nt.links.new(_bands(nt, _coords(nt, dims), c1, [(c2, freq, 0.5, 1.0)]), b.inputs['Base Color'])
    return m


def stripes(c1, c2, dims=None, freq=12.0, axis='Z', width=0.5, name='stripes', rough=0.85):
    m, nt, b = _new(name, rough, 0.2)
    nt.links.new(_bands(nt, _coords(nt, dims), c1, [(c2, freq, width, 1.0)], axes=(axis,)), b.inputs['Base Color'])
    return m


def knit(h, dims=None, name='knit', rib=90.0):
    """sweater: vertical rib + soft sheen + tiny bump"""
    m, nt, b = _new(name, 0.95, 0.5)
    vec = _coords(nt, dims)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = rib; wv.inputs['Distortion'].default_value = 0.0
    nt.links.new(vec, wv.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    c = lin(h); dk = tuple(x * 0.72 for x in c)
    ramp.color_ramp.elements[0].color = (*dk, 1); ramp.color_ramp.elements[1].color = (*c, 1)
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[1].position = 0.6
    nt.links.new(wv.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.002
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m


def denim(h='#3d5578', dims=None, name='denim'):
    m, nt, b = _new(name, 0.85, 0.25)
    vec = _coords(nt, dims)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140; nz.inputs['Detail'].default_value = 2
    nt.links.new(vec, nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); c = lin(h)
    ramp.color_ramp.elements[0].color = (*(x * 0.85 for x in c), 1); ramp.color_ramp.elements[1].color = (*(min(1, x * 1.12) for x in c), 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    return m


def wood(c1='#a0703f', c2='#c79358', scale=5.0, rough=0.55, axis='X', name='wood'):
    key = ('wood', c1, c2, scale, axis)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name, rough)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = axis
    wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 3.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*lin(c1), 1); ramp.color_ramp.elements[1].color = (*lin(c2), 1)
    nt.links.new(wv.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    _cache[key] = m
    return m


def planks(c1='#a8743f', c2='#c48a50', gap='#5a3a22', plank=0.16, name='floor_planks'):
    """wood floor: grain + plank seams along X"""
    key = ('planks', c1, c2, plank)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name, 0.5)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 2.2; wv.inputs['Distortion'].default_value = 2.5; wv.inputs['Detail'].default_value = 2
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*lin(c1), 1); ramp.color_ramp.elements[1].color = (*lin(c2), 1)
    nt.links.new(wv.outputs['Fac'], ramp.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1.0 / plank
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.035
    nt.links.new(sp.outputs['Y'], mu.inputs[0]); nt.links.new(mu.outputs[0], fr.inputs[0]); nt.links.new(fr.outputs[0], lt.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(lt.outputs[0], mx.inputs[0]); nt.links.new(ramp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin(gap), 1)
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    _cache[key] = m
    return m


def image_mat(name, rgba, w, h, rough=0.7, alpha=True, emit=0.0):
    """material from a numpy RGBA (h, w, 4) array in sRGB; transparent where alpha=0 (decals, posters, screens)"""
    im = bpy.data.images.new(name, w, h, alpha=True); im.pixels.foreach_set(np.asarray(rgba, np.float32).ravel()); im.pack()
    m, nt, b = _new(name, rough)
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    if alpha:
        nt.links.new(tx.outputs['Alpha'], b.inputs['Alpha'])
    if emit:
        nt.links.new(tx.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m


def _posnode(nt):
    g = nt.nodes.new('ShaderNodeNewGeometry'); return g.outputs['Position']


def wallpaper(c1='#efe2c8', c2='#e3cfae', kind='stripes', freq=8.0, name='wallpaper'):
    """world-space pattern: stripes run up the wall on back AND side walls (uses X+Y); kind stripes | dots | plain"""
    key = ('wallpaper', c1, c2, kind, freq)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name, 0.9)
    pos = _posnode(nt); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(pos, sp.inputs[0])
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(sp.outputs['X'], ad.inputs[0]); nt.links.new(sp.outputs['Y'], ad.inputs[1])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = freq; nt.links.new(ad.outputs[0], mu.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(mu.outputs[0], fr.inputs[0])
    if kind == 'dots':
        mz = nt.nodes.new('ShaderNodeMath'); mz.operation = 'MULTIPLY'; mz.inputs[1].default_value = freq; nt.links.new(sp.outputs['Z'], mz.inputs[0])
        fz = nt.nodes.new('ShaderNodeMath'); fz.operation = 'FRACT'; nt.links.new(mz.outputs[0], fz.inputs[0])
        cx = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(fr.outputs[0], cx.inputs[0]); nt.links.new(fz.outputs[0], cx.inputs[1])
        dist = nt.nodes.new('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'; dist.inputs[1].default_value = (0.5, 0.5, 0)
        nt.links.new(cx.outputs[0], dist.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.13; nt.links.new(dist.outputs['Value'], lt.inputs[0])
    else:
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.5 if kind == 'stripes' else -1
        nt.links.new(fr.outputs[0], lt.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(lt.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*lin(c1), 1); mx.inputs[7].default_value = (*lin(c2), 1)
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    _cache[key] = m
    return m


def tiles(c1='#f4f1ea', c2='#d9d4c8', size=0.3, name='tiles', rough=0.35):
    """floor/wall checker tiles in world XY (floors) — set axis by using on floors only"""
    key = ('tiles', c1, c2, size)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name, rough)
    pos = _posnode(nt)
    ck = nt.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1.0 / size
    ck.inputs['Color1'].default_value = (*lin(c1), 1); ck.inputs['Color2'].default_value = (*lin(c2), 1)
    nt.links.new(pos, ck.inputs['Vector']); nt.links.new(ck.outputs['Color'], b.inputs['Base Color'])
    _cache[key] = m
    return m


def noisy(c1, c2, scale=3.0, rough=0.85, name='noisy'):
    """concrete / grass / dirt: two-tone soft noise (world space)"""
    key = ('noisy', c1, c2, scale)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name, rough)
    pos = _posnode(nt)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6.0
    nt.links.new(pos, nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (*lin(c1), 1)
    ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (*lin(c2), 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Base Color'])
    _cache[key] = m
    return m


# ================================================================== MATTE MASTER (Dec 4: no clay, real surface texture)
def _var(nt, b, base_rgb, var=0.05, rough=0.85, rvar=0.08, scale=6.0, vec=None):
    """tiny colour + roughness variation on a principled BSDF (no flat single values)"""
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 4.0
    if vec is not None:
        nt.links.new(vec, nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    lo = tuple(max(0, c * (1 - var)) for c in base_rgb); hi = tuple(min(1, c * (1 + var)) for c in base_rgb)
    ramp.color_ramp.elements[0].color = (*lo, 1); ramp.color_ramp.elements[1].color = (*hi, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough - rvar; mr.inputs['To Max'].default_value = min(1.0, rough + rvar)
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    try:
        b.inputs['Specular IOR Level'].default_value = 0.2
    except Exception:
        pass
    return ramp.outputs[0]


def matte(h, rough=0.85, var=0.05, name=None):
    key = ('matte', h, rough, var)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name or 'matte_' + h.lstrip('#'), rough)
    nt.links.new(_var(nt, b, lin(h), var, rough), b.inputs['Base Color'])
    _cache[key] = m
    return m


def painted_wall(h, name=None, mottle=0.06):
    """painted plaster: faint mottling + roughness variation + a whisper of bump"""
    key = ("wall", h, mottle)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name or 'wall_' + h.lstrip('#'), 0.9)
    pos = _posnode(nt)
    col = _var(nt, b, lin(h), mottle, 0.9, 0.06, scale=1.6, vec=pos)
    nt.links.new(col, b.inputs['Base Color'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 120; nt.links.new(pos, nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.04; nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs[0], b.inputs['Normal'])
    _cache[key] = m
    return m


def corduroy(h, ribs=90.0, axis='X', name=None):
    """corduroy / velvet ribs (the controller reel's green couch): dark grooves + bump"""
    key = ('cord', h, ribs, axis)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name or 'cord_' + h.lstrip('#'), 0.9, 0.5)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = axis; wv.wave_profile = 'SIN'
    wv.inputs['Scale'].default_value = ribs; wv.inputs['Distortion'].default_value = 0.0
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    base = _var(nt, b, lin(h), 0.04, 0.9, 0.05)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    nt.links.new(wv.outputs['Fac'], mx.inputs[0]); nt.links.new(base, mx.inputs[6]); mx.inputs[7].default_value = (0.6, 0.6, 0.6, 1)
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.003
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    _cache[key] = m
    return m


def weave(h, scale=180.0, name=None, bump=0.25):
    """fabric / carpet weave: fine checker bump + colour variation"""
    key = ('weave', h, scale)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name or 'weave_' + h.lstrip('#'), 0.92, 0.3)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ck = nt.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], ck.inputs['Vector'])
    base = _var(nt, b, lin(h), 0.05, 0.92, 0.04, scale=4)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.12
    nt.links.new(base, mx.inputs[6]); nt.links.new(ck.outputs['Color'], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.001
    nt.links.new(ck.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    _cache[key] = m
    return m


def floor_planks(c1='#a8743f', c2='#c48a50', gap='#4a2e18', plank=0.14, length=1.2, name='floor_planks2'):
    """wood floor: grain + plank seams (dark gap + bump) + staggered plank ends + per-plank tint"""
    key = ('planks2', c1, c2, plank)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name, 0.6)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    row = nt.nodes.new('ShaderNodeMath'); row.operation = 'MULTIPLY'; row.inputs[1].default_value = 1.0 / plank; nt.links.new(sp.outputs['Y'], row.inputs[0])
    rfl = nt.nodes.new('ShaderNodeMath'); rfl.operation = 'FLOOR'; nt.links.new(row.outputs[0], rfl.inputs[0])
    rfr = nt.nodes.new('ShaderNodeMath'); rfr.operation = 'FRACT'; nt.links.new(row.outputs[0], rfr.inputs[0])
    off = nt.nodes.new('ShaderNodeMath'); off.operation = 'MULTIPLY'; off.inputs[1].default_value = 0.37 * length; nt.links.new(rfl.outputs[0], off.inputs[0])
    xs = nt.nodes.new('ShaderNodeMath'); xs.operation = 'ADD'; nt.links.new(sp.outputs['X'], xs.inputs[0]); nt.links.new(off.outputs[0], xs.inputs[1])
    xl = nt.nodes.new('ShaderNodeMath'); xl.operation = 'MULTIPLY'; xl.inputs[1].default_value = 1.0 / length; nt.links.new(xs.outputs[0], xl.inputs[0])
    xfr = nt.nodes.new('ShaderNodeMath'); xfr.operation = 'FRACT'; nt.links.new(xl.outputs[0], xfr.inputs[0])
    # seams: near 0 in either direction
    def edge(v, w):
        a = nt.nodes.new('ShaderNodeMath'); a.operation = 'LESS_THAN'; a.inputs[1].default_value = w; nt.links.new(v, a.inputs[0]); return a.outputs[0]
    sy = edge(rfr.outputs[0], 0.05); sx = edge(xfr.outputs[0], 0.012)
    seam = nt.nodes.new('ShaderNodeMath'); seam.operation = 'MAXIMUM'; nt.links.new(sy, seam.inputs[0]); nt.links.new(sx, seam.inputs[1])
    # grain + per-plank tint
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 4.0; wv.inputs['Distortion'].default_value = 3.0; wv.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '1D'; nt.links.new(rfl.outputs[0], wn.inputs['W'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*lin(c1), 1); ramp.color_ramp.elements[1].color = (*lin(c2), 1)
    mixf = nt.nodes.new('ShaderNodeMath'); mixf.operation = 'MULTIPLY_ADD'; mixf.inputs[1].default_value = 0.5
    nt.links.new(wv.outputs['Fac'], mixf.inputs[0]); nt.links.new(wn.outputs['Value'], mixf.inputs[2])
    nt.links.new(mixf.outputs[0], ramp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    nt.links.new(seam.outputs[0], mx.inputs[0]); nt.links.new(ramp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin(gap), 1)
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(seam.outputs[0], inv.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.5; bp.inputs['Distance'].default_value = 0.002
    nt.links.new(inv.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.45; rr.inputs['To Max'].default_value = 0.7
    nt.links.new(wn.outputs['Value'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    _cache[key] = m
    return m


def metal(h='#b9bcc0', rough=0.35, name=None):
    key = ('metal', h, rough)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name or 'metal_' + h.lstrip('#'), rough)
    b.inputs['Base Color'].default_value = (*lin(h), 1); b.inputs['Metallic'].default_value = 1.0
    _cache[key] = m
    return m


def glass(name='glass'):
    if ('glass',) in _cache:
        return _cache[('glass',)]
    m, nt, b = _new(name, 0.05)
    b.inputs['Base Color'].default_value = (0.95, 0.97, 1.0, 1)
    try:
        b.inputs['Transmission Weight'].default_value = 1.0
    except Exception:
        pass
    _cache[('glass',)] = m
    return m


def tile_grout(c='#efe9de', grout='#b8ad9c', size=0.15, name=None):
    """tiles with grout lines + bump (kitchens / bathrooms), world XZ (walls) or XY via the object"""
    key = ('tileg', c, grout, size)
    if key in _cache:
        return _cache[key]
    m, nt, b = _new(name or 'tile_' + c.lstrip('#'), 0.35)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0 / size; br.offset = 0.0
    br.inputs['Mortar Size'].default_value = 0.01; br.inputs['Color1'].default_value = (*lin(c), 1); br.inputs['Color2'].default_value = (*lin(c), 1)
    br.inputs['Mortar'].default_value = (*lin(grout), 1); br.inputs['Brick Width'].default_value = 1.0; br.inputs['Row Height'].default_value = 1.0
    nt.links.new(tc.outputs['Object'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    _cache[key] = m
    return m
