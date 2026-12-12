"""Kit audit generator (Dec 10, 2026, bug guard step 8). Writes kit/stories/audit/<room>_<group>/story.py + audit.json.

Every public move in kit/library/motions.py + handling.py is played in 5 main rooms (living, kitchen_day,
boy_bedroom, stairs, backyard). Moves that don't touch each other share a story: one actor per free spot, each
actor plays a chain of moves in its own frame WINDOWS. audit.json maps (person, frames) -> move, so
tools/audit/report.py can say which move a scan line belongs to.
Run with any Python 3 (Blender's own works):  python tools/audit/gen_audit.py
Spots come from tools/audit/free_spots.json (tools/audit/probe_rooms.py: floor cells with no furniture nearby).
ADD EVERY NEW MOVE to the tables below (SOLO / PAIR / PROP / SEAT / FLOOR / BED / MOVE_ / STAIR), else the audit
lists it under 'not covered'."""
import json, math, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'kit', 'stories', 'audit')
ROOMS = dict(living='day', kitchen_day='day', boy_bedroom='day', stairs='day', backyard='sun')
FREE = json.load(open(os.path.join(HERE, 'free_spots.json')))
# backyard: the probe reads grass blades as clutter; the open lawn is flat floor at z 0
FREE['backyard']['free'] = [[x / 10, y / 10, 0.8] for x in range(-25, 26) for y in range(-25, 31)
                            if not (0.2 < x / 10 < 2.0 and 0.3 < y / 10 < 2.8)]            # picnic table + benches

LOOK = dict(
    woman=dict(kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf')),
    man=dict(kind='man', hair='short', outfit='sweater', skin='tan', hair_col='brown',
             colors=dict(top='#3f6a8a', bottom='#4a4038')),
    kid=dict(kind='kid', hair='short', outfit='tshirt', skin='light', hair_col='brown',
             colors=dict(top='mustard', print='none', bottom='navy')),
    toddler=dict(kind='toddler', hair='curly', outfit='overalls', skin='tan', hair_col='dark_brown',
                 colors=dict(top='#e9c46a', bottom='#2f6b9a')),
    baby=dict(kind='baby', hair='baby', outfit='onesie', skin='light', hair_col='brown', colors=dict(top='#f2ead8')),
)

# ------------------------------------------------------------------ move tables
# solo standing chains: (move, frames in the window, args). '$F1' = window end - 12 (for moves with an f1);
# '$AHEAD' = a point 1.5 m ahead at eye height; '$YAWL' / '$YAW' = turn 90 deg left / back to the start yaw
SOLO_ADULT = [('act', 30, dict(name='smile')), ('idle', 50, dict(f1='$F1')), ('look_at', 34, dict(target_world='$SIDE', dur=10)),
              ('turn_to', 30, dict(yaw_deg='$YAWL')), ('turn_to', 30, dict(yaw_deg='$YAW')),
              ('talk', 50, dict(f1='$F1', seed=2)), ('talk_gestures', 60, dict(f1='$F1', seed=1)),
              ('reach_grab', 50, dict(side='r', target_world='$REACH', release=True)),
              ('lean_over', 60, dict()), ('kneel', 30, dict(down=True)), ('kneel', 30, dict(down=False)),
              ('wave', 60, dict()), ('point', 50, dict(target_world='$AHEAD')), ('shrug', 40, dict()),
              ('nod', 34, dict()), ('shake_head', 40, dict()), ('stretch_yawn', 60, dict()), ('peek', 50, dict()),
              ('facepalm', 60, dict()), ('think_scratch', 70, dict()), ('crouch', 50, dict()),
              ('turn_around', 30, dict()), ('turn_around', 30, dict())]
SOLO_KID = [('jump', 50, dict()), ('clap', 50, dict()), ('cheer', 60, dict()), ('dance', 80, dict(f1='$F1')),
            ('laugh_bounce', 70, dict(f1='$F1')), ('cry_shake', 70, dict(f1='$F1')), ('wave', 60, dict()),
            ('stretch_yawn', 60, dict())]

# pair / group moves: (move, kinds, layout, space, args, frames). layout: 'face' d = facing, d m apart;
# 'side' d = b on a's right; 'behind' d = a behind b, same way; 'front_away' d = b in front of a facing away;
# 'ring' = 3 in a circle. space = clearance (m) needed round each person.
PAIR = [
    ('hug', ('woman', 'man'), ('face', 0.42), 0.4, dict(dur=14, hold=30), 64),
    ('kneel_hug', ('man', 'kid'), ('face', 0.5), 0.4, dict(), 70),
    ('high_five', ('man', 'kid'), ('face', 0.75), 0.4, dict(), 44),
    ('hold_hands', ('woman', 'kid'), ('side', 0.5), 0.4, dict(f1='$F1'), 60),
    ('hand_on_shoulder', ('woman', 'kid'), ('side', 0.42), 0.4, dict(), 56),
    ('hug_from_behind', ('man', 'woman'), ('behind', 0.32), 0.4, dict(), 56),
    ('group_hug', ('woman', 'man', 'kid'), ('ring', 0.42), 0.4, dict(), 60),
    ('give_object', ('kid', 'woman'), ('face', 0.7), 0.4, dict(obj='@P:controller'), 60),
    ('pat_head', ('woman', 'kid'), ('face', 0.42), 0.4, dict(), 50),
    ('kiss_forehead', ('woman', 'kid'), ('face', 0.38), 0.4, dict(), 50),
    ('lean_on_shoulder', ('woman', 'man'), ('side', 0.52), 0.4, dict(), 70),        # Dec 11: 0.45 = hanging arms overlap
    ('show_phone', ('woman', 'man'), ('face', 0.8), 0.4, dict(phone='@P:phone'), 70),
    ('tickle', ('man', 'kid'), ('face', 0.42), 0.4, dict(f1='$F1'), 60),
    ('wipe_tears', ('woman', 'kid'), ('face', 0.5), 0.4, dict(), 50),
    ('hold_face', ('woman', 'kid'), ('face', 0.5), 0.4, dict(), 70),
    ('brush_hair', ('woman', 'kid'), ('behind', 0.4), 0.4, dict(f1='$F1', brush='@P3:hairbrush'), 80),
    ('tie_shoes', ('man', 'kid'), ('face', 0.58), 0.4, dict(f1='$F1'), 110),
    ('walk_hand_in_hand', ('woman', 'kid'), ('side', 0.5), 0.4, dict(f1='$F1', path='$PATH', side='r'), 90),
    # the kid is lifted / parented: one per pair, never chained
    ('carry_kid', ('man', 'kid'), ('face', 0.45), 0.5, dict(f1='$F1'), 60),
    ('rock_baby', ('woman', 'baby'), ('face', 0.4), 0.5, dict(f1='$F1'), 60),
    ('piggyback', ('man', 'kid'), ('behind_b', 0.4), 0.5, dict(f1='$F1'), 60),
    ('swing_round', ('man', 'kid'), ('face', 0.3), 0.5, dict(), 90),
    ('spin_kid', ('man', 'kid'), ('face', 0.3), 0.5, dict(), 90),
    ('carry_asleep_shoulder', ('man', 'kid'), ('face', 0.45), 0.5, dict(f1='$F1'), 60),
    ('shoulder_ride', ('man', 'kid'), ('behind_b', 0.5), 0.5, dict(f1='$F1', cheer=('$A+20', '$A+50')), 80),
    ('kid_on_shoulders', ('man', 'kid'), ('behind_b', 0.5), 0.5, dict(f1='$F1'), 60),
    ('carry_on_hip', ('woman', 'toddler'), ('face', 0.45), 0.5, dict(f1='$F1'), 60),
    ('lift_overhead', ('man', 'kid'), ('front_away', 0.36), 0.5, dict(), 90),
    ('burp_on_shoulder', ('woman', 'baby'), ('face', 0.4), 0.5, dict(f1='$F1'), 60),
    ('bottle_feed', ('woman', 'baby'), ('face', 0.4), 0.5, dict(f1='$F1', bottle='@P3:baby_bottle'), 60),
    ('pick_up_crying_kid', ('woman', 'toddler'), ('face', 0.38), 0.5, dict(), 90),
]
PAIR_PRE = dict(wipe_tears=[(-30, 0, 'kneel', dict(dur=24))], hold_face=[(-30, 0, 'kneel', dict(dur=24))],   # Dec 12: was dur=2 = a 2-frame drop (head pop)
                show_phone=[(-2, 0, 'hold_phone', dict(phone='@P:phone'))],
                pick_up_crying_kid=[(-4, 1, 'look_at', dict(target_world='^A', dur=1))])

# one prop per actor (props stay in the hand after the move, so these are never chained except the phone set)
PROP = [
    [('hold_phone', 20, dict(phone='@P:phone')), ('phone_scroll', 70, dict(f1='$F1', phone='@P:phone')),
     ('phone_type', 70, dict(f1='$F1', phone='@P:phone')), ('phone_photo', 70, dict(phone='@P:phone', at='$AHEAD')),
     ('phone_call', 110, dict(phone='@P:phone'))],
    [('throw_catch', 90, dict(ball='@P3:ball'))],
    [('brush_teeth', 80, dict(brush='@P3:toothbrush'))],
    [('take_photo', 70, dict(phone='@P:phone'))],
    [('hold_item', 40, dict(side='r', obj='@P3:apple'))],
    [('pick_up', 60, dict(side='r', obj='@P3:apple@TABLE', to_world='$LIFT'))],
    [('read_book', 80, dict(f1='$F1', book='@P3:book'))],
    [('eat_spoon', 100, dict(bowl='@P3:bowl', spoon='@P3:spoon'))],
]
# seated: sit at a room seat, then one prop move, then stand up. (move, frames, args); '$SEAT' = the seat point
SEAT = [
    [('sit_chair', 40, dict(seat_world='$SEAT', dur=18)), ('type_laptop', 80, dict(f1='$F1', laptop='@P3:laptop@DESK')),
     ('stand_up', 40, dict(stand_world='$STAND'))],
    [('sit_chair', 40, dict(seat_world='$SEAT', dur=18)), ('hold_controller', 60, dict(f1='$F1', ctrl='@P:controller'))],
    [('sit_chair', 40, dict(seat_world='$SEAT', dur=18)), ('hold_phone', 10, dict(phone='@P:phone')),
     ('phone_drop_to_lap', 40, dict(phone='@P:phone'))],
    [('sit_chair', 40, dict(seat_world='$SEAT', dur=18)), ('eat_drink', 90, dict(side='r', cup='@P:mug@CUP'))],
]
SEAT_PAIR = [('sit_on_lap', ('man', 'toddler'), dict(f1='$F1'), 60)]
FLOOR = [  # (actor kind, chain)
    ('woman', [('sit_floor', 50, dict(spot_world='$HERE', yaw='$YAW')), ('stand_up', 40, dict(stand_world='$HERE')),
               ('sit_cross_legged', 50, dict(spot_world='$HERE', yaw='$YAW')), ('stand_up', 40, dict(stand_world='$HERE')),
               ('lie_floor', 70, dict(spot_world='$HERE', yaw='$YAW'))]),
    ('kid', [('slip_fall', 70, dict())]),
    ('toddler', [('crawl', 80, dict(f1='$F1', path='$PATH'))]),
    ('kid', [('sit_floor', 50, dict(spot_world='$HERE', yaw='$YAW', style='legs'))]),
]
MOVE_ = [  # locomotion: one walker, there and back along a 1.6 m path
    ('man', [('walk', 60, dict(f1='$F1', path='$PATH')), ('run', 40, dict(f1='$F1', path='$BACK')),
             ('sneak', 80, dict(f1='$F1', path='$PATH'))]),
    ('woman', [('carry_box', 70, dict(f1='$F1', path='$PATH', box='@P3:box'))]),
    ('man', [('push_cart', 80, dict(f1='$F1', path='$PATH', cart='@P:shopping_cart@CART'))]),
    ('woman', [('open_door', 70, dict(hinge='@P:door@DOOR', through=0.3))]),
]
BED = [('lie_asleep', 'kid', 70), ('sleep_toss', 'kid', 90), ('tuck_blanket', 'woman', 60), ('read_bedtime_story', None, 80)]
NOT_COVERED = {'motions.phone_call': 'shadowed by handling.phone_call in story_run (handling first)',
               'motions.climb_couch': 'living room only (front of the sofa)', }

# room furniture used by SEAT / BED / STAIR / stir_pot (None = not in this room)
SEATS = dict(living=['seat_2', 'seat_3', 'seat_1'], kitchen_day=['seat_1', 'seat_2'], boy_bedroom=['seat_1', 'bed_1'],
             stairs=['step_2'], backyard=['seat_3', 'seat_4', 'seat_2'])
TABLE = dict(living='table', kitchen_day='table', boy_bedroom='table')       # cup / laptop go here (else on the lap)
COUNTER = dict(kitchen_day='top_1')


MAXA = 4                                                # actors per story (the people-vs-people scan grows with n^2)


def V(*a):
    return [round(x, 3) for x in a]


def fwd(yaw):
    r = math.radians(yaw); return (math.sin(r), -math.cos(r))


def right(yaw):                                         # the person's right hand side (yaw 0 faces -Y -> right is -X)
    r = math.radians(yaw); return (-math.cos(r), -math.sin(r))


def yaw_to(p, q):
    return math.degrees(math.atan2(q[0] - p[0], -(q[1] - p[1])))


class Room:
    def __init__(self, key):
        self.key = key; d = FREE[key]; self.A = d['anchors']
        self.cells = {(round(c[0] * 10), round(c[1] * 10)): c[2] for c in d['free']}
        self.cam = self.A['cam']['p']; self.cen = self.A['centre']['p']
        self.used = []                                   # (x, y, r) taken by other actors

    def clear(self, x, y):
        return self.cells.get((round(x * 10), round(y * 10)), 0.0)

    def ok(self, pts, space, sep=1.25):
        for x, y in pts:
            if self.clear(x, y) < space or y < self.cam[1] + 1.0:
                return False
            if any(math.hypot(x - u, y - v) < max(sep, r) for u, v, r in self.used):
                return False
        return True

    def place(self, layout, n, space, need_path=False):
        """find spots for n people in this layout -> [(x, y, yaw)], marks them used"""
        cells = sorted(self.cells, key=lambda c: math.hypot(c[0] / 10 - self.cen[0], c[1] / 10 - self.cen[1]))
        for c in cells:
            cx, cy = c[0] / 10, c[1] / 10
            base = yaw_to((cx, cy), self.cam[:2])
            for dy in (0, 45, -45, 90, -90, 135, -135, 180):
                pos = lay(layout, n, cx, cy, base + dy)
                pts = [(p[0], p[1]) for p in pos]
                if need_path:                            # 1.6 m straight path ahead (walk / crawl / cart)
                    f = fwd(base + dy); pts += [(cx + f[0] * k * 0.4, cy + f[1] * k * 0.4) for k in range(1, 5)]
                if self.ok(pts, space):
                    for x, y in pts:
                        self.used.append((x, y, 0.9))
                    return pos
        return None


def lay(layout, n, cx, cy, yaw):
    kind, d = layout if isinstance(layout, tuple) else (layout, 0)
    f, r = fwd(yaw), right(yaw)
    if kind == 'solo':
        return [(cx, cy, yaw)]
    if kind == 'face':                                   # a at -d/2, b at +d/2 along a's forward, facing each other
        return [(cx - f[0] * d / 2, cy - f[1] * d / 2, yaw), (cx + f[0] * d / 2, cy + f[1] * d / 2, yaw + 180)]
    if kind == 'side':
        return [(cx - r[0] * d / 2, cy - r[1] * d / 2, yaw), (cx + r[0] * d / 2, cy + r[1] * d / 2, yaw)]
    if kind == 'behind':                                 # a behind b, both facing yaw
        return [(cx - f[0] * d / 2, cy - f[1] * d / 2, yaw), (cx + f[0] * d / 2, cy + f[1] * d / 2, yaw)]
    if kind == 'behind_b':                               # b (kid) behind a (adult), same way
        return [(cx + f[0] * d / 2, cy + f[1] * d / 2, yaw), (cx - f[0] * d / 2, cy - f[1] * d / 2, yaw)]
    if kind == 'front_away':
        return [(cx - f[0] * d / 2, cy - f[1] * d / 2, yaw), (cx + f[0] * d / 2, cy + f[1] * d / 2, yaw)]
    if kind == 'ring':
        out = []
        for i in range(n):
            a = math.radians(yaw + 120 * i); p = (cx + math.sin(a) * d, cy - math.cos(a) * d)
            out.append((p[0], p[1], yaw_to(p, (cx, cy))))
        return out
    raise ValueError(kind)


class Story:
    def __init__(self, room, name):
        self.room, self.name = room, name
        self.cast, self.beats, self.props, self.win, self.extra = [], [], [], [], []
        self.n = 0; self.end = 1

    def person(self, kind, x, y, yaw):
        self.n += 1; pid = '%s%d' % (kind[0] if kind != 'toddler' else 't', self.n)
        c = dict(id=pid, **LOOK[kind]); c['at'] = V(x, y); c['yaw'] = round(yaw % 360 - (360 if yaw % 360 > 180 else 0), 1)
        self.cast.append(c); return pid

    def prop(self, spec, at, rot=0):
        mod, rest = spec[1:].split(':')
        fn = rest.split('@')[0]; nm = '%s_%d' % (fn, len(self.props) + 1)
        FN = dict(P=dict(controller='controller', phone='phone', mug='mug', shopping_cart='shopping_cart', door='door'),
                  P3={}).get(mod, {}).get(fn, fn)
        self.props.append(dict(fn='%s.%s' % (mod, FN), name=nm, at=V(*at), rot=round(rot, 1)))
        return nm


def fill(args, ctx):
    out = {}
    for k, v in args.items():
        if isinstance(v, str) and v.startswith('$'):
            v = ctx[v[1:]] if v[1:] in ctx else eval(v[1:].replace('A', str(ctx['A'])))
        elif isinstance(v, tuple):
            v = tuple(eval(x[1:].replace('A', str(ctx['A']))) if isinstance(x, str) and x.startswith('$') else x for x in v)
        out[k] = v
    return out


def chain(st, pid, x, y, yaw, seq, f=4, props_at=None, ctx_extra=None):
    """one actor plays seq in back-to-back windows; props are made once per spec and reused (the phone set)"""
    made = {}
    yaw_now = yaw
    for mv, w, args in seq:
        fx = fwd(yaw_now); rx = right(yaw_now)
        ctx = dict(A=f, F1=f + w - 12, YAW=round(yaw, 1), YAWL=round(yaw + 90, 1), HERE=V(x, y, 0),
                   AHEAD=V(x + fx[0] * 1.5, y + fx[1] * 1.5, 1.5), SIDE=V(x + rx[0] * 1.2, y + rx[1] * 1.2, 1.4),
                   REACH=V(x + fx[0] * 0.45 - rx[0] * -0.15, y + fx[1] * 0.45 - rx[1] * -0.15, 1.0),
                   PATH=[V(x, y), V(x + fx[0] * 1.6, y + fx[1] * 1.6)], BACK=[V(x, y), V(x - fx[0] * 1.6, y - fx[1] * 1.6)],   # Dec 12: from HERE back (it started 1.6 m ahead: a 1.6 m slide)
                   LIFT=V(x + fx[0] * 0.3, y + fx[1] * 0.3, 1.05))
        ctx.update(ctx_extra or {})
        a = {}
        for k, v in args.items():
            if isinstance(v, str) and v.startswith('@'):
                if v not in made:
                    tag = v.split('@')[2] if v.count('@') > 1 else None
                    at = (props_at or {}).get(tag) or (x + rx[0] * 0.5, y + rx[1] * 0.5, 0.0)   # on the floor, off to the right
                    made[v] = st.prop(v, at, rot=yaw_now if tag in ('CART', 'DOOR') else 0)
                    if tag == 'DOOR':
                        made[v] += '_hinge'
                v = '@' + made[v]
            a[k] = v
        a = fill(a, ctx)
        st.beats.append(dict(f=f, who=pid, do=mv, **a))
        st.win.append(dict(who=[pid], move=mv, f0=f, f1=f + w - 1))
        if mv == 'turn_to':
            yaw_now = a['yaw_deg']
        if mv == 'turn_around':
            yaw_now += 180
        if mv in ('walk', 'sneak', 'carry_box', 'push_cart', 'crawl'):
            x, y = ctx['PATH'][-1][0], ctx['PATH'][-1][1]
        if mv == 'run':
            x, y = ctx['BACK'][-1][0], ctx['BACK'][-1][1]
        f += w
    st.end = max(st.end, f)
    return f


def mod_of(mv):
    return 'handling' if mv in HANDLING else 'motions'


HANDLING = {'hold_phone', 'phone_scroll', 'phone_type', 'phone_photo', 'show_phone', 'phone_drop_to_lap', 'phone_call',
            'carry_on_hip', 'kid_on_shoulders', 'spin_kid', 'sit_on_lap', 'lift_overhead', 'burp_on_shoulder',
            'bottle_feed', 'pick_up_crying_kid', 'tickle', 'wipe_tears', 'hold_face', 'brush_hair', 'tie_shoes',
            'read_bedtime_story'}


def build_room(key):
    R = Room(key); stories = []
    A = R.A

    def new(name):
        st = Story(key, '%s_%s' % (key, name)); stories.append(st); return st

    def reset():
        R.used = []

    # 1 solo chains (adult + kid)
    reset(); st = new('solo')
    for kind, seq in (('woman', SOLO_ADULT), ('kid', SOLO_KID)):
        p = R.place('solo', 1, 0.45)
        if p:
            x, y, yw = p[0]; chain(st, st.person(kind, x, y, yw), x, y, yw, seq)
    # 2 pairs: as many per story as fit (needs space), each pair one move
    todo = list(PAIR); k = 0
    while todo:
        reset(); k += 1; st = new('pair%d' % k); placed = 0
        for item in list(todo):
            if placed >= MAXA:
                break
            mv, kinds, layout, space, args, w = item
            pos = R.place(layout, len(kinds), space, need_path=(mv == 'walk_hand_in_hand'))
            if not pos:
                continue
            todo.remove(item); placed += 1
            ids = [st.person(kd, x, y, yw) for kd, (x, y, yw) in zip(kinds, pos)]
            x0, y0, yw0 = pos[0]; f = 34 if mv in PAIR_PRE else 4
            fx = fwd(yw0)
            ctx = dict(A=f, F1=f + w - 12, PATH=[V(x0, y0), V(x0 + fx[0] * 1.6, y0 + fx[1] * 1.6)])
            a = {}; made = {}                            # props first, so the pre-beats use the SAME prop (was '@P:phone' -> crash)
            for kk, v in args.items():
                if isinstance(v, str) and v.startswith('@'):
                    rr = right(yw0); made[v] = '@' + st.prop(v, (x0 + rr[0] * 0.6, y0 + rr[1] * 0.6, 0.0)); v = made[v]
                a[kk] = v
            a = fill(a, ctx)
            for off, who, pm, pa in PAIR_PRE.get(mv, []):
                pa = {k: made.get(v, v) if isinstance(v, str) else v for k, v in pa.items()}
                if pa.get('target_world') == '^A':
                    pa['target_world'] = '^' + ids[0]
                st.beats.append(dict(f=f + off, who=ids[who], do=pm, **pa))
            if mv == 'group_hug':                        # takes a LIST of people: not callable from a beat
                st.extra.append("ctx['MO'].group_hug([ctx['cast'][i] for i in %r], %d)" % (ids, f))
            else:
                st.beats.append(dict(f=f, who=ids, do=mv, **a))
            st.win.append(dict(who=ids, move=mv, f0=f, f1=f + w - 1))
            st.end = max(st.end, f + w)
        if not placed:
            for item in todo:
                st.win.append(dict(who=[], move=item[0], f0=0, f1=0, na='no free floor for this layout'))
            break
    # 3 props: one actor each
    todo = list(PROP); k = 0
    while todo:
        reset(); k += 1; st = new('prop%d' % k); placed = 0
        for seq in list(todo):
            if placed >= MAXA:
                break
            if seq[0][0] == 'pick_up':
                p = R.place(('face', 0.55), 2, 0.45)        # actor + a side table 0.55 m in front
                if not p:
                    continue
                (x, y, yw), (tx, ty, _) = p
                st.props.append(dict(fn='P2.side_table2', name='audit_table%d' % k, at=V(tx, ty, 0), rot=0))
                pat = dict(TABLE=(tx, ty, 0.56))
            else:
                p = R.place('solo', 1, 0.4)
                if not p:
                    continue
                (x, y, yw), = p; pat = None
            todo.remove(seq); placed += 1
            chain(st, st.person('woman' if placed % 2 else 'man', x, y, yw), x, y, yw, seq, props_at=pat)
        if not placed:
            break
    # stir_pot at the counter (kitchen only)
    if key in COUNTER:
        c = A[COUNTER[key]]['p']; st = new('stir'); R.used = []
        x, y = c[0], c[1] - 0.55
        pid = st.person('woman', x, y, 180)
        pot = st.prop('@P2:pot2', (c[0], c[1] - 0.15, c[2])); sp = st.prop('@P3:wooden_spoon', (x, y, 0))
        st.beats.append(dict(f=4, who=pid, do='stir_pot', f1=90, pot='@' + pot, spoon='@' + sp))
        st.win.append(dict(who=[pid], move='stir_pot', f0=4, f1=100)); st.end = 104
    # 4 seats: one actor per seat per story
    seats = [s for s in SEATS[key] if s in A]
    todo = list(SEAT) + [('PAIR',) + x for x in SEAT_PAIR]; k = 0
    while todo:
        k += 1; st = new('seat%d' % k)
        for s in seats:
            if not todo:
                break
            item = todo.pop(0); sp = A[s]['p']; yw = A[s]['yaw']; fx = fwd(yw)
            stand = V(sp[0] + fx[0] * 0.45, sp[1] + fx[1] * 0.45, 0)
            if item[0] == 'PAIR':
                _, mv, kinds, args, w = item
                ad = st.person(kinds[0], sp[0], sp[1], yw); kd = st.person(kinds[1], stand[0] + fx[0] * 0.2, stand[1] + fx[1] * 0.2, yw + 180)
                st.beats.append(dict(f=-40, who=ad, do='sit_chair', seat_world='#' + s, dur=2))
                st.beats.append(dict(f=4, who=[ad, kd], do=mv, **fill(args, dict(A=4, F1=4 + w - 12))))
                st.win.append(dict(who=[ad, kd], move=mv, f0=4, f1=4 + w - 1)); st.end = max(st.end, 4 + w)
                continue
            pid = st.person('woman' if len(st.cast) % 2 == 0 else 'man', sp[0] + fx[0] * 0.35, sp[1] + fx[1] * 0.35, yw)
            if s == 'step_2':
                st.cast[-1]['at'] = V(sp[0], sp[1] - 0.9)          # in front of the bottom step
            tp = A.get(TABLE.get(key, ''), {}).get('p')
            near = tp and math.hypot(tp[0] - sp[0], tp[1] - sp[1]) < 1.0
            lap = (sp[0] + fx[0] * 0.3, sp[1] + fx[1] * 0.3, sp[2] + 0.2)
            spot = (sp[0] + (tp[0] - sp[0]) * 0.45, sp[1] + (tp[1] - sp[1]) * 0.45, tp[2]) if near else None
            if item[-1][0] == 'eat_drink' and not near:
                st.win.append(dict(who=[], move='eat_drink', f0=0, f1=0, na='no table by %s' % s))
                item = item[:-1]
            chain(st, pid, sp[0], sp[1], yw, item, props_at=dict(DESK=spot or lap, CUP=spot),
                  ctx_extra=dict(SEAT='#' + s, STAND=stand))
    # 5 floor + locomotion
    for grp, table in (('floor', FLOOR), ('move', MOVE_)):
        todo = list(table); k = 0
        while todo:
            reset(); k += 1; st = new('%s%d' % (grp, k)); placed = 0
            for kind, seq in list(todo):
                needs = seq[0][0] in ('walk', 'crawl', 'carry_box', 'push_cart', 'open_door')
                p = R.place('solo', 1, 0.5 if seq[0][0] in ('lie_floor', 'slip_fall', 'sit_floor') else 0.4, need_path=needs)
                if not p:
                    continue
                todo.remove((kind, seq)); placed += 1
                (x, y, yw), = p; fx = fwd(yw)
                pat = dict(CART=(x + fx[0] * 0.85, y + fx[1] * 0.85, 0), DOOR=(x + fx[0] * 0.75, y + fx[1] * 0.75, 0))
                if seq[0][0] == 'open_door':           # door frame across the path, hinge on the left
                    pat['DOOR'] = (x + fx[0] * 0.75, y + fx[1] * 0.75, 0)
                chain(st, st.person(kind, x, y, yw), x, y, yw, seq, props_at=pat)
            if not placed:
                for kind, seq in todo:
                    for mv, _, _ in seq:
                        st.win.append(dict(who=[], move=mv, f0=0, f1=0, na='no free floor'))
                break
    # 6 bed (bedroom only)
    if 'bed_1' in A:
        bed = (-1.27, 0.13, 0.52)                        # boy_bedroom mattress centre (x -1.77..-0.77), headboard +Y
        for mv, kind, w in BED:
            st = new('bed_' + mv)
            if mv == 'read_bedtime_story':
                dad = st.person('man', -0.55, 0.0, -90); kid = st.person('kid', bed[0], bed[1], 0)
                bk = st.prop('@P3:book', (-0.55, -0.4, 0))
                st.beats.append(dict(f=1, who=[dad, kid], do=mv, f1=w, book='@' + bk, bed_top=bed, kid_yaw=0,
                                     seat='#bed_1+0.12,-0.3,0', seat_yaw=120, turn_at=500))
                st.win.append(dict(who=[dad, kid], move=mv, f0=1, f1=w))
            elif mv == 'tuck_blanket':
                kid = st.person('kid', bed[0], bed[1], 0); pid = st.person('woman', -0.4, 0.13, -90)
                st.beats.append(dict(f=-20, who=kid, do='lie_asleep', f1=w + 10, bed_top_world=bed, yaw=0))
                st.beats.append(dict(f=4, who=pid, do=mv, blanket=None, bed_top_world=V(-0.95, 0.0, 0.6)))
                st.win.append(dict(who=[pid], move=mv, f0=4, f1=w))
            else:
                pid = st.person(kind, bed[0], bed[1], 0)
                st.beats.append(dict(f=1, who=pid, do=mv, f1=w, bed_top_world=bed, yaw=0))
                st.win.append(dict(who=[pid], move=mv, f0=1, f1=w))
            st.end = w + 4
    # 7 stairs (stairs room only): up and back down
    if 'step_1' in A:
        st = new('stair_climb')
        pid = st.person('man', -0.9, -2.15, 180)
        st.beats.append(dict(f=1, who=pid, do='stair_climb', f1=150, climb=(5, 4, 5), frames_per_step=22))
        st.win.append(dict(who=[pid], move='stair_climb', f0=1, f1=150)); st.end = 154
        kid = st.person('kid', 0.25, -1.4, 0)            # a kid doing a solo move right next to the newel / handrail
        chain(st, kid, 0.25, -1.4, 0, [('wave', 60, dict()), ('jump', 50, dict()), ('dance', 80, dict(f1='$F1'))])
    # sit_side_by_side: takes a LIST of people (extra hook), two seats side by side
    pair = dict(living=('seat_2', 'seat_3'), backyard=('seat_2', 'seat_1')).get(key)
    if pair:
        st = new('side_by_side'); ids = []
        for s in pair:
            sp = A[s]['p']; fx = fwd(A[s]['yaw'])
            ids.append(st.person('woman' if not ids else 'man', sp[0] + fx[0] * 0.4, sp[1] + fx[1] * 0.4, A[s]['yaw']))
        pts = [V(*A[s]['p']) for s in pair]
        st.extra.append("ctx['MO'].sit_side_by_side([ctx['cast'][i] for i in %r], 4, %r, yaw=%r)" % (ids, pts, A[pair[0]]['yaw']))
        st.win.append(dict(who=ids, move='sit_side_by_side', f0=4, f1=60))
        st.beats.append(dict(f=70, who=ids, do='lean_on_shoulder'))
        st.win.append(dict(who=ids, move='lean_on_shoulder (seated)', f0=70, f1=140)); st.end = 144
    # climb_couch (living only: in front of the sofa)
    if key == 'living':
        st = new('climb_couch'); fr = A['front_3']['p']
        pid = st.person('kid', fr[0] - 0.2, fr[1], 90)
        st.beats.append(dict(f=4, who=pid, do='climb_couch', seat_front_world=V(fr[0] + 0.3, fr[1], 0), yaw_couch=-90))
        st.win.append(dict(who=[pid], move='climb_couch', f0=4, f1=60)); st.end = 64
    return [s for s in stories if s.cast]


def write(st):
    d = os.path.join(OUT, st.name); os.makedirs(d, exist_ok=True)
    S = dict(frames=st.end + 8, samples=8, room=st.room, variant=ROOMS[st.room], props=st.props, cast=st.cast,
             beats=st.beats)
    txt = ('"""KIT AUDIT story (generated by tools/audit/gen_audit.py - do not edit, change the generator).\n'
           'Room %s; moves: %s."""\n' % (st.room, ', '.join(sorted(set(w['move'] for w in st.win)))))
    txt += 'STORY = ' + pretty(S) + '\n'
    if st.extra:
        txt += '\n\ndef extra(ctx):                        # moves that take a list of people (no beat can call them)\n'
        txt += ''.join('    %s\n' % x for x in st.extra)
    open(os.path.join(d, 'story.py'), 'w', encoding='utf-8').write(txt)
    json.dump(dict(room=st.room, windows=st.win), open(os.path.join(d, 'audit.json'), 'w'), indent=1)


def pretty(S):
    out = ['dict(']
    for k, v in S.items():
        if isinstance(v, list):
            out.append('    %s=[' % k)
            out += ['        %r,' % (x,) for x in v]
            out.append('    ],')
        else:
            out.append('    %s=%r,' % (k, v))
    out.append(')')
    return '\n'.join(out)


if __name__ == '__main__':
    import sys
    rooms = sys.argv[1:] or list(ROOMS)
    if os.path.isdir(OUT) and not sys.argv[1:]:
        shutil.rmtree(OUT)
    n = 0
    for r in rooms:
        for st in build_room(r):
            write(st); n += 1
            print('%-28s %2d people %4d frames  %s' % (st.name, len(st.cast), st.end + 8,
                                                       ' '.join(sorted(set(w['move'] for w in st.win)))))
    print(n, 'stories ->', OUT)
