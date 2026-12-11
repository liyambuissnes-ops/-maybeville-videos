"""scene_check: the bug guard scan (Dec 10). Text only, no render, ~0% usage.
    pops   : a joint jumps between frames (per-joint limits: a swinging foot is allowed more than a hand)
    people : a person's vertices (skin, hair, clothes, hands) inside another person
    room   : a person's vertices inside a room mesh (rail, balusters, steps, furniture, walls); feet ON a step are fine
    poses  : neck / head / spine / elbows / knees past pose.LIMITS (measured on the posed rig + what PO.setr had to clamp)
Every 'inside' is confirmed by rays: the point must be enclosed by the other mesh, so open shells and limbs that are
merely near each other no longer give the old 0.30 m false hits.
Use:  import scene_check as SCK; res = SCK.run(people, frames)   -> prints CLIP / ROOM / POSE / POP lines + one
      'SCAN pops=0 clips=0 room=0 poses=0' line, returns a dict with the counts.
story_run.py runs it with SCAN=1; tools/make_video.ps1 and join_shots.ps1 refuse to render when anything > 0."""
import math, os, re
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pose as PO

BONES = ('Head', 'neck_01', 'spine_03', 'spine_02', 'spine_01', 'pelvis', 'upperarm_l', 'upperarm_r', 'lowerarm_l',
         'lowerarm_r', 'hand_l', 'hand_r', 'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r')
NICE = {'Head': 'head', 'neck_01': 'neck', 'spine_03': 'chest', 'spine_02': 'belly', 'spine_01': 'waist',
        'pelvis': 'hips'}
DIRS = (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((0, 0, -1)))
# pop limits: second difference of a joint's position (m/frame^2). A normal stride's foot reads 0.13-0.165 at 24 fps.
POP = dict(foot=0.17, hand=0.035, lowerarm=0.035, Head=0.03, pelvis=0.03)
DEPTH = dict(people=0.04, head_people=0.015, hand_people=0.045, room=0.02, hand_room=0.035, seat_room=0.045, foot_room=0.016)   # how deep counts as 'inside' (m): hands press into skin, hips + thighs sink into a cushion
POSE_TOL = 2.0                                          # degrees past LIMITS before the measured check reports


def nice(bone):
    if bone in NICE:
        return NICE[bone]
    b, s = bone.rsplit('_', 1)
    return dict(upperarm='upper arm', lowerarm='forearm', hand='hand', thigh='thigh', calf='calf', foot='foot')[b] + ' ' + s


def person_objs(per):
    """every visible mesh that moves with this person (skin, head, hair, clothes, hands, shoes)"""
    out = []
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        p = ob; mine = False
        while p is not None:                             # stop at the FIRST rig up the chain: a carried kid's rig is
            if p.type == 'ARMATURE':                     # parented to the adult's, but her meshes are hers, not his
                mine = p == per.arm; break
            p = p.parent
        if not mine:
            mine = any(m.type == 'ARMATURE' and m.object == per.arm for m in ob.modifiers)
        if mine:
            out.append(ob)
    return out


def _held(ob, arms):
    """a prop held / attached by a person (constraint to their rig, or parented under such a prop)"""
    p = ob
    while p is not None:
        for c in getattr(p, 'constraints', ()):
            t = getattr(c, 'target', None)
            if t in arms and c.influence > 0.0 and not c.mute:
                return True
        if p.parent in arms:
            return True
        p = p.parent
    return False


def _moving(ob):
    p = ob
    while p is not None:
        if p.animation_data or len(p.constraints):
            return True
        p = p.parent
    return False


def _mesh(obs, dg):
    """world-space verts + BVH over several objects; owner[i] = object name of polygon i"""
    vs, polys, owner = [], [], []
    for ob in obs:
        ev = ob.evaluated_get(dg)
        try:
            me = ev.to_mesh()
        except RuntimeError:
            continue
        o = len(vs); mw = ev.matrix_world
        vs += [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            polys.append(tuple(i + o for i in p.vertices)); owner.append(ob.name)
        ev.to_mesh_clear()
    return vs, (BVHTree.FromPolygons(vs, polys) if polys else None), owner


def _inside(tree, v, depth, maxd=0.35):
    """v is inside the mesh: nearest face's normal points away AND every axis ray hits the mesh (enclosed)"""
    loc, nor, idx, dist = tree.find_nearest(v, maxd)
    if loc is None or dist <= depth or (v - loc).dot(nor) >= 0:
        return None
    for d in DIRS:
        if tree.ray_cast(v + d * 1e-4, d, 1.5)[0] is None:
            return None
    return idx, dist


def _part(per, v, cache):
    best = None
    for bn in BONES:
        h, t = cache[bn]; d = t - h
        u = max(0.0, min(1.0, (v - h).dot(d) / max(d.length_squared, 1e-9)))
        dd = (v - (h + d * u)).length
        if best is None or dd < best[0]:
            best = (dd, bn)
    return best[1]


def _bone_cache(per):
    M = per.arm.matrix_world
    return {bn: (M @ PO.pb(per, bn).head, M @ PO.pb(per, bn).tail) for bn in BONES if bn in per.arm.pose.bones}


def _spans(rows):
    """rows: (frame, key, depth) -> {key: [(f0, f1, deepest, n)]} grouping frames that follow each other"""
    by = {}
    for f, k, d in rows:
        by.setdefault(k, []).append((f, d))
    out = {}
    for k, fs in by.items():
        fs.sort(); sp = []
        for f, d in fs:
            if sp and f - sp[-1][1] <= SCAN_GAP:
                a, _, dm, n = sp[-1]; sp[-1] = (a, f, max(dm, d), n + 1)
            else:
                sp.append((f, f, d, 1))
        out[k] = sp
    return out


SCAN_GAP = 6


def pops(people, frames):
    J = ('hand_l', 'hand_r', 'lowerarm_l', 'lowerarm_r', 'Head', 'pelvis', 'foot_l', 'foot_r')
    sc = bpy.context.scene; P = {}
    jt = os.environ.get('JT')
    for f in frames:
        sc.frame_set(f); bpy.context.view_layer.update()
        for per in people:
            for j in J:
                P.setdefault((per.name, j), []).append((per.arm.matrix_world @ PO.pb(per, j).tail).copy())
    out = []
    for (nm, j), ps in P.items():
        lim = float(jt) if jt else POP.get(j.split('_')[0], POP.get(j, 0.03))
        for i in range(1, len(ps) - 1):
            jerk = (ps[i + 1] - 2 * ps[i] + ps[i - 1]).length
            if jerk > lim:
                out.append((jerk, frames[i], nm, j, lim))
    out.sort(reverse=True)
    return out


SOFT = ('grass_tufts',)     # Dec 11: not solid (grass blades): feet standing in grass are right, not a bug


def run(people, frames, step=None, room=True, quiet=False, ignore=()):
    """the full scan. frames = every frame (pops need neighbours); clips + poses are tested every `step` frames.
    ignore = room object name prefixes to skip (e.g. a blanket that is meant to cover someone)."""
    sc = bpy.context.scene; frames = list(frames)
    step = step or int(os.environ.get('CSTEP', '3'))
    arms = [p.arm for p in people]
    mine = {p.name: person_objs(p) for p in people}
    allmine = set(o.name for v in mine.values() for o in v)
    ign = tuple(ignore) + tuple(x for x in os.environ.get('SCAN_IGNORE', '').split(',') if x) + SOFT

    roomobs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.name not in allmine
               and not _held(o, arms) and not o.name.startswith(ign) and o.visible_get()]
    stat = [o for o in roomobs if not _moving(o)]; dyn = [o for o in roomobs if _moving(o)]
    sc.frame_set(frames[0]); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    _, stat_tree, stat_owner = _mesh(stat, dg) if room else (None, None, None)
    pp_rows, room_rows, pose_rows, head_rows = [], [], [], []
    tested = frames[::step]
    for f in tested:
        sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        data = {p.name: _mesh(mine[p.name], dg) for p in people}
        bc = {p.name: _bone_cache(p) for p in people}
        dyn_tree = _mesh(dyn, dg) if (room and dyn) else (None, None, None)
        for per in people:
            vs = data[per.name][0][::2]
            # person vs person
            for other in people:
                if other is per or data[other.name][1] is None:
                    continue
                tb = data[other.name][1]; worst = {}
                for v in vs:
                    bn = _part(per, v, bc[per.name])
                    r = _inside(tb, v, DEPTH['hand_people'] if bn.startswith('hand') else DEPTH['head_people'] if bn in ('Head', 'neck_01') else DEPTH['people'])
                    if r:
                        k = '%s %s inside %s %s' % (per.name, nice(bn), other.name, nice(_part(other, v, bc[other.name])))
                        worst[k] = max(worst.get(k, 0), r[1])
                pp_rows += [(f, k, d) for k, d in worst.items()]
            # person vs room
            if room:
                worst = {}
                for tree, owner in ((stat_tree, stat_owner), (dyn_tree[1], dyn_tree[2])):
                    if tree is None:
                        continue
                    for v in vs:
                        bn = _part(per, v, bc[per.name])
                        r = _inside(tree, v, DEPTH['foot_room'] if bn.startswith(('foot', 'calf')) else DEPTH['seat_room'] if bn.startswith(('pelvis', 'thigh', 'spine_01')) else DEPTH['hand_room'] if bn.startswith('hand') else DEPTH['room'])
                        if r:
                            k = '%s %s inside %s' % (per.name, nice(bn), owner[r[0]])
                            worst[k] = max(worst.get(k, 0), r[1])
                room_rows += [(f, k, d) for k, d in worst.items()]
            # measured pose
            pose_rows += [(f, '%s %s' % (per.name, re.sub(r' -?\d+$', '', w)), d) for w, d in pose_now(per)]
        # head gap: two heads closer than HEAD_GAP read as a face buried in a head (009 f41)
        for i, a in enumerate(people):
            for b in people[i + 1:]:
                g = head_gap(a, b, data, bc, sc)
                if g:
                    head_rows.append((f, '%s head touches %s head (gap %.3f m, keep %.3f)'
                                      % (g[1], g[2], g[0], HEAD_GAP), HEAD_GAP - g[0]))
    for nm, f, what, over in PO.CLAMPS:                  # what setr / limit_pass had to clamp (old scripts, wild moves)
        if over > 10.0 and f in range(frames[0], frames[-1] + 1) and nm in [p.name for p in people]:
            pose_rows.append((f, '%s %s (clamped)' % (nm, re.sub(r' -?\d+$', '', what)), over))
    pp = _spans(pp_rows + [(f, re.sub(r' \(gap.*', '', k), d) for f, k, d in head_rows]); rm = _spans(room_rows); ps = _spans(pose_rows)
    pk = pops(people, frames)
    if not quiet:
        cap = int(os.environ.get('SCAN_LINES', '25'))     # tools/kit_audit.ps1 sets 2000: every line, for the report
        for jerk, f, nm, j, lim in pk[:max(20, cap)]:
            print('POP f%d %s %s jerk %.3f (limit %.3f)' % (f, nm, j, jerk, lim))
        for tag, D, unit in (('CLIP', pp, 'm'), ('ROOM', rm, 'm'), ('POSE', ps, 'deg')):
            lines = sorted(((sp, k) for k, v in D.items() for sp in v), key=lambda x: ('head touches' not in x[1], -x[0][2]))   # head gaps first
            for (a, b, d, n), k in lines[:cap]:
                fr = 'f%d' % a if a == b else 'f%d-%d' % (a, b)
                if unit == 'm':
                    print('%s %s %s deepest %.3f m (%d checks)' % (tag, fr, k, d, n))
                else:
                    print('%s %s %s: %.0f deg over' % (tag, fr, k, d))
            if len(lines) > cap:
                print('%s ... %d more' % (tag, len(lines) - cap))
    res = dict(pops=len(pk), clips=sum(len(v) for v in pp.values()), room=sum(len(v) for v in rm.values()),
               poses=sum(len(v) for v in ps.values()))
    print('SCAN pops=%(pops)d clips=%(clips)d room=%(room)d poses=%(poses)d' % res)
    return res


def pose_now(per):
    """measured on the posed rig: [(what, degrees over)]"""
    L = PO.LIMITS; out = []
    b = per.arm.pose.bones
    M = b['neck_01'].matrix_basis.to_3x3() @ b['Head'].matrix_basis.to_3x3()
    e = [math.degrees(a) for a in M.to_euler('XYZ')]
    for v, lo, hi, nm in ((e[0], L['nod'][0], L['nod'][1], 'neck nod'), (e[1], -L['turn'], L['turn'], 'neck turn'),
                          (e[2], -PO.roll_max(per), PO.roll_max(per), 'neck roll')):
        over = max(lo - v, v - hi)
        if over > POSE_TOL:
            out.append(('%s %.0f' % (nm, v), over))
    sp = sum(math.degrees(b[s].matrix_basis.to_euler('XYZ').x) for s in PO.SPINE if s in b)
    over = max(L['spine'][0] - sp, sp - L['spine'][1])
    if over > POSE_TOL:
        out.append(('spine bend %.0f' % sp, over))
    for h in PO.HINGES:                                  # geometric: does the forearm / shin point to the BACK of the upper
        up_ = h.replace('lowerarm', 'upperarm').replace('calf', 'thigh')    # bone? (+X flex turns the child bone's Y
        if h in b and up_ in b:                                             #  toward the parent's +Z)
            d = b[h].matrix_basis.to_3x3() @ Vector((0, 1, 0))                # the bend in the joint's own frame
            ang = math.degrees(math.atan2(-d.z, d.y))
            if ang > -L['hinge_min'] + 8.0:
                out.append(('%s bends backwards %.0f' % (nice(h), ang), ang + L['hinge_min']))
    return out


HEAD_GAP = 0.015         # m: two heads closer than this read as one merged blob at 540x960 (009 f41: her cheek 2-13 mm
                         # from dad's head looked like her face buried in it). Cheek to cheek in a hug keeps 1.5 cm.


def head_gap(a, b, data, bc, sc):
    """(gap m, a, b) when a's head comes closer than HEAD_GAP to b's head (hair and ears count), else None"""
    ha = (bc[a.name]['Head'][0] + bc[a.name]['Head'][1]) * 0.5; hb = (bc[b.name]['Head'][0] + bc[b.name]['Head'][1]) * 0.5
    if (ha - hb).length > 0.6 or data[b.name][1] is None:
        return None
    tb = data[b.name][1]; gap = 9.0
    for v in data[a.name][0]:
        if (v - ha).length > 0.3:
            continue
        loc, nor, idx, d = tb.find_nearest(v, 0.2)
        if loc is not None and (loc - hb).length < 0.3:
            gap = min(gap, d)
    return (gap, a.name, b.name) if gap < HEAD_GAP else None
