"""Light presets for rooms_v2 (ROOM-LIGHT-GUIDE.md section 2). One clear MAIN light per shot.
    import light_presets as LP
    LP.render_setup(samples=56)                       # Cycles GPU, OIDN, AgX Medium High Contrast, exposure -0.35, bloom
    LP.apply('day_warm', L)                           # L = dict(c=(x,y,z), size=(w,d,h), window=((x,y,z), (dx,dy,dz)) or None,
                                                      #          lamps=[(x,y,z), ...] practical bulbs to boost at night, cam=(x,y,z))
Presets: day_warm, golden, night_lamp, dawn, store, garage, outdoor_sun, outdoor_night, snow
Practical lamps (props) carry their own lights; a preset only adds sun / sky / window / fill and sets the world."""
import math, os, sys
import bpy
from mathutils import Vector

LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if LIB not in sys.path:
    sys.path.insert(0, LIB)
import mats as MT

PRESETS = ('day_warm', 'golden', 'night_lamp', 'dawn', 'store', 'garage', 'outdoor_sun', 'outdoor_night', 'snow')
EXPOSURE = -0.35


# ------------------------------------------------------------------ render setup
def render_setup(samples=56, w=540, h=960):
    import render_util as RU
    RU.setup(samples=samples, w=w, h=h)
    sc = bpy.context.scene
    sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1
    sc.cycles.sample_clamp_indirect = 6.0                      # no fireflies from lamp bounces
    sc.view_settings.view_transform = 'AgX'
    for name in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try:
            sc.view_settings.look = name; break
        except Exception:
            pass
    sc.view_settings.exposure = EXPOSURE
    _bloom(sc)
    return sc


def _bloom(sc, threshold=1.0, strength=0.35, size=0.55):
    """subtle bloom on bulbs, shades and bright windows + a touch of saturation"""
    try:
        sc.render.use_compositing = True
        if hasattr(sc, 'compositing_node_group'):
            ng = bpy.data.node_groups.new('comp', 'CompositorNodeTree')
            ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
            sc.compositing_node_group = ng
            rl = ng.nodes.new('CompositorNodeRLayers'); go = ng.nodes.new('NodeGroupOutput')
        else:
            sc.use_nodes = True; ng = sc.node_tree
            rl = ng.nodes['Render Layers']; go = ng.nodes['Composite']
        gl = ng.nodes.new('CompositorNodeGlare')
        for k, v in (('glare_type', 'BLOOM'), ('quality', 'HIGH'), ('threshold', threshold), ('size', 7)):
            try:
                setattr(gl, k, v)
            except Exception:
                pass
        for k, v in (('Type', 'Bloom'), ('Threshold', threshold), ('Strength', strength), ('Size', size), ('Quality', 'High')):
            if k in gl.inputs:
                try:
                    gl.inputs[k].default_value = v
                except Exception:
                    pass
        ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
        last = gl.outputs['Image']
        try:
            hs = ng.nodes.new('CompositorNodeHueSat')
            if 'Saturation' in hs.inputs:
                hs.inputs['Saturation'].default_value = 1.06
            ng.links.new(last, hs.inputs['Image']); last = hs.outputs['Image']
        except Exception:
            pass
        ng.links.new(last, go.inputs[0])
    except Exception as e:
        print('BLOOM off', e)


# ------------------------------------------------------------------ helpers
def _world(h, s):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*MT.lin(h), 1); bg.inputs['Strength'].default_value = s
    return w


def light(kind, name, loc, energy, col, size=1.0, sy=None, angle=None, target=None, rot=None, shadow=True, spec=False):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
    if kind == 'AREA':
        if sy:
            d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy
        else:
            d.size = size
    elif kind in ('POINT', 'SPOT'):
        d.shadow_soft_size = size
    if kind == 'SUN' and angle is not None:
        d.angle = math.radians(angle)
    try:
        d.use_shadow = shadow
    except Exception:
        pass
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if rot is not None:
        o.rotation_euler = rot
    if not spec:
        try:
            o.visible_glossy = False
        except Exception:
            pass
    return o


def sun_dir(el_deg, az_deg):
    """direction the light TRAVELS (from the sun towards the ground); az 0 = from -Y (camera side), 90 = from +X"""
    el, az = math.radians(el_deg), math.radians(az_deg)
    return Vector((-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el)))


def sun(name, el, az, strength, col, angle=2.5):
    d = sun_dir(el, az)
    o = light('SUN', name, (0, 0, 8), strength, col, angle=angle)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def sky_world(top, mid, horizon, strength=1.0, ground=None, clouds=None):
    """gradient sky world (horizon -> mid -> top); below the horizon = ground colour"""
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    stops = [(0.0, ground or horizon), (0.5, horizon), (0.58, mid), (0.9, top)]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*MT.lin(stops[0][1]), 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*MT.lin(stops[-1][1]), 1)
    for p, h in stops[1:-1]:
        e = cr.elements.new(p); e.color = (*MT.lin(h), 1)
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1.0; mp.inputs['From Max'].default_value = 1.0
    nt.links.new(sp.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs['Result'], ramp.inputs[0])
    col = ramp.outputs[0]
    if clouds:
        col = _clouds(nt, tc, sp, col, *clouds)
    nt.links.new(col, bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return w


def _clouds(nt, tc, sp, sky, ccol, cover=0.5, shade=None, scale=2.2):
    """soft painted cumulus puffs: stretched, warped noise on the view direction, only above the horizon,
    a lighter top and a shaded underside so they read as round puffs, not fog."""
    N = nt.nodes.new; L = nt.links.new
    stretch = N('ShaderNodeVectorMath'); stretch.operation = 'MULTIPLY'; stretch.inputs[1].default_value = (1.0, 1.0, 3.2)
    L(tc.outputs['Generated'], stretch.inputs[0])
    warp = N('ShaderNodeTexNoise'); warp.inputs['Scale'].default_value = scale; warp.inputs['Detail'].default_value = 3.0
    warp.inputs['Distortion'].default_value = 0.35
    L(stretch.outputs[0], warp.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB'); cr = ramp.color_ramp
    lo = 0.62 - cover * 0.18
    cr.elements[0].position = lo; cr.elements[0].color = (0, 0, 0, 1)
    cr.elements[1].position = lo + 0.07; cr.elements[1].color = (1, 1, 1, 1)
    L(warp.outputs['Fac'], ramp.inputs[0])
    # horizon band: clouds from just above the horizon, thinning out high up
    hz = N('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = 0.015; hz.inputs['From Max'].default_value = 0.12
    L(sp.outputs['Z'], hz.inputs['Value'])
    hi = N('ShaderNodeMapRange'); hi.inputs['From Min'].default_value = 0.75; hi.inputs['From Max'].default_value = 0.35
    L(sp.outputs['Z'], hi.inputs['Value'])
    mk = N('ShaderNodeMath'); mk.operation = 'MULTIPLY'; mk.use_clamp = True
    L(hz.outputs['Result'], mk.inputs[0]); L(hi.outputs['Result'], mk.inputs[1])
    fac = N('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.use_clamp = True
    L(ramp.outputs[0], fac.inputs[0]); L(mk.outputs[0], fac.inputs[1])
    # puff shading: second noise (offset up) -> darker underside
    sh = N('ShaderNodeMix'); sh.data_type = 'RGBA'
    up = N('ShaderNodeVectorMath'); up.operation = 'ADD'; up.inputs[1].default_value = (0, 0, -0.03)
    L(stretch.outputs[0], up.inputs[0])
    w2 = N('ShaderNodeTexNoise'); w2.inputs['Scale'].default_value = scale; w2.inputs['Detail'].default_value = 3.0; w2.inputs['Distortion'].default_value = 0.35
    L(up.outputs[0], w2.inputs['Vector'])
    r2 = N('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = lo; r2.color_ramp.elements[1].position = lo + 0.2
    L(w2.outputs['Fac'], r2.inputs[0])
    L(r2.outputs[0], sh.inputs[0])
    sh.inputs[6].default_value = (*MT.lin(shade or ccol), 1); sh.inputs[7].default_value = (*MT.lin(ccol), 1)
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
    L(fac.outputs[0], mx.inputs[0]); L(sky, mx.inputs[6]); L(sh.outputs[2], mx.inputs[7])
    return mx.outputs[2]


WARM_SUN = (1.0, 0.80, 0.58)
GOLD_SUN = (1.0, 0.62, 0.36)
WARM_FILL = (1.0, 0.80, 0.62)
LAMP = (1.0, 0.68, 0.40)
MOON = (0.50, 0.62, 1.0)
DAWN_BLUE = (0.62, 0.72, 1.0)


def _fill(L, energy, col=WARM_FILL, size=3.0):
    c = Vector(L['c']); w, d, h = L['size']
    col = L.get('fill_col', col)                                  # Dec 9: rooms can ask for a cool fill vs their warm key
    cam = Vector(L.get('cam', (c.x + 0.6, c.y - d * 0.55, h * 0.55)))
    pos = cam + Vector((0.5, -0.4, 0.5))
    return light('AREA', 'fill', pos, energy, col, size=size, target=c)


def _window_sun(L, el, strength, col, angle=2.0):
    """sun shining IN through L['window'] (loc, inward dir): rays travel along inward, dropping by el degrees"""
    wl, wd = Vector(L['window'][0]), Vector(L['window'][1]).normalized()
    d = Vector((wd.x, wd.y, 0)).normalized() * math.cos(math.radians(el)) + Vector((0, 0, -math.sin(math.radians(el))))
    o = light('SUN', 'sun', wl - d * 5, strength, col, angle=angle)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


def _window_glow(L, energy, col, size=1.2):
    wl, wd = Vector(L['window'][0]), Vector(L['window'][1]).normalized()
    c = Vector(L['c'])
    return light('AREA', 'window_sky', wl + wd * 0.25, energy, col, size=size, target=c + Vector((0, 0, -0.5)))


# ------------------------------------------------------------------ presets
def apply(preset, L):
    """L: c, size, window (opt), cam (opt), key (opt: (loc, target) of a key light when there is no window),
    lamps (opt), fill_k (opt multiplier), sun_az/sun_el (outdoor)"""
    k = L.get('fill_k', 1.0)
    EXPO = dict(night_lamp=-1.15, dawn=-0.8, outdoor_night=-0.6, golden=-0.3, outdoor_golden=-0.3)
    bpy.context.scene.view_settings.exposure = L.get('exposure', EXPO.get(preset, EXPOSURE))
    win = L.get('window')
    out = []
    if preset == 'day_warm':
        _world('#2a1c12', 0.18)
        if win:
            out.append(_window_sun(L, L.get('sun_el', 30), L.get('sun_k', 3.2), WARM_SUN))
            out.append(_window_glow(L, 120, (1.0, 0.9, 0.78)))
        if L.get('key'):
            kl, kt = L['key']; out.append(light('AREA', 'key', kl, L.get('key_w', 220), WARM_SUN, size=1.0, target=kt))
        out.append(_fill(L, 34 * k))
    elif preset == 'golden':
        _world('#3a2414', 0.16)
        if win:
            out.append(_window_sun(L, min(L.get('sun_el', 12), 12), L.get('sun_k', 3.2) * 1.9, GOLD_SUN))
            out.append(_window_glow(L, 150, (1.0, 0.62, 0.36)))
        if L.get('key'):
            kl, kt = L['key']; out.append(light('AREA', 'key', kl, L.get('key_w', 260), GOLD_SUN, size=0.8, target=kt))
        if L.get('rim'):
            rl, rt = L['rim']; out.append(light('AREA', 'rim', rl, L.get('rim_w', 160), GOLD_SUN, size=0.6, target=rt))
        out.append(_fill(L, 18 * k, (1.0, 0.66, 0.42)))
    elif preset == 'night_lamp':
        _world('#0a0f1e', 0.06)
        if win:
            out.append(_window_glow(L, L.get('window_w', 90), MOON, size=1.2))
        out.append(_fill(L, 6 * k, (1.0, 0.7, 0.45)))
    elif preset == 'dawn':
        _world('#2a3448', 0.10)
        if win:
            out.append(_window_glow(L, 140, DAWN_BLUE, size=1.6))
            out.append(_window_sun(L, 6, 0.8, (1.0, 0.75, 0.6), angle=6))
        out.append(_fill(L, 14 * k, (0.8, 0.82, 0.95)))
    elif preset == 'store':
        _world('#e8dfd0', 0.15)
        c = Vector(L['c']); w, d, h = L['size']
        for i in range(L.get('panels', 3)):
            y = c.y - d * 0.3 + i * d * 0.3
            out.append(light('AREA', 'panel', (c.x, y, h - 0.05), L.get('panel_w', 260), (1.0, 0.94, 0.84), size=1.2, sy=0.5, rot=(0, 0, 0)))
        out.append(_fill(L, 70 * k, (1.0, 0.86, 0.7)))
    elif preset == 'garage':
        _world('#4a3a2c', 0.18)
        c = Vector(L['c']); w, d, h = L['size']
        out.append(light('AREA', 'tube', (c.x, c.y, h - 0.1), 110, (0.92, 0.96, 1.0), size=1.4, sy=0.15, rot=(0, 0, 0)))
        if win:
            out.append(_window_glow(L, 110, (1.0, 0.9, 0.76), size=1.6))
            if L.get('door_sun'):
                out.append(_window_sun(L, L.get('sun_el', 22), L.get('sun_k', 3.0), WARM_SUN))
        if L.get('key'):
            kl, kt = L['key']; out.append(light('AREA', 'work_lamp', kl, L.get('key_w', 90), LAMP, size=0.4, target=kt))
        out.append(_fill(L, 14 * k, (1.0, 0.8, 0.6)))
    elif preset == 'outdoor_sun':
        sky_world('#6fa6dc', '#b4d2ea', '#f2e4c8', 0.8, ground='#6a5a40', clouds=('#fdfaf3', 0.62, '#cdd3dc'))
        out.append(sun('sun', L.get('sun_el', 38), L.get('sun_az', 225), L.get('sun_k', 3.6), WARM_SUN, angle=2))
        out.append(_fill(L, 120 * k, (1.0, 0.86, 0.7), size=5))
    elif preset == 'outdoor_golden':
        sky_world('#7d8fc4', '#e79a8a', '#fcc98a', 0.85, ground='#5a4030', clouds=('#ffd2a8', 0.45, '#b77c86'))
        out.append(sun('sun', L.get('sun_el', 9), L.get('sun_az', 200), L.get('sun_k', 3.4), GOLD_SUN, angle=3))
        out.append(_fill(L, 110 * k, (1.0, 0.74, 0.55), size=5))
    elif preset == 'outdoor_night':
        sky_world('#070b1c', '#0f1a3a', '#22325e', 0.45, ground='#05070d', clouds=('#26355e', 0.4, '#141c36'))
        out.append(sun('moon', 35, L.get('sun_az', 140), 0.45, MOON, angle=4))
        # Dec 9: wide outdoor shots put the set ~9 m from the camera, so the camera-side fill scales with distance
        dist = (Vector(L.get('cam', L['c'])) - Vector(L['c'])).length
        out.append(_fill(L, min(55.0, 13 * max(1.0, (dist / 4.0) ** 2)) * k, (0.7, 0.75, 1.0), size=6))
    elif preset == 'snow':
        sky_world('#9fb3cc', '#c9d4e0', '#e8e6e2', 0.9, ground='#d8dde4', clouds=('#f1f3f6', 0.65, '#b9c3d0'))
        out.append(sun('sun', L.get('sun_el', 18), L.get('sun_az', 210), 1.4, (1.0, 0.86, 0.72), angle=6))
        out.append(_fill(L, 120 * k, (0.92, 0.94, 1.0), size=6))
    else:
        raise ValueError('unknown preset ' + preset)
    return out
