"""Light presets for library sets. apply(preset, room) where room = dict(c=(x,y,z) centre, size=(w,d,h),
window=(loc, inward_dir) or None). Practical lamps (props) bring their own lights; these add sky/sun/fill.
Presets: sunny_window, golden_hour, night, garage_fluorescent, store, outdoor_day, outdoor_dusk"""
import math
import bpy
from mathutils import Vector
import mats as MT

PRESETS = ('sunny_window', 'golden_hour', 'night', 'garage_fluorescent', 'store', 'outdoor_day', 'outdoor_dusk')


def _world(h, s, coll=None):
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*MT.lin(h), 1); bg.inputs['Strength'].default_value = s


def _add(kind, name, loc, energy, col, coll=None, size=1.0, angle=None, target=None, sy=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
    if kind == 'AREA':
        if sy:
            d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy
        else:
            d.size = size
    if kind == 'SUN' and angle is not None:
        d.angle = math.radians(angle)
    o = bpy.data.objects.new(name, d); (coll or bpy.context.scene.collection).objects.link(o); o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    try:
        o.visible_glossy = False
    except Exception:
        pass
    return o


def apply(preset, room, coll=None):
    c = Vector(room['c']); w, d, h = room['size']
    win = room.get('window')
    out = []
    cam_side = c + Vector((0.6, -d * 0.45, h * 0.55))          # soft fill from the camera side (front of the room)
    if preset in ('sunny_window', 'golden_hour'):
        warm = preset == 'golden_hour'
        _world('#f2d2a8' if warm else '#d9e4ec', 0.22 if warm else 0.32)
        if win:
            wl, wd = Vector(win[0]), Vector(win[1]).normalized()
            el = 18 if warm else 38
            src = wl - wd * 6 + Vector((0, 0, 6 * math.tan(math.radians(el))))
            out.append(_add('SUN', 'sun', src, 3.2 if warm else 4.0, (1.0, 0.72, 0.48) if warm else (1.0, 0.92, 0.8), coll, angle=3, target=wl + wd * 1.5))
            out.append(_add('AREA', 'window_sky', wl + wd * 0.3, 220 if warm else 260, (1.0, 0.82, 0.62) if warm else (0.92, 0.95, 1.0), coll, size=1.4, target=c))
        out.append(_add('AREA', 'fill', cam_side, 110, (1.0, 0.84, 0.66), coll, size=3.0, target=c))   # less fill = more contrast (reel look)
    elif preset == 'night':
        _world('#1b2540', 0.12)
        if win:
            wl, wd = Vector(win[0]), Vector(win[1]).normalized()
            out.append(_add('AREA', 'moon_window', wl + wd * 0.3, 90, (0.55, 0.65, 1.0), coll, size=1.3, target=c))
        out.append(_add('AREA', 'warm_fill', cam_side, 55, (1.0, 0.7, 0.45), coll, size=3.0, target=c))
    elif preset == 'garage_fluorescent':
        _world('#6b5544', 0.35)
        out.append(_add('AREA', 'tube_bounce', c + Vector((0, 0, h * 0.45)), 160, (1.0, 0.92, 0.8), coll, size=2.0, target=c - Vector((0, 0, h))))
        if win:
            wl, wd = Vector(win[0]), Vector(win[1]).normalized()
            out.append(_add('AREA', 'window_light', wl + wd * 0.3, 220, (1.0, 0.85, 0.65), coll, size=1.2, target=c))
        out.append(_add('AREA', 'fill', cam_side, 140, (1.0, 0.82, 0.62), coll, size=3.0, target=c))
    elif preset == 'store':
        _world('#e8e2d6', 0.5)
        for i in range(3):
            y = c.y - d * 0.35 + i * d * 0.35
            out.append(_add('AREA', 'store_panel', (c.x, y, c.z + h * 0.48), 300, (1.0, 0.95, 0.88), coll, size=1.2, sy=0.4, target=(c.x, y, 0)))
        out.append(_add('AREA', 'fill', cam_side, 160, (1.0, 0.88, 0.74), coll, size=3.0, target=c))
    elif preset in ('outdoor_day', 'outdoor_dusk'):
        dusk = preset == 'outdoor_dusk'
        _sky(dusk)
        el, az = (10, 230) if dusk else (40, 210)
        s = _add('SUN', 'sun', c + Vector((0, 0, 10)), 2.6 if dusk else 4.0, (1.0, 0.66, 0.42) if dusk else (1.0, 0.92, 0.8), coll, angle=4)
        s.rotation_euler = (math.radians(90 - el), 0, math.radians(az))
        out.append(s)
        out.append(_add('AREA', 'fill', cam_side, 260 if dusk else 200, (1.0, 0.78, 0.58), coll, size=4.0, target=c))
    return out


def _sky(dusk):
    """gradient sky world: gold horizon -> peach -> rose -> soft blue (dusk) or pale blue (day)"""
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])  # world: direction -1..1
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    stops = [(0.5, '#fcd79a'), (0.56, '#f7b78c'), (0.66, '#e79a9a'), (0.85, '#8fa6cf')] if dusk else [(0.5, '#f4efe2'), (0.6, '#cfe2ee'), (0.9, '#8fbbe0')]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*MT.lin(stops[0][1]), 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], (*MT.lin(stops[-1][1]), 1)
    for p, h in stops[1:-1]:
        e = cr.elements.new(p); e.color = (*MT.lin(h), 1)
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1.0; mp.inputs['From Max'].default_value = 1.0
    nt.links.new(sp.outputs['Z'], mp.inputs['Value']); nt.links.new(mp.outputs['Result'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.9 if dusk else 1.0
