"""ONE runner for every Maybeville video (Dec 9, 2026). A video = one short story file; this script does the rest.

  blender -b --factory-startup -P kit/story_run.py -- STORY.py FRAMES_DIR [START END]
  env:  FRAMES=1,60,100 (only these)   SAMPLES=n   JCHECK=1 (glitch scan only)   SAVEBLEND=path.blend   STILL=1 (frame 1 only)
Easiest: tools/make_video.ps1 -Story kit/stories/<name>/story.py   (scan -> render -> sound -> text -> MP4 -> contact sheet)

STORY.py holds a dict STORY (data) and, only if the video needs something the kit doesn't have, two optional hooks:
    def extra(ctx):        custom props / one-off build code, runs after cast + props, before the beats
    def per_frame(ctx, f): custom per-frame keys (a fork, a sliding plate ...), runs for f = 1..frames after the beats
ctx = dict(sc, cast{id: Person}, objs{name: object}, spec (room), STORY, MO, PO, G, MT, P, P2, P3, RU, LP, Vector, NF)
See kit/stories/README.md for every key. Anything new built in a hook that will be reused -> move it into kit/library.
"""
import sys, os, math, time, random, importlib, runpy, inspect
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, 'library'); RV2 = os.path.join(LIB, 'rooms_v2')
for p in (LIB, RV2):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy
from mathutils import Vector
T0 = time.time()
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
STORY_PATH = os.path.abspath(a[0])
SDIR = os.path.dirname(STORY_PATH)
OUT = os.path.abspath(a[1]) if len(a) > 1 else os.path.join(SDIR, 'frames')
bpy.ops.wm.read_factory_settings(use_empty=True)

import render_util as RU, people as PP, pose as PO, mats as MT, geo as G, motions as MO, props as P, props2 as P2, props3 as P3
import light_presets as LP, registry as REG, rk
from palette import CLOTH, HAIR, SKIN, SHOE

NS = runpy.run_path(STORY_PATH)
S = NS['STORY']
if 'text' in S:                                          # captions + label for tools/finish_clip.py
    import json
    json.dump(S['text'], open(os.path.join(SDIR, 'text.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
NF = int(S.get('frames', 120))
F0 = int(a[2]) if len(a) > 2 else 1
F1 = int(a[3]) if len(a) > 3 else NF
LP.render_setup(samples=int(os.environ.get('SAMPLES', S.get('samples', 16))))
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF
MODS = dict(P=P, P2=P2, P3=P3, props=P, props2=P2, props3=P3, rk=rk, G=G)


def V(x):
    return Vector(x) if x is not None else None


def eio(t):
    t = min(max(t, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * t)


# ================================================================ room (rooms_v2 library)
info = REG.get(S['room'])
variant = S.get('variant') or info['variants'][0]
spec = getattr(importlib.import_module(info['module']), 'build_' + S['room'])(variant)
rk.finish_pose()


def drop(name):
    """delete a room object and its children (exact name, or 'prefix*')"""
    hits = [o for o in bpy.data.objects if (o.name.startswith(name[:-1]) if name.endswith('*') else o.name == name)]
    for ob in hits:
        if ob.name not in bpy.data.objects:
            continue
        for c in list(ob.children_recursive) + [ob]:
            if c.name in bpy.data.objects:
                bpy.data.objects.remove(c, do_unlink=True)
    return len(hits)


for nm in S.get('drop', ()):
    if not drop(nm):
        print('WARN drop: no object', nm)

# ================================================================ props:  dict(fn='P2.chair2', name='chair', at=(x,y,z), rot=deg, **opts)
objs = {}
for pr in S.get('props', ()):
    pr = dict(pr); mod, fn = pr.pop('fn').split('.')
    name = pr.pop('name', fn); at = tuple(pr.pop('at', (0, 0, 0))); rot = pr.pop('rot', 0)
    objs[name] = getattr(MODS[mod], fn)(name, at, rot, None, **pr)

# ================================================================ cast
def _col(table, v, default):
    return table.get(v, v) if v else default


cast = {}
for c in S.get('cast', ()):
    c = dict(c); pid = c.pop('id')
    colors = {k: (CLOTH.get(v, SHOE.get(v, v)) if isinstance(v, str) else v) for k, v in c.pop('colors', {}).items()}
    at = c.pop('at', (0, 0)); at = tuple(at) + (0,) * (3 - len(at))
    per = PP.build_person(pid, c.pop('kind', 'man'), c.pop('hair', 'short'), c.pop('outfit', 'tshirt'),
                          skin=_col(SKIN, c.pop('skin', 'light'), SKIN['light']), colors=colors,
                          hair_col=_col(HAIR, c.pop('hair_col', 'brown'), HAIR['brown']),
                          expr=c.pop('expr', 'soft'), loc=at, yaw_deg=c.pop('yaw', 0), **c)
    PO.relax(per); cast[pid] = per
sc.frame_set(1); PO.upd()

ctx = dict(sc=sc, cast=cast, objs=objs, spec=spec, STORY=S, MO=MO, PO=PO, G=G, MT=MT, P=P, P2=P2, P3=P3, RU=RU, LP=LP,
           Vector=Vector, NF=NF, eio=eio, drop=drop, SDIR=SDIR)
if 'extra' in NS:
    NS['extra'](ctx)


# ================================================================ beats
def head_of(per):
    sc.frame_set(sc.frame_current); bpy.context.view_layer.update()
    return per.arm.matrix_world @ PO.pb(per, 'Head').head + Vector((0, 0, per.head_r * 0.2))


def resolve(v):
    """'mom' -> Person, '@name' -> object (props / room), '^mom' -> mom's head position, lists recurse"""
    if isinstance(v, str):
        if v in cast:
            return cast[v]
        if v.startswith('^') and v[1:] in cast:
            return head_of(cast[v[1:]])
        if v.startswith('@'):
            return objs.get(v[1:]) or bpy.data.objects[v[1:]]
        return v
    if isinstance(v, (list, tuple)) and v and all(isinstance(x, (int, float)) for x in v):
        return tuple(v)
    if isinstance(v, list):
        return [resolve(x) for x in v]
    if isinstance(v, dict):
        return {k: resolve(x) for k, x in v.items()}
    return v


# expr / gaze / blinks are face timeline entries; everything else is a motions.py call: fn(person(s), f0=frame, **kw)
beats = sorted(S.get('beats', ()), key=lambda b: (b['f'], 0 if b['do'] in ('sit_chair', 'sit_floor', 'lie_asleep') else 1))
blinked = set()
for b in beats:
    b = dict(b); f = b.pop('f'); do = b.pop('do'); who = b.pop('who')
    people = [cast[w] for w in (who if isinstance(who, (list, tuple)) else [who])]
    kw = resolve(b)
    if 'until' in kw:                                    # convenience: until= -> the move's end frame (2nd positional)
        kw['f1'] = kw.pop('until')
    if do == 'expr':
        MO.expr(people[0], f, kw.get('name'), eyes=kw.get('eyes'), mouth=kw.get('mouth'))
    elif do == 'gaze':
        MO.gaze(people[0], f, kw.get('dx', 0), kw.get('dy', 0))
    elif do == 'blinks':
        MO.blinks(people[0], f, kw.get('f1', NF), kw.get('seed', 0)); blinked.add(people[0].name)
    else:                                                # people fill the first params, the beat frame goes to f0 / f
        fn = getattr(MO, do)
        prm = inspect.signature(fn).parameters
        fk = 'f0' if 'f0' in prm else ('f' if 'f' in prm else None)
        if fk:
            kw[fk] = f
        sc.frame_set(f); PO.upd()
        fn(*people, **kw)
for pid, per in cast.items():                            # everyone blinks unless the story set blinks itself
    if per.name not in blinked:
        MO.blinks(per, 1, NF, seed=len(pid))

if 'per_frame' in NS:
    for f in range(1, NF + 1):
        sc.frame_set(f); PO.upd()
        NS['per_frame'](ctx, f)

if S.get('feet_on_floor', True) and cast:
    MO.feet_on_floor(1, NF, people=list(cast.values()))
if S.get('secondary', True) and cast:
    MO.secondary(1, NF, people=list(cast.values()))
MO.install_face_handler()

# ================================================================ light
L_ = spec['L']
cam_cfg = S.get('camera', {})
room_cam = spec['cam']
CA = V(cam_cfg.get('start', room_cam[0])); CB = V(cam_cfg.get('end', cam_cfg.get('start', room_cam[0])))
L_['cam'] = tuple(CA)
lt = S.get('light', {})
if 'lamps' in lt:
    L_['lamps'] = [V(x) for x in lt['lamps']]
if 'exposure' in lt:
    L_['exposure'] = lt['exposure']
LP.apply(lt.get('preset') or info['presets'].get(variant, variant), L_)
if lt.get('view_k'):                                     # brighten what you see through windows (night views read black)
    for mt in bpy.data.materials:
        if mt.name.startswith('view_') and mt.node_tree:
            for nd in mt.node_tree.nodes:
                for key in ('Strength', 'Emission Strength'):
                    if nd.type in ('EMISSION', 'BACKGROUND', 'BSDF_PRINCIPLED') and key in nd.inputs:
                        nd.inputs[key].default_value *= lt['view_k']
if 'exposure' in lt:
    sc.view_settings.exposure = lt['exposure']

# ================================================================ camera: still, or an eased move start -> end; aim + focus can follow a person
AIM0 = cam_cfg.get('aim', room_cam[1]); AIM1 = cam_cfg.get('aim_end', AIM0)
FOC = cam_cfg.get('focus', AIM0)


def pt(v):
    v = resolve(v)
    return head_of(v) if hasattr(v, 'arm') else Vector(v)


sc.frame_set(1)
RU.camera(tuple(CA), tuple(pt(AIM0)), lens=cam_cfg.get('lens', room_cam[2]), fstop=cam_cfg.get('fstop', spec.get('fstop', 4.0)),
          focus=tuple(pt(FOC)))
cam = sc.camera
for f in range(1, NF + 1):
    k = eio((f - 1) / max(1, NF - 1))
    sc.frame_set(f); bpy.context.view_layer.update()
    cam.location = CA.lerp(CB, k)
    aim = pt(AIM0).lerp(pt(AIM1), k)
    cam.rotation_euler = (aim - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.dof.focus_distance = (pt(FOC) - cam.location).length
    cam.data.keyframe_insert('dof.focus_distance', frame=f)

# ================================================================ glitch scan (same pop finder as checks/motion_clip.py)
if os.environ.get('JCHECK'):
    J = ('hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r', 'Head', 'pelvis', 'foot_l', 'foot_r')
    Pp = {}
    for i in range(1, NF + 1):
        sc.frame_set(i); bpy.context.view_layer.update()
        for per in cast.values():
            for j in J:
                Pp.setdefault((per.name, j), []).append((per.arm.matrix_world @ PO.pb(per, j).tail).copy())
    pops = []
    JT = float(os.environ.get('JT', S.get('jt', 0.025)))
    for k, ps in Pp.items():
        for i in range(1, len(ps) - 1):
            jerk = (ps[i + 1] - 2 * ps[i] + ps[i - 1]).length
            if jerk > JT:
                pops.append((jerk, i + 1, k))
    pops.sort(reverse=True)
    for jerk, f, k in pops[:20]:
        print('POP %s %s frame %d jerk %.3f' % (k[0], k[1], f, jerk))
    print('POPS %d' % len(pops)); raise SystemExit

if os.environ.get('PROBE'):                              # PROBE=mug_mom: is the object in a hand / at a mouth? (text only, cheap)
    ob = objs.get(os.environ['PROBE']) or bpy.data.objects[os.environ['PROBE']]
    for i in range(1, NF + 1, int(os.environ.get('PSTEP', '4'))):
        sc.frame_set(i); bpy.context.view_layer.update()
        o = ob.matrix_world.translation
        row = []
        for per in cast.values():
            for s in ('l', 'r'):
                palm = per.arm.matrix_world @ PO.pb(per, 'middle_01_' + s).head
                row.append('%s.%s %.3f' % (per.name, s, (palm - o).length))
            hc = per.arm.matrix_world @ PO.pb(per, 'Head').head
            fw = (per.arm.matrix_world.to_3x3() @ PO.pb(per, 'Head').matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
            row.append('%s.mouth %.3f' % (per.name, (hc - o).length))
        print('PROBE f%03d obj(%.2f,%.2f,%.2f) parent=%s  %s' % (i, o.x, o.y, o.z, ob.parent.name if ob.parent else '-', '  '.join(row)))
    raise SystemExit

if os.environ.get('SAVEBLEND'):
    sc.name = os.path.basename(SDIR); MO.bake_faces_for_save()
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVEBLEND'], copy=True, compress=True); print('SAVED_BLEND'); raise SystemExit

# ================================================================ render
RU.reel_look()
os.makedirs(OUT, exist_ok=True)
t1 = time.time(); n = 0
if os.environ.get('STILL'):
    todo = [1]
elif os.environ.get('FRAMES'):
    todo = [int(x) for x in os.environ['FRAMES'].split(',')]
else:
    todo = range(F0, F1 + 1)
for f in todo:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, 'f_%04d.png' % f)
    bpy.ops.render.render(write_still=True); n += 1
    print('FRAME %d %.1fs' % (f, time.time() - t1), flush=True)
print('DONE build %.1fs render %.1fs  (%.1f s/frame)' % (t1 - T0, time.time() - t1, (time.time() - t1) / max(n, 1)))
