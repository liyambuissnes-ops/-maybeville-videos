"""Render setup shared by library checks and videos: Cycles on the AMD GPU (HIP), OIDN denoise, AgX."""
import os, math
import bpy
from mathutils import Vector


def setup(samples=48, w=540, h=960, engine='CYCLES'):
    sc = bpy.context.scene
    sc.render.engine = engine
    dev = 'CPU'
    if engine == 'CYCLES':
        pr = bpy.context.preferences.addons['cycles'].preferences
        import os as _os
        for t in (() if _os.environ.get('FORCE_CPU') else ('HIP', 'OPTIX', 'CUDA', 'ONEAPI')):          # FORCE_CPU=1: a CPU job next to GPU jobs
            try:
                pr.compute_device_type = t; pr.get_devices()
                if [d for d in pr.devices if d.type == t]:
                    for d in pr.devices:
                        d.use = d.type == t
                    sc.cycles.device = 'GPU'; dev = t; break
            except Exception:
                pass
        sc.cycles.samples = samples; sc.cycles.use_denoising = True
        try:
            sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        except Exception:
            pass
        sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.fps = 24
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'          # washed, filmic colours (user: Punchy looked like Play-Doh)
    print('DEVICE', dev)
    return dev


def world(h='#6b5544', strength=0.35):
    from mats import lin
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*lin(h), 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = strength
    return w


def area(name, loc, target, energy, size, col=(1, 0.85, 0.7), sy=None, coll=None):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = col
    if sy:
        d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy
    else:
        d.size = size
    o = bpy.data.objects.new(name, d); (coll or bpy.context.scene.collection).objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def camera(loc, look, lens=35, fstop=None, focus=None, name='cam'):
    """env ROOM_TIGHT=k (rooms): dolly the camera k of the way towards its focus point, aim half-way to it, shallow DOF"""
    import os
    k = float(os.environ.get('ROOM_TIGHT', '0') or 0)
    if k and focus is not None:
        f = Vector(focus); loc = tuple(f + (Vector(loc) - f) * (1 - k)); look = tuple(Vector(look).lerp(f, 0.5))
        fstop = min(fstop or 2.8, 2.8)
    sc = bpy.context.scene
    cd = bpy.data.cameras.new(name); cd.lens = lens
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); sc.camera = c
    c.location = loc; c.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = (Vector(focus or look) - Vector(loc)).length
    return c


def render(path):
    sc = bpy.context.scene
    if os.environ.get('SAVEBLEND'):                 # kit file: save this scene instead of rendering
        import sys as _s
        if not getattr(sc, '_reel_look_done', False):
            reel_look()
        sc.name = os.environ.get('SCENENAME', sc.name)
        if 'motions' in _s.modules:
            _s.modules['motions'].bake_faces_for_save()
        bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'], copy=True, compress=True)
        print('SAVED_BLEND', sc.name); raise SystemExit
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not getattr(sc, '_reel_look_done', False):
        reel_look()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ the reel look, applied to EVERYTHING before a render
BODY_FACET_DEG = 14   # lower = more visible facets on people (reel 'edges')


def reel_look(angle_deg=16, min_rough=0.0, spec=0.5):   # Dec 4: forced matte read as Play-Doh
    """tinyplanetlab texture (Dec 4): faceted low-poly shading on every mesh + matte materials everywhere.
    Called automatically by render()."""
    import math as _m
    done = set()
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and ob.data.name not in done:
            done.add(ob.data.name)
            me = ob.data
            if not any(p.use_smooth for p in me.polygons):
                continue                                      # already flat
            if ob.name.endswith('_head') or '_hair' in ob.name:
                continue                                      # faces + hair stay smooth (approved)
            if ob.get('smooth_cloth') or ob.name.endswith('_body'):
                try:
                    me.set_sharp_from_angle(angle=_m.radians(BODY_FACET_DEG))   # Dec 4: visible polygon edges on bodies + clothes
                except Exception:
                    pass
                continue
            try:
                me.set_sharp_from_angle(angle=_m.radians(ob.get('facet_deg', angle_deg)))   # opt-in softer facets (foliage)
            except Exception:
                pass
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                r = n.inputs['Roughness']
                if not r.is_linked:
                    r.default_value = max(r.default_value, min_rough)
                try:
                    n.inputs['Specular IOR Level'].default_value = min(n.inputs['Specular IOR Level'].default_value, spec)
                    n.inputs['Coat Weight'].default_value = 0.0
                    n.inputs['Sheen Weight'].default_value = min(n.inputs['Sheen Weight'].default_value, 0.1)
                except Exception:
                    pass
