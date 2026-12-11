"""Handling pack step 4, section E (Dec 10): acting beats the reels use a lot. Reached by stories through
handling.py (`from acting import *`). People first, then f0. Faces through motions.expr; bodies keyed on the rig.

walk_to, look_back, wait_by_window, check_watch, fall_asleep_sitting, silent_cry, hold_back_tears, sigh,
nervous_fidget, laugh_together, wave_goodbye, look_at_camera, sleep_on_couch
"""
import math
import bpy
from mathutils import Vector
import pose as PO
import motions as MO
import mats as MT
import geo as G
from motions import ss, expr, look_at

ARMS = MO.ARM_BONES


def _here(per):
    a = per.arm; bpy.context.view_layer.update()
    fw = (a.matrix_world.to_3x3() @ Vector((0, -1, 0))); fw.z = 0
    return Vector((a.location.x, a.location.y, 0)), fw.normalized()


# ------------------------------------------------------------------------------------------------ walking
def walk_to(per, f0, target, face=None, f1=None, speed=None, arms=1.0):
    """walk in a straight line from where the person is at f0 to `target` (xy), then (optional) turn to face `face`
    (a point). f1 = arrival frame (else from a calm pace). Returns the arrival frame."""
    sc = bpy.context.scene; sc.frame_set(f0)
    p0, _ = _here(per); t = Vector((target[0], target[1], 0))
    dist = (t - p0).length
    if dist < 0.05:
        f_end = f0
    else:
        spd = speed or 0.75
        f_end = f1 or int(f0 + (dist / spd + 0.6) * MO.FPS)
        MO.walk(per, f0, f_end, [(p0.x, p0.y), (t.x, t.y)], speed=dist / max(0.1, (f_end - f0) / MO.FPS - 0.5), arms=arms)
    if face is not None:
        fv = Vector((face[0], face[1], 0)) - t
        if fv.length > 1e-3:
            yaw = math.degrees(math.atan2(fv.x, -fv.y))
            MO.turn_to(per, f_end + 2, yaw, dur=14)
    return f_end


def look_back(per, f0, f1, path, at, look=(0.45, 0.75)):
    """walk away along `path` and, part way (fraction `look` of the walk), turn the head and chest back over the
    shoulder toward `at` (a point / '^person'), then face ahead again"""
    sc = bpy.context.scene
    MO.walk(per, f0, f1, path, arms=0.7)
    fa = f0 + int((f1 - f0) * look[0]); fb = f0 + int((f1 - f0) * look[1])
    sc.frame_set(fa); bpy.context.view_layer.update()
    a = per.arm; hd = a.matrix_world @ PO.pb(per, 'Head').head
    tgt = Vector(at)
    fw = a.matrix_world.to_3x3() @ Vector((0, -1, 0)); lf = a.matrix_world.to_3x3() @ Vector((1, 0, 0))
    v = tgt - hd; sgn = 1 if v.dot(lf) > 0 else -1                     # back over the shoulder nearer the target
    for f in range(fa - 6, fb + 10, 2):
        w = ss(fa - 6, fa + 6, f) * (1 - ss(fb, fb + 10, f))
        PO.setr(per, 'neck_01', y=sgn * 32 * w, frame=f); PO.setr(per, 'Head', y=sgn * 38 * w, z=sgn * 4 * w, frame=f)
    expr(per, fa, 'sad'); expr(per, fb + 6, 'soft')


# ------------------------------------------------------------------------------------------------ waiting, time
def wait_by_window(per, f0, f1, window, side='r', curtain=True):
    """standing at a window (`window` = a point on the glass / '#window_1'): one hand holds the curtain edge, the
    person looks out, breathes slowly, a small sigh near the end"""
    sc = bpy.context.scene; sc.frame_set(f0); bpy.context.view_layer.update()
    a = per.arm; w = Vector(window)
    hd = a.matrix_world @ PO.pb(per, 'Head').head
    lf = (a.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); sx = 1 if side == 'l' else -1
    out_pt = w + (w - hd).normalized() * 6.0; out_pt.z = hd.z - 0.2
    look_at(per, f0, out_pt, dur=14, hold=max(10, f1 - f0 - 14))
    MO.idle(per, f0, f1, breath=0.7, sway=0.4)
    if curtain:
        sh = a.matrix_world @ PO.pb(per, 'upperarm_' + side).head
        edge = Vector((w.x, w.y, sh.z + 0.05)) + lf * sx * 0.28
        PO.key(per, ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side], f0)
        for f in (f0 + 16, f1 - 4):
            PO.hand_to(per, side, sh.lerp(edge, 0.92), frame=f); PO.curl(per, side, 0.55, frame=f)
    sigh(per, max(f0 + 20, f1 - 40))
    expr(per, f0, 'sad')


def _watch(per, side='l', col='#3a3532', face='#efe6d2'):
    """a small wristwatch parented to the forearm (made once per person)"""
    nm = per.name + '_watch'
    if nm in bpy.data.objects:
        return bpy.data.objects[nm]
    a = per.arm; pb = PO.pb(per, 'lowerarm_' + side)
    E = bpy.data.objects.new(nm, None); bpy.context.scene.collection.objects.link(E)
    E.parent = a; E.parent_type = 'BONE'; E.parent_bone = 'lowerarm_' + side
    L = (pb.tail - pb.head).length
    E.location = (0, -L * 0.1, 0)                                      # bone-parent origin is the tail: back near the wrist
    G.box(E, 'watch_band', (0.07, 0.025, 0.07), MT.matte(col, 0.8, 0.02), (0, 0, 0))
    G.cyl(E, 'watch_face', 0.017, 0.008, MT.matte(face, 0.8, 0.02), (0, 0, 0.036), seg=16)
    return E


def check_watch(per, f0, side='l', hold=22, dur=12):
    """raises the forearm across the chest, turns the wrist, looks down at the watch, then lowers it again"""
    sc = bpy.context.scene; sc.frame_set(f0); bpy.context.view_layer.update()
    _watch(per, side)
    a = per.arm; R3 = a.matrix_world.to_3x3()
    fw = (R3 @ Vector((0, -1, 0))).normalized(); lf = (R3 @ Vector((1, 0, 0))).normalized(); sx = 1 if side == 'l' else -1
    bones = ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side]
    PO.key(per, bones, f0)
    chest = a.matrix_world @ PO.pb(per, 'spine_03').head
    spot = chest + fw * 0.3 - Vector((0, 0, 0.05)) + lf * sx * 0.02
    fa, fb = f0 + dur, f0 + dur + hold
    for f in (fa, fb):
        PO.hand_to(per, side, spot, frame=f); PO.palm_to(per, side, -fw + Vector((0, 0, -0.5)), frame=f, amount=0.6)
        PO.curl(per, side, 0.4, frame=f)
    look_at(per, fa - 4, spot - lf * sx * 0.08, dur=6, hold=hold - 2)
    PO.key(per, bones, fb + dur)
    MO.rest(per, fb + dur, ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side])
    expr(per, fa, 'worried')


# ------------------------------------------------------------------------------------------------ tired / asleep
def fall_asleep_sitting(per, f0, f1, nods=1):
    """seated (sit beat first): eyes get heavy, the head sinks, jerks back up once (`nods`), then the chin settles on
    the chest, shoulders slump, eyes closed, slow breathing"""
    PO.rest_head(per)                                  # bug guard: a resting head may tilt 30 deg, not 15
    T = f1 - f0
    expr(per, f0, 'sleepy')
    PO.key(per, ['neck_01', 'Head', 'spine_02', 'spine_03'], f0)
    f = f0
    for k in range(nods):
        fa = f0 + int(T * (0.15 + 0.25 * k)); fb = fa + 16
        PO.setr(per, 'neck_01', x=18, frame=fb); PO.setr(per, 'Head', x=16, frame=fb)
        PO.setr(per, 'neck_01', x=0, frame=fb + 5); PO.setr(per, 'Head', x=-4, frame=fb + 5)        # jerks awake
        expr(per, fb + 5, eyes='open'); expr(per, fb + 14, 'sleepy'); f = fb + 5
    fs = f + 20
    PO.setr(per, 'neck_01', x=26, frame=fs); PO.setr(per, 'Head', x=20, z=6, frame=fs)
    PO.setr(per, 'spine_02', x=6, frame=fs); PO.setr(per, 'spine_03', x=6, frame=fs)
    expr(per, fs - 6, 'asleep')
    MO.idle(per, fs, f1, breath=0.6, sway=0.0, head=False)


def sleep_on_couch(per, f0, f1, couch_top, yaw=0.0, blanket='#9fc4a8'):
    """lies asleep on the couch seat (`couch_top` = a point on the seat cushion, yaw = head direction) under a
    small throw blanket (motions.lie_asleep + a blanket from the body, like read_bedtime_story)"""
    PO.rest_head(per)                                  # bug guard: a resting head may tilt 30 deg, not 15
    import handling as HA
    MO.lie_asleep(per, f0, f1, couch_top, yaw=yaw, breath=0.6)
    bpy.context.scene.frame_set(f0); bpy.context.view_layer.update()
    pel = per.arm.matrix_world @ PO.pb(per, 'pelvis').head              # couch_top = where the body's middle lies
    mid = (pel + (per.arm.matrix_world @ PO.pb(per, 'Head').head)) / 2
    d = Vector(couch_top) - mid
    ad = per.arm.animation_data
    if ad and ad.action:
        for fc in HA._fcurves(per.arm):                                # Blender 5 layered actions
            if fc.data_path == 'location' and fc.array_index in (0, 1):
                for kp in fc.keyframe_points:
                    kp.co[1] += d[fc.array_index]; kp.handle_left[1] += d[fc.array_index]; kp.handle_right[1] += d[fc.array_index]
    else:
        per.arm.location.x += d.x; per.arm.location.y += d.y
    bpy.context.scene.frame_set(f0); bpy.context.view_layer.update()
    ft = (HA._bw(per, 'foot_l') + HA._bw(per, 'foot_r')) / 2; ch = HA._bw(per, 'spine_02')
    d = ch - ft; d.z = 0; L = d.length + 0.1; d.normalize(); c = (ft + ch) / 2
    G.box(None, per.name + '_throw', (0.5, L, 0.05), MT.weave(blanket, 160.0, bump=0.15),
          (c.x, c.y, HA._bw(per, 'pelvis').z + 0.08), rot=(0, 0, math.atan2(-d.x, d.y)), bevel=0.02)
    expr(per, f0, 'asleep')


# ------------------------------------------------------------------------------------------------ feelings
def silent_cry(per, f0, f1, look_down=True):
    """crying without shaking: tears, the lip trembles, the head is a little down, slow uneven breaths"""
    expr(per, f0, eyes='teary', mouth='frown')
    for k, f in enumerate(range(f0 + 10, f1, 5)):                      # the lip wobbles
        expr(per, f, mouth='wobble' if k % 2 == 0 else 'frown')
    expr(per, f0 + max(12, (f1 - f0) // 3), eyes='cry')
    if look_down:
        PO.key(per, ['neck_01', 'Head'], f0)
        PO.setr(per, 'neck_01', x=12, frame=f0 + 14); PO.setr(per, 'Head', x=8, frame=f0 + 14)
        PO.key(per, ['neck_01', 'Head'], f1)
    MO.idle(per, f0, f1, breath=1.4, sway=0.2)


def hold_back_tears(per, f0, f1, wipe=True, side='r'):
    """fighting tears: looks up and blinks fast, mouth pressed into a brave smile, a quick wipe under one eye"""
    PO.key(per, ['neck_01', 'Head'], f0)
    PO.setr(per, 'neck_01', x=-10, frame=f0 + 10); PO.setr(per, 'Head', x=-12, frame=f0 + 10)
    PO.key(per, ['neck_01', 'Head'], f0 + 34)
    PO.setr(per, 'neck_01', x=0, frame=f0 + 44); PO.setr(per, 'Head', x=0, frame=f0 + 44)
    expr(per, f0, eyes='teary', mouth='tense')
    for f in range(f0 + 8, min(f1, f0 + 34), 6):                     # fast blinks
        expr(per, f, eyes='blink'); expr(per, f + 2, eyes='teary')
    expr(per, f0 + 36, 'brave_smile')
    if wipe and f1 - f0 > 60:
        import handling as HA
        fw_ = f0 + 46
        bpy.context.scene.frame_set(fw_); bpy.context.view_layer.update()
        C, X, Y, Z, hr = HA._H(per)
        sx = 1 if side == 'l' else -1
        eye = C + Z * hr * 0.95 + X * sx * hr * 0.35 - Y * hr * 0.12
        bones = ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side]
        PO.key(per, bones, fw_ - 10)
        PO.hand_to(per, side, eye + Z * 0.05, frame=fw_); PO.curl(per, side, 0.6, frame=fw_)
        PO.hand_to(per, side, eye + Z * 0.05 + X * sx * 0.04, frame=fw_ + 6); PO.curl(per, side, 0.6, frame=fw_ + 6)
        PO.key(per, bones, fw_ + 8)
        MO.rest(per, fw_ + 20, ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side])


def sigh(per, f0, dur=30):
    """a visible sigh: breathe in (chest lifts, shoulders up, head up a touch), long breath out (shoulders drop lower
    than before, head dips), back to neutral"""
    B = ['spine_02', 'spine_03', 'clavicle_l', 'clavicle_r', 'neck_01']
    PO.key(per, B, f0)
    fi, fo = f0 + int(dur * 0.35), f0 + int(dur * 0.8)
    PO.setr(per, 'spine_02', x=-3, frame=fi); PO.setr(per, 'spine_03', x=-3, frame=fi); PO.setr(per, 'neck_01', x=-4, frame=fi)
    PO.setr(per, 'clavicle_l', z=6, frame=fi); PO.setr(per, 'clavicle_r', z=-6, frame=fi)
    PO.setr(per, 'spine_02', x=4, frame=fo); PO.setr(per, 'spine_03', x=4, frame=fo); PO.setr(per, 'neck_01', x=8, frame=fo)
    PO.setr(per, 'clavicle_l', z=-4, frame=fo); PO.setr(per, 'clavicle_r', z=4, frame=fo)
    PO.key(per, B, fo + 6)
    for b in B:
        PO.setr(per, b, x=0, z=0, frame=f0 + dur + 14)
    expr(per, f0, eyes='sad', mouth='soft'); expr(per, fo, eyes='blink'); expr(per, fo + 3, eyes='sad')


def nervous_fidget(per, f0, f1, seed=3):
    """hands together in front, fingers rubbing and twisting, weight shifting, quick glances to the side"""
    import random
    rnd = random.Random(seed)
    sc = bpy.context.scene; sc.frame_set(f0); bpy.context.view_layer.update()
    a = per.arm; R3 = a.matrix_world.to_3x3(); fw = (R3 @ Vector((0, -1, 0))).normalized(); lf = (R3 @ Vector((1, 0, 0))).normalized()
    pel = a.matrix_world @ PO.pb(per, 'spine_01').head
    c = pel + fw * 0.2 + Vector((0, 0, 0.05))
    PO.key(per, ARMS, f0)
    for k, f in enumerate(range(f0 + 8, f1 - 6, 4)):
        j = Vector((rnd.uniform(-0.015, 0.015), rnd.uniform(-0.01, 0.01), rnd.uniform(-0.01, 0.01)))
        for s, sx in (('l', 1), ('r', -1)):
            PO.hand_to(per, s, c + lf * sx * 0.035 + j * sx, frame=f); PO.curl(per, s, 0.35 + 0.25 * ((k + (s == 'l')) % 2), frame=f)
    PO.key(per, ARMS, f1 - 6)
    MO.rest(per, f1 + 8, ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r'])
    for f in range(f0 + 12, f1 - 10, 26):                              # glances
        g = rnd.choice((-1, 1)) * rnd.uniform(14, 24)
        PO.setr(per, 'Head', y=0, frame=f); PO.setr(per, 'Head', y=g, frame=f + 4); PO.setr(per, 'Head', y=g, frame=f + 10)
        PO.setr(per, 'Head', y=0, frame=f + 15)
    MO.idle(per, f0, f1, breath=1.3, sway=1.2)
    expr(per, f0, 'worried')


def laugh_together(a, b, f0, f1):
    """two people laugh at the same thing: they look at each other, shoulders bounce out of step, heads tip back,
    one hand goes to the chest"""
    sc = bpy.context.scene; sc.frame_set(f0); bpy.context.view_layer.update()
    ha = a.arm.matrix_world @ PO.pb(a, 'Head').head; hb = b.arm.matrix_world @ PO.pb(b, 'Head').head
    look_at(a, f0, hb, dur=8); look_at(b, f0 + 2, ha, dur=8)
    for per, ph in ((a, 0.0), (b, 1.3)):
        expr(per, f0 + 4, 'laugh'); expr(per, f1 - 10, 'grin')
        PO.key(per, ['spine_02', 'spine_03', 'clavicle_l', 'clavicle_r'], f0 + 6)
        for f in range(f0 + 8, f1 - 8, 3):
            u = math.sin((f - f0) * 0.75 + ph)
            PO.setr(per, 'spine_03', x=-4 - 3 * u, frame=f); PO.setr(per, 'spine_02', x=-2 * u, frame=f)
            PO.setr(per, 'clavicle_l', z=3 * max(0, u), frame=f); PO.setr(per, 'clavicle_r', z=-3 * max(0, u), frame=f)
        PO.key(per, ['spine_02', 'spine_03', 'clavicle_l', 'clavicle_r'], f1)
    sc.frame_set(f0 + 10); bpy.context.view_layer.update()
    ch = a.arm.matrix_world @ PO.pb(a, 'spine_03').head + (a.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))) * 0.14
    PO.key(a, ['clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r'], f0 + 6)
    for f in (f0 + 16, f1 - 14):
        PO.hand_to(a, 'r', ch, frame=f); PO.curl(a, 'r', 0.3, frame=f)
    MO.rest(a, f1, ['clavicle_r', 'upperarm_r', 'lowerarm_r'])


def wave_goodbye(per, f0, side='r', waves=2, dur=56, sad=True):
    """a slow, small goodbye wave (motions.wave stretched out), a sad smile"""
    MO.wave(per, f0, dur=dur, side=side, waves=waves)
    expr(per, f0, 'brave_smile' if sad else 'smile')


def look_at_camera(per, f0, cam='#cam', dur=10):
    """the last beat: turns the head to look straight into the camera (pass the camera position or '#cam')"""
    look_at(per, f0, Vector(cam), dur=dur, hold=200)


MOVES_ACTING = ['walk_to', 'look_back', 'wait_by_window', 'check_watch', 'fall_asleep_sitting', 'sleep_on_couch',
                'silent_cry', 'hold_back_tears', 'sigh', 'nervous_fidget', 'laugh_together', 'wave_goodbye',
                'look_at_camera']


def goodbye_at_door(leaver, stayer, f0, door, out, bag=None, hold=34):
    """a goodbye: hug, the leaver (picks up `bag` by its handle if given) walks to the doorway (`door` = '#door_1')
    and out (`out` = '#door_1.out'), glancing back once; the one who stays waves slowly and goes quiet.
    (Room doors are built fixed, so the door does not close yet.)"""
    import items as IT
    MO.hug(leaver, stayer, f0, dur=14, hold=hold)
    fa = f0 + 14 + hold + 14
    if bag is not None:
        IT.take(leaver, 'r', bag, fa, 'bag', dur=12); fa += 14
    d = Vector(door); o = Vector(out)
    fb = walk_to(leaver, fa, (d.x, d.y))
    MO.walk(leaver, fb + 1, fb + 1 + int((o - d).xy.length / 0.7 * MO.FPS + 12), [(d.x, d.y), (o.x, o.y)], arms=0.6)
    wave_goodbye(stayer, fa + 8, side='r', waves=2, dur=48)
    bpy.context.scene.frame_set(fa); bpy.context.view_layer.update()
    look_at(stayer, fa, d + Vector((0, 0, 1.4)), dur=12, hold=200)
    expr(stayer, fa + 60, 'sad')


MOVES_ACTING += ['goodbye_at_door']
