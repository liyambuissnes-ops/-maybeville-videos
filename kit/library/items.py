"""Handling pack step 4, section A (Dec 10): holding + handling everyday things. Reached by stories through
handling.py (`from items import *`); props as `IT.<fn>`. Built on handling.grab/place/release (real grips: the hand
arrives exactly at the object's grip before it is taken, so nothing pops at the grab or the release).

core: take(per, side, obj, f0, style), carry(per, side, obj, f, O), put(per, side, obj, f, spot)
props: tablet3, remote3, letter3, pen3, broom3, watering_can3, keys3, suitcase3
moves: hand_over, hold_warm, blow_on_drink, carry_plate, set_plate_down, slide_plate, give_gift, read_letter,
       look_at_photo, tablet_hold, tablet_tap, point_remote, write_note, kid_draw, sweep, water_plant,
       put_keys_down, carry_suitcase, shoulder_bag
"""
import math
import bpy
from mathutils import Vector, Matrix
import geo as G
import mats as MT
import pose as PO
import motions as MO
from motions import ss, expr, look_at

S = MT.solid
MO.HOLD_STYLES.setdefault('pole', dict(map=('F', '-P', 'T'), free='Y', along='Z', at=0.72, grip='power', palm=True))  # broom, mop: high on the handle


def _H():
    import handling as HA
    return HA


def _axes(per):
    R3 = per.arm.matrix_world.to_3x3()
    fw = R3 @ Vector((0, -1, 0)); fw.z = 0; lf = R3 @ Vector((1, 0, 0)); lf.z = 0
    return fw.normalized(), lf.normalized(), Vector((0, 0, 1))


def _arm(side):
    return ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side, 'hand_' + side]


# ------------------------------------------------------------------------------------------------ core
def _sock_for(per, side, obj, O, style):
    """the hand_prop socket matrix that puts obj at world matrix O with grip style `style`"""
    L = MO._hold_matrix(per, side, obj, style)
    return O @ L.inverted(), L


def _put_sock(per, side, f, Sm, pole=None):
    HA = _H(); HA._reg(per)                                            # release() looks people up by name
    R = Sm.to_3x3().normalized(); sx = 1 if side == 'l' else -1
    HA._put(per, side, f, sock=Sm.translation, F=R.col[0] * sx, P=R.col[2], pole=pole if pole is not None else HA._pole(per, side))


def take(per, side, obj, f0, style='bottle', dur=14):
    """reach and take obj where it is: the hand arrives on its grip at f0+dur, then it is held. Returns L."""
    HA = _H(); sc = bpy.context.scene
    PO.key(per, _arm(side), f0)
    fa = f0 + dur
    sc.frame_set(fa); bpy.context.view_layer.update()
    Sm, _ = _sock_for(per, side, obj, obj.matrix_world.copy(), style)
    _put_sock(per, side, fa, Sm)
    return HA.grab(per, side, obj, fa, style)


def carry(per, side, obj, f, O, style=None):
    """key the hand so the held obj sits at world matrix O at frame f"""
    HA = _H(); h = HA._HELD[obj.name]
    Sm, _ = _sock_for(per, side, obj, O, style or h['style'])
    _put_sock(per, side, f, Sm)


def upright_at(obj, p, yaw=None):
    """world matrix: obj standing upright with its root at p (yaw = keep the current heading)"""
    bpy.context.view_layer.update()
    if yaw is None:
        yaw = obj.matrix_world.to_euler().z
    return Matrix.Translation(Vector(p)) @ Matrix.Rotation(yaw, 4, 'Z')


def put(per, side, obj, f, spot, yaw=None, back=14):
    """set the held obj down upright with its root on `spot` at f, let go, arm goes back to its earlier pose"""
    HA = _H(); h = HA._HELD.get(obj.name); sc = bpy.context.scene
    sc.frame_set(f); bpy.context.view_layer.update()
    sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
    far = (Vector(spot) - sh).length
    lean = max(0.0, min(58.0, (far - 0.45) * 90.0))                    # low / far spot: bend at the waist to reach it
    O = upright_at(obj, spot, yaw); keyed = False
    for _ in range(6):                    # Dec 10: the first guess left the keys 27 cm over a bench: bend more until it lands
        if lean > 1.0:
            if not keyed:
                PO.key(per, ['spine_01', 'spine_02'], f - 12); keyed = True
            PO.setr(per, 'spine_01', x=lean, frame=f); PO.setr(per, 'spine_02', x=lean * 0.5, frame=f)
            PO.setr(per, 'spine_01', x=lean, frame=f + 2); PO.setr(per, 'spine_02', x=lean * 0.5, frame=f + 2)
            PO.setr(per, 'spine_01', x=0, frame=f + back + 4); PO.setr(per, 'spine_02', x=0, frame=f + back + 4)
            sc.frame_set(f); bpy.context.view_layer.update()
        carry(per, side, obj, f, O)
        sc.frame_set(f); bpy.context.view_layer.update()
        err = (obj.matrix_world.translation - O.translation).length
        if err < 0.025 or lean >= 78.0:
            break
        lean = min(78.0, lean + max(6.0, err * 110.0))
    HA.release(obj, f + 1)
    if h:
        HA._put_back(per, h['rest'], f + back)


def _front(per, d=0.3, drop=0.25, side=0.0):
    """a point in front of the chest"""
    fw, lf, up = _axes(per); bpy.context.view_layer.update()
    c = per.arm.matrix_world @ PO.pb(per, 'spine_03').head
    return c + fw * d - up * drop + lf * side


# ------------------------------------------------------------------------------------------------ props
def _r(name, loc, rot, coll):
    return G.root(name, loc, rot, coll)


def tablet3(name='tablet', loc=(0, 0, 0), rot=0, coll=None, col='#3a3d42', w=0.17, h=0.24):
    """tablet lying flat (screen up = +Z), root at the bottom centre; part 'screen' takes screens.screen_on(...)"""
    R = _r(name, loc, rot, coll)
    G.box(R, 'body', (w, h, 0.008), MT.matte(col, 0.6, 0.02), (0, 0, 0.004), bevel=0.006)
    G.plane(R, 'screen', w - 0.016, h - 0.02, MT.emission('#2a3a4a', 0.6), (0, 0, 0.0085))
    return R


def remote3(name='remote', loc=(0, 0, 0), rot=0, coll=None, col='#2b2a29'):
    """TV remote lying flat, long axis +Y (the end that points at the TV), buttons up"""
    R = _r(name, loc, rot, coll)
    G.box(R, 'body', (0.045, 0.17, 0.018), S(col, 0.75), (0, 0, 0.009), bevel=0.006)
    G.cyl(R, 'power', 0.006, 0.004, S('#c4322a', 0.7), (0, 0.065, 0.019), seg=10)
    for i in range(3):
        for j in range(3):
            G.box(R, 'button', (0.008, 0.008, 0.004), S('#8a8f95', 0.8), (-0.012 + i * 0.012, 0.02 - j * 0.014, 0.019))
    return R


def letter3(name='letter', loc=(0, 0, 0), rot=0, coll=None, col='#fbf8f1', lines=8):
    """a folded letter (half sheet up, bottom half hinged on its top edge: pivot `<name>_flap`, rotate X to unfold
    0 = open flat sheet, pi = folded). Root at the bottom-centre of the open sheet; faces +Z."""
    R = _r(name, loc, rot, coll); pm = MT.matte(col, 0.85, 0.02); ink = S('#3a4a6a', 0.9)
    w, h = 0.18, 0.24
    G.box(R, 'sheet_top', (w, h / 2, 0.002), pm, (0, h * 0.75, 0.001))
    for i in range(lines // 2):
        G.box(R, 'ink', (w * 0.7, 0.003, 0.0006), ink, (-0.01, h * 0.95 - i * 0.022, 0.0023))
    E = bpy.data.objects.new(name + '_flap', None); bpy.context.scene.collection.objects.link(E); E.parent = R
    E.location = (0, h / 2, 0)
    G.box(E, 'sheet_bottom', (w, h / 2, 0.002), pm, (0, -h / 4, 0.001))
    for i in range(lines // 2):
        G.box(E, 'ink', (w * 0.7, 0.003, 0.0006), ink, (-0.01, -0.02 - i * 0.022, 0.0023))
    return R


def pen3(name='pen', loc=(0, 0, 0), rot=0, coll=None, col='#2f6b9a', crayon=False):
    """pen (or a fat crayon) lying along +Z from the root (tip at the root end), for the 'stir' grip"""
    R = _r(name, loc, rot, coll)
    r = 0.007 if not crayon else 0.01
    G.cyl(R, 'barrel', r, 0.13, S(col, 0.7), (0, 0, 0.075), seg=10)
    G.cyl(R, 'tip', r, 0.012, S('#2b2a29' if not crayon else col, 0.7), (0, 0, 0.005), r2=0.0015, seg=10)
    return R


def broom3(name='broom', loc=(0, 0, 0), rot=0, coll=None, col='#c4532f'):
    """broom standing up: root on the floor at the bristles, handle up +Z (1.25 m)"""
    R = _r(name, loc, rot, coll)
    G.cyl(R, 'handle', 0.013, 1.1, MT.matte('#b98552', 0.8, 0.04), (0, 0, 0.7), seg=12)
    G.box(R, 'head', (0.3, 0.05, 0.06), S(col, 0.75), (0, 0, 0.16), bevel=0.01)
    G.box(R, 'bristles', (0.32, 0.06, 0.14), S('#d9b86a', 0.9), (0, 0, 0.07), bevel=0.01)
    return R


def watering_can3(name='can', loc=(0, 0, 0), rot=0, coll=None, col='#7a9a6a'):
    """watering can on its base, spout toward +X (marker `<name>_spout`), top handle along X"""
    R = _r(name, loc, rot, coll); m = MT.matte(col, 0.75, 0.03)
    G.cyl(R, 'body', 0.09, 0.2, m, (0, 0, 0.1), seg=20)
    G.rod(R, Vector((0.06, 0, 0.06)), Vector((0.26, 0, 0.24)), 0.014, m, 'spout')
    G.cyl(R, 'rose', 0.03, 0.02, m, (0.27, 0, 0.25), rot=(0, math.radians(55), 0), seg=14)
    G.torus(R, 'handle', 0.09, 0.012, m, (-0.02, 0, 0.24), rot=(math.radians(90), 0, 0), seg=20, arc=math.pi)
    E = bpy.data.objects.new(name + '_spout', None); bpy.context.scene.collection.objects.link(E); E.parent = R; E.location = (0.28, 0, 0.25)
    return R


def keys3(name='keys', loc=(0, 0, 0), rot=0, coll=None):
    """a ring with two keys + a small tag, lying flat; long axis +Y (key tips)"""
    R = _r(name, loc, rot, coll); met = MT.matte('#c9b27a', 0.7, 0.02)
    G.torus(R, 'ring', 0.016, 0.0025, met, (0, 0, 0.003), seg=16)
    for dx, L in ((-0.006, 0.055), (0.008, 0.048)):
        G.box(R, 'key', (0.012, L, 0.003), met, (dx, 0.016 + L / 2, 0.003), bevel=0.001)
    G.box(R, 'tag', (0.02, 0.03, 0.004), S('#c4322a', 0.8), (-0.02, -0.02, 0.003), bevel=0.002)
    return R


def suitcase3(name='suitcase', loc=(0, 0, 0), rot=0, coll=None, col='#2f6b9a'):
    """small suitcase standing up, top handle (style 'bag' grabs the top)"""
    R = _r(name, loc, rot, coll); m = MT.matte(col, 0.78, 0.03)
    G.box(R, 'case', (0.42, 0.2, 0.55), m, (0, 0, 0.3), bevel=0.03)
    G.box(R, 'trim', (0.43, 0.21, 0.03), S('#2b2a29', 0.8), (0, 0, 0.3))
    G.torus(R, 'handle', 0.05, 0.01, S('#2b2a29', 0.8), (0, 0, 0.58), rot=(math.radians(90), 0, 0), seg=16, arc=math.pi)
    for sx in (-0.16, 0.16):
        G.cyl(R, 'wheel', 0.025, 0.02, S('#1d1c1b', 0.85), (sx, 0.08, 0.025), rot=(0, math.radians(90), 0), seg=12)
    return R


# ------------------------------------------------------------------------------------------------ moves
def hand_over(giver, taker, obj, f0, gside='r', tside='r', style='flat', dur=16):
    """the giver (already holding obj, or it gets picked up) holds it out between them, the taker reaches, takes it
    (real grip), the giver lets go and drops the arm; both look at it"""
    HA = _H(); sc = bpy.context.scene
    if obj.name not in HA._HELD:
        take(giver, gside, obj, f0 - 16, style)
    sc.frame_set(f0); bpy.context.view_layer.update()
    a = giver.arm.matrix_world @ PO.pb(giver, 'spine_03').head; b = taker.arm.matrix_world @ PO.pb(taker, 'spine_03').head
    mid = a.lerp(b, 0.5); mid.z = min(a.z, b.z) - 0.12
    d = (b - a); d.z = 0; d.normalize()
    O = upright_at(obj, mid, math.atan2(d.y, d.x))
    PO.key(giver, _arm(gside), f0)
    carry(giver, gside, obj, f0 + dur, O)
    carry(giver, gside, obj, f0 + dur + 14, O)
    take(taker, tside, obj, f0 + dur, style, dur=14)
    PO.key(taker, _arm(tside), f0 + dur + 14)
    MO.rest(giver, f0 + dur + 30, ['clavicle_' + gside, 'upperarm_' + gside, 'lowerarm_' + gside])
    look_at(giver, f0, mid, dur=8); look_at(taker, f0 + 4, mid, dur=8)
    expr(taker, f0 + dur + 14, 'smile'); expr(giver, f0, 'soft')


def hold_warm(per, f0, f1, mug, side='r', take_it=True):
    """both hands wrapped round a warm mug held in front of the chest (seated or standing), small sips of warmth;
    take_it: picks it up from where it is first"""
    HA = _H(); sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    if take_it:
        take(per, side, mug, f0, 'upright')
    fa = f0 + 30
    sc.frame_set(fa); bpy.context.view_layer.update()
    spot = _front(per, 0.24, 0.2)
    carry(per, side, mug, fa, upright_at(mug, spot))
    carry(per, side, mug, f1, upright_at(mug, spot + Vector((0, 0, 0.01))))
    fw, lf, up = _axes(per); so = lf if o == 'l' else -lf
    PO.key(per, _arm(o), fa - 12)
    for f in (fa, f1):
        sc.frame_set(f); bpy.context.view_layer.update()
        c = mug.matrix_world.translation + up * 0.06
        PO.hand_to(per, o, c + so * 0.075, frame=f)                       # palm on the far side of the mug
        PO.palm_to(per, o, -so, frame=f); PO.curl(per, o, 0.55, frame=f)
    look_at(per, fa - 6, spot, dur=8, hold=f1 - fa)
    expr(per, fa, 'soft')


def blow_on_drink(per, f0, mug, side='r', puffs=3):
    """the held drink comes up under the chin, head bends a little, lips round, three soft puffs"""
    HA = _H(); sc = bpy.context.scene
    sc.frame_set(f0); bpy.context.view_layer.update()
    C, X, Y, Z, hr = HA._H(per)
    mouth = C + Z * hr * 0.95 - Y * hr * 0.45
    spot = mouth + Z * 0.08 - Y * 0.16
    carry(per, side, mug, f0, mug.matrix_world.copy())
    carry(per, side, mug, f0 + 14, upright_at(mug, spot))
    for k in range(puffs):
        f = f0 + 18 + k * 10
        expr(per, f, eyes='open', mouth='whistle'); expr(per, f + 6, mouth='soft')
    carry(per, side, mug, f0 + 18 + puffs * 10, upright_at(mug, spot))
    PO.key(per, ['neck_01', 'Head'], f0); PO.setr(per, 'neck_01', x=8, frame=f0 + 14); PO.setr(per, 'Head', x=6, frame=f0 + 14)
    PO.key(per, ['neck_01', 'Head'], f0 + 18 + puffs * 10); PO.setr(per, 'neck_01', x=0, frame=f0 + 30 + puffs * 10); PO.setr(per, 'Head', x=0, frame=f0 + 30 + puffs * 10)


def carry_plate(per, f0, f1, plate, path, side='r'):
    """picks the plate up (flat on the palm, the other hand steadies the rim) and walks it along `path`"""
    HA = _H(); sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    take(per, side, plate, f0, 'flat')
    fw0 = f0 + 18
    MO.walk(per, fw0, f1, path, arms=0.0)
    for f in range(f0 + 14, f1 + 9):
        sc.frame_set(f); bpy.context.view_layer.update()
        if f >= fw0:
            carry(per, side, plate, f, upright_at(plate, _front(per, 0.3, 0.3)))
            fw, lf, up = _axes(per); so = lf if o == 'l' else -lf
            rim = plate.matrix_world.translation + so * 0.12 + up * 0.02
            PO.hand_to(per, o, rim, frame=f); PO.curl(per, o, 0.4, frame=f)
    expr(per, f0, 'soft')


def set_plate_down(per, f0, plate, spot, side='r', dur=16):
    """sets the held plate down flat on `spot` (a table point), lets go"""
    sc = bpy.context.scene
    sc.frame_set(f0); bpy.context.view_layer.update()
    carry(per, side, plate, f0, plate.matrix_world.copy())
    put(per, side, plate, f0 + dur, spot)
    MO.rest(per, f0 + dur + 14, ['clavicle_l', 'upperarm_l', 'lowerarm_l'] if side == 'r' else ['clavicle_r', 'upperarm_r', 'lowerarm_r'])
    look_at(per, f0, Vector(spot), dur=8)


def slide_plate(per, f0, plate, to, side='r', dur=24):
    """fingertips on the rim, the plate slides across the table to `to` (someone's place), the hand lets go"""
    sc = bpy.context.scene
    sc.frame_set(f0); bpy.context.view_layer.update()
    p0 = plate.location.copy(); p1 = Vector((to[0], to[1], p0.z))
    d = (p1 - p0); d.z = 0; d.normalize()
    PO.key(per, _arm(side), f0)
    fa = f0 + 10
    fr_ = fa + int(dur * 0.5)                                          # pushes for the first half, then lets it glide
    for f in range(fa, fa + dur + 1, 2):
        u = ss(fa, fa + dur, f)
        plate.location = p0.lerp(p1, u); plate.keyframe_insert('location', frame=f)
        if f <= fr_:
            sc.frame_set(f); bpy.context.view_layer.update()
            rim = plate.matrix_world.translation - d * 0.12 + Vector((0, 0, 0.03))
            PO.hand_to(per, side, rim, frame=f); PO.curl(per, side, 0.2, frame=f)
    plate.location = p0; plate.keyframe_insert('location', frame=fa - 1)
    MO.rest(per, fr_ + 16, ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side])
    look_at(per, f0, p1, dur=8)


def give_gift(giver, taker, gift, f0, dur=18):
    """holds the gift out with both hands, the taker takes it with both hands (hand_over + a second hand each)"""
    HA = _H()
    hand_over(giver, taker, gift, f0, gside='r', tside='r', style='flat', dur=dur)
    for per, f, f_end in ((giver, f0, f0 + dur + 14), (taker, f0 + dur, f0 + dur + 50)):
        PO.key(per, _arm('l'), f)
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        h0 = per.arm.matrix_world @ PO.pb(per, 'hand_l').head
        for ff in range(f + 2, f_end, 2):                              # the second hand eases in over ~12 frames
            bpy.context.scene.frame_set(ff); bpy.context.view_layer.update()
            fw, lf, up = _axes(per)
            side_pt = gift.matrix_world.translation + lf * 0.12 + up * 0.06
            w = ss(f, f + 12, ff)
            PO.hand_to(per, 'l', h0.lerp(side_pt, w), frame=ff); PO.palm_to(per, 'l', -lf, frame=ff, amount=w); PO.curl(per, 'l', 0.3 * w, frame=ff)
    MO.rest(giver, f0 + dur + 30, ['clavicle_l', 'upperarm_l', 'lowerarm_l'])
    expr(taker, f0 + dur + 12, 'joy')


def _read_hold(per, f0, f1, obj, side, style='flat', d=0.3, drop=0.17, other=True):
    """hold obj at the reading spot from f0 to f1 (other hand on the far edge), looking at it"""
    HA = _H(); sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    for f in (f0, f1):
        sc.frame_set(f); bpy.context.view_layer.update()
        fw, lf, up = _axes(per)
        C = HA._H(per)[0]
        p = C + fw * d - up * drop
        O = Matrix.Translation(p) @ Matrix.Rotation(math.atan2(fw.y, fw.x) + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(65), 4, 'X')
        carry(per, side, obj, f, O)
        if other:
            so = lf if o == 'l' else -lf
            PO.hand_to(per, o, p + so * 0.09 + up * 0.02, frame=f); PO.curl(per, o, 0.45, frame=f)
    look_at(per, f0 - 4, (HA._H(per)[0] + _axes(per)[0] * 0.3 - Vector((0, 0, 0.17))), dur=8, hold=f1 - f0)


def read_letter(per, f0, f1, letter, side='r'):
    """picks the folded letter up, unfolds it, reads (eyes move along the lines), lowers it"""
    HA = _H()
    held = letter.name in HA._HELD
    if not held:
        take(per, side, letter, f0, 'flat')
    fa = f0 + (8 if held else 22)
    PO.key(per, _arm('l' if side == 'r' else 'r'), fa - 8)
    _read_hold(per, fa, f1 - 10, letter, side)
    flap = bpy.data.objects.get(letter.name + '_flap')
    if flap is not None:
        flap.rotation_euler.x = math.pi; flap.keyframe_insert('rotation_euler', frame=fa)
        flap.rotation_euler.x = 0.0; flap.keyframe_insert('rotation_euler', frame=fa + 12)
        flap.rotation_euler.x = math.pi; flap.keyframe_insert('rotation_euler', frame=f0 - 1)
    for k, f in enumerate(range(fa + 14, f1 - 14, 12)):
        MO.gaze(per, f, -6 if k % 2 == 0 else 6, -4 - k)
    MO.rest(per, f1 + 6, ['clavicle_l', 'upperarm_l', 'lowerarm_l'] if side == 'r' else ['clavicle_r', 'upperarm_r', 'lowerarm_r'])
    expr(per, fa + 14, 'soft')


def look_at_photo(per, f0, f1, photo, side='r', mood='teary'):
    """holds a photo (screens.polaroid / framed_photo) close, looks at it, a thumb brushes the edge, the face softens"""
    held = photo.name in _H()._HELD
    if not held:
        take(per, side, photo, f0, 'flat')
    fa = f0 + (8 if held else 22)
    _read_hold(per, fa, f1, photo, side, d=0.27, drop=0.15, other=False)
    for k, f in enumerate(range(fa + 10, f1 - 6, 14)):
        PO.setr(per, 'thumb_01_' + side, x=10 + 18 * (k % 2), frame=f)
    expr(per, fa + 6, 'soft'); expr(per, fa + (f1 - fa) // 2, mood)


def tablet_hold(per, f0, f1, tablet, side='r', take_it=False):
    """the tablet held up in both hands at reading distance, eyes on the screen (screens.screen_on for content)"""
    HA = _H(); o = 'l' if side == 'r' else 'r'
    if take_it:
        take(per, side, tablet, f0 - 18, 'flat')
    else:
        HA.grab(per, side, tablet, f0, 'flat')
    _read_hold(per, f0, f1, tablet, side, d=0.3, drop=0.2, other=True)
    expr(per, f0, 'soft')


def tablet_tap(per, f0, f1, tablet, every=12):
    """holding the tablet in the left hand, the right index finger taps the screen"""
    HA = _H(); sc = bpy.context.scene
    HA.grab(per, 'l', tablet, f0, 'flat')
    _read_hold(per, f0, f1, tablet, 'l', d=0.3, drop=0.22, other=False)
    PO.key(per, _arm('r'), f0)
    for k, f in enumerate(range(f0 + 8, f1 - 6, every)):
        sc.frame_set(f); bpy.context.view_layer.update()
        M = tablet.matrix_world; n = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
        pt = M @ Vector((0.03 * ((k % 3) - 1), 0.12 + 0.03 * (k % 2), 0.01))
        PO.hand_to(per, 'r', pt + n * 0.11, frame=f); PO.hand_to(per, 'r', pt + n * 0.075, frame=f + 4)
        PO.hand_to(per, 'r', pt + n * 0.11, frame=f + 7)
        for ff in (f, f + 4, f + 7):
            for fi in ('middle', 'ring', 'pinky'):
                PO.setr(per, fi + '_01_r', x=70, frame=ff)
            PO.setr(per, 'index_01_r', x=5, frame=ff)
    expr(per, f0, 'soft')


def point_remote(per, f0, remote, at, side='r', presses=2, take_it=False):
    """aims the remote at `at` (the TV): the arm comes up and points, the thumb presses, the arm lowers"""
    HA = _H(); sc = bpy.context.scene
    if take_it:
        take(per, side, remote, f0 - 16, 'phone')
    else:
        HA.grab(per, side, remote, f0, 'phone')
    sc.frame_set(f0); bpy.context.view_layer.update()
    sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
    d = (Vector(at) - sh).normalized()
    PO.key(per, _arm(side), f0)
    fa, fb = f0 + 12, f0 + 12 + presses * 10 + 6
    for f in (fa, fb):
        PO.hand_to(per, side, sh + d * 0.42 - Vector((0, 0, 0.1)), frame=f); PO.curl(per, side, 0.7, frame=f)
    for k in range(presses):
        f = fa + 4 + k * 10
        PO.setr(per, 'thumb_01_' + side, x=10, frame=f); PO.setr(per, 'thumb_01_' + side, x=40, frame=f + 3)
        PO.setr(per, 'thumb_01_' + side, x=10, frame=f + 6)
    PO.key(per, _arm(side), fb + 2)
    MO.rest(per, fb + 16, ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side])
    look_at(per, f0, Vector(at), dur=8, hold=fb - f0)


def write_note(per, f0, f1, pen, paper, side='r', kid=False):
    """seated at a table: takes the pen, writes small lines on the paper (the tip moves along rows), the other hand
    holds the paper flat, head bent over it. kid=True: bigger loopy scribbles (kid_draw)"""
    HA = _H(); sc = bpy.context.scene; o = 'l' if side == 'r' else 'r'
    take(per, side, pen, f0, 'stir', dur=12)
    sc.frame_set(f0 + 12); bpy.context.view_layer.update()
    P = paper.matrix_world.translation; fw, lf, up = _axes(per)
    rows = 3 if not kid else 2; amp = 0.012 if not kid else 0.035
    fa = f0 + 22
    k = 0
    for f in range(fa, f1 - 10, 2):
        t = (f - fa) / max(1, (f1 - 10 - fa)); row = min(rows - 1, int(t * rows)); u = (t * rows) % 1.0
        x = (-0.06 + 0.12 * u) if not kid else 0.07 * math.cos(9 * t * math.pi)
        y = 0.04 - row * 0.03 if not kid else 0.05 * math.sin(7 * t * math.pi)
        wig = amp * math.sin(f * (2.1 if not kid else 0.9))
        tip = P + (-lf) * x + fw * (-y) + up * (0.004 + 0.004 * (k % 2 == 0 and kid)) + fw * wig * 0.3 + (-lf) * wig * 0.2
        O = Matrix.Translation(tip) @ Matrix.Rotation(math.atan2(fw.y, fw.x) - math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(-30), 4, 'X')
        carry(per, side, pen, f, O); k += 1
    PO.key(per, _arm(o), f0 + 8)
    so = lf if o == 'l' else -lf
    for f in (f0 + 20, f1 - 8):
        PO.hand_to(per, o, P + so * 0.13 + up * 0.03 + fw * 0.02, frame=f); PO.palm_to(per, o, -up, frame=f); PO.curl(per, o, 0.15, frame=f)
    PO.key(per, ['neck_01', 'Head'], f0); PO.setr(per, 'neck_01', x=16, frame=fa); PO.setr(per, 'Head', x=10, frame=fa)
    PO.key(per, ['neck_01', 'Head'], f1 - 8)
    expr(per, fa, 'thinking' if not kid else 'smile')


def kid_draw(per, f0, f1, crayon, paper, side='r'):
    """= write_note with big loopy crayon scribbles"""
    write_note(per, f0, f1, crayon, paper, side=side, kid=True)


def sweep(per, f0, f1, broom, strokes=None, every=22):
    """both hands on the broom handle (right low, left high), short strokes side to side across the floor in front,
    the body turns a little with each stroke"""
    HA = _H(); sc = bpy.context.scene
    take(per, 'r', broom, f0, 'pole', dur=14)
    fa = f0 + 18
    sc.frame_set(fa); bpy.context.view_layer.update()
    fw, lf, up = _axes(per)
    base = Vector((per.arm.location.x, per.arm.location.y, 0)) + fw * 0.55
    PO.key(per, _arm('l'), fa - 8)
    for k, f in enumerate(range(fa, f1 - 4, 2)):
        u = math.sin(2 * math.pi * (f - fa) / every)
        foot = base + lf * 0.25 * u
        top = Vector((per.arm.location.x, per.arm.location.y, 0)) + fw * 0.2 + lf * 0.12 * u + up * 1.05
        ax = (top - foot).normalized()
        q = Vector((0, 0, 1)).rotation_difference(ax).to_matrix().to_4x4()
        O = Matrix.Translation(foot) @ q @ Matrix.Rotation(math.atan2(fw.y, fw.x) + math.pi / 2, 4, 'Z')
        carry(per, 'r', broom, f, O)
        PO.hand_to(per, 'l', foot + ax * 1.0, frame=f); PO.curl(per, 'l', 0.8, frame=f)    # left hand at the top, just above the right
        PO.setr(per, 'spine_02', z=6 * u, frame=f); PO.setr(per, 'spine_01', x=12, frame=f)
    look_at(per, fa, base, dur=8, hold=f1 - fa)
    expr(per, fa, 'neutral')


def water_plant(per, f0, can, plant, side='r', pour=40):
    """picks up the watering can by its top handle, holds the spout over the plant (`plant` = a point on the soil),
    tips it to pour, levels it again"""
    HA = _H(); sc = bpy.context.scene
    take(per, side, can, f0, 'bag', dur=14)
    fa = f0 + 26
    sc.frame_set(fa); bpy.context.view_layer.update()
    fw, lf, up = _axes(per)
    pl = Vector(plant)
    d = pl - Vector((per.arm.location.x, per.arm.location.y, pl.z)); d.z = 0; d.normalize()
    yaw = math.atan2(d.y, d.x)
    pos = pl - d * 0.3 + up * 0.3
    for f, tilt in ((fa, 0), (fa + 10, 35), (fa + 10 + pour, 35), (fa + 20 + pour, 0)):
        O = Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
        carry(per, side, can, f, O)
    look_at(per, fa - 6, pl, dur=8, hold=pour + 20)
    expr(per, fa, 'soft')


def put_keys_down(per, f0, keys, spot, side='r'):
    """the keys (in the hand) go down on the table / hook spot, the hand lets go"""
    HA = _H(); sc = bpy.context.scene
    if keys.name not in HA._HELD:
        HA.grab(per, side, keys, f0, 'phone')
    sc.frame_set(f0); bpy.context.view_layer.update()
    PO.key(per, _arm(side), f0)
    put(per, side, keys, f0 + 16, spot)
    look_at(per, f0, Vector(spot), dur=8)


def carry_suitcase(per, f0, f1, case, path, side='r'):
    """picks the suitcase up by its top handle and walks with it hanging at the side (arm straight-ish, shoulder down)"""
    HA = _H(); sc = bpy.context.scene
    take(per, side, case, f0, 'bag', dur=16)
    fw0 = f0 + 22
    MO.walk(per, fw0, f1, path, arms=0.4)
    for f in range(fw0, f1 + 9):
        sc.frame_set(f); bpy.context.view_layer.update()
        fw, lf, up = _axes(per); sd = lf if side == 'l' else -lf
        hp = per.arm.matrix_world @ PO.pb(per, 'thigh_' + side).head
        hand = hp + sd * 0.26 - up * 0.05
        O = Matrix.Translation(hand - up * 0.6) @ Matrix.Rotation(math.atan2(fw.y, fw.x), 4, 'Z')
        carry(per, side, case, f, O)
        PO.setr(per, 'clavicle_' + side, z=(-6 if side == 'l' else 6), frame=f)
    expr(per, f0, 'neutral')


def shoulder_bag(per, f0, bag, side='r'):
    """picks the bag up and swings it onto the shoulder: from then on it hangs by the hip from that shoulder"""
    HA = _H(); sc = bpy.context.scene
    take(per, side, bag, f0, 'bag', dur=14)
    fa = f0 + 26
    sc.frame_set(fa); bpy.context.view_layer.update()
    fw, lf, up = _axes(per); sd = lf if side == 'l' else -lf
    sh = per.arm.matrix_world @ PO.pb(per, 'upperarm_' + side).head
    O = Matrix.Translation(sh + sd * 0.05 - fw * 0.06 - up * 0.45) @ Matrix.Rotation(math.atan2(fw.y, fw.x), 4, 'Z')
    carry(per, side, bag, fa, O)
    HA.release(bag, fa + 1)
    con = bag.constraints.new('CHILD_OF'); con.target = per.arm; con.subtarget = 'spine_03'
    bpy.context.view_layer.update()
    con.inverse_matrix = (per.arm.matrix_world @ PO.pb(per, 'spine_03').matrix).inverted() @ bag.matrix_world @ bag.matrix_basis.inverted()
    con.influence = 0.0; con.keyframe_insert('influence', frame=fa)
    con.influence = 1.0; con.keyframe_insert('influence', frame=fa + 1)
    MO.rest(per, fa + 16, ['clavicle_' + side, 'upperarm_' + side, 'lowerarm_' + side])


MOVES_ITEMS = ['take', 'hand_over', 'hold_warm', 'blow_on_drink', 'carry_plate', 'set_plate_down', 'slide_plate',
               'give_gift', 'read_letter', 'look_at_photo', 'tablet_hold', 'tablet_tap', 'point_remote', 'write_note',
               'kid_draw', 'sweep', 'water_plant', 'put_keys_down', 'carry_suitcase', 'shoulder_bag']


# ------------------------------------------------------------------------------------------------ A, part 2 (Dec 10)
def _kid_pt(kid, bone, out, gap=0.03, along=0.0, tail=False):
    """a point on the kid's skin over `bone` (head or tail + along the bone), pushed out of the mesh along `out`"""
    HA = _H(); bpy.context.view_layer.update()
    pb = PO.pb(kid, bone); a = kid.arm.matrix_world @ pb.head; b = kid.arm.matrix_world @ pb.tail
    p = (b if tail else a).lerp(b, along) if not tail else b
    return HA._skin(kid, p, out, gap=gap)


def _crouch_to(adult, f0, dur=14, deep=True):
    """adult goes down to a kid's height: one knee (motions.kneel) or a squat"""
    if deep:
        MO.kneel(adult, f0, dur=dur, down=True)
        MO.ground_lock(adult, f0, f0 + dur)
    else:
        MO.crouch(adult, f0, dur=dur, hold=0, up=False)


def zip_jacket(adult, kid, f0, dur=40, kneel=True):
    """the adult kneels in front of the kid, one hand holds the jacket hem, the other pulls the zip from the belly up
    to the chin; the kid lifts the chin"""
    sc = bpy.context.scene
    if kneel:
        _crouch_to(adult, f0, 16)
    fa = f0 + 20; fb = fa + dur
    PO.key(adult, MO.ARM_BONES, f0)
    for f in range(fa, fb + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        kfw = (kid.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        u = ss(fa + 4, fb - 6, f)
        bottom = _kid_pt(kid, 'spine_01', kfw, gap=0.035)
        top = _kid_pt(kid, 'neck_01', kfw, gap=0.04)
        PO.hand_to(adult, 'r', bottom.lerp(top, u), frame=f); PO.grip(adult, 'r', 'pinch', frame=f)
        PO.hand_to(adult, 'l', bottom - Vector((0, 0, 0.03)), frame=f); PO.curl(adult, 'l', 0.6, frame=f)
    PO.key(kid, ['neck_01', 'Head'], fb - 14); PO.setr(kid, 'Head', x=-12, frame=fb - 4); PO.key(kid, ['Head'], fb + 6)
    PO.setr(kid, 'Head', x=0, frame=fb + 14)
    MO.rest(adult, fb + 14, ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r'])
    look_at(adult, fa - 4, kid.arm.matrix_world @ PO.pb(kid, 'spine_02').head, dur=6, hold=dur)
    expr(adult, fa, 'soft'); expr(kid, fa, 'smile')


def fix_collar(adult, kid, f0, dur=30):
    """both hands at the kid's collar, straightening it (small outward tugs), a pat on the chest at the end"""
    sc = bpy.context.scene
    PO.key(adult, MO.ARM_BONES, f0)
    fa = f0 + 12
    for k, f in enumerate(range(fa, fa + dur, 3)):
        sc.frame_set(f); bpy.context.view_layer.update()
        kfw = (kid.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        klf = (kid.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        n = _kid_pt(kid, 'neck_01', kfw, gap=0.035)
        tug = 0.012 * (k % 2)
        for s, sx in (('l', 1), ('r', -1)):
            PO.hand_to(adult, s, n + klf * (-sx) * (0.045 + tug) - Vector((0, 0, 0.015)), frame=f); PO.grip(adult, s, 'pinch', frame=f)
    pat = fa + dur + 4
    sc.frame_set(pat); bpy.context.view_layer.update()
    kfw = (kid.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    PO.hand_to(adult, 'r', _kid_pt(kid, 'spine_03', kfw, gap=0.04), frame=pat); PO.curl(adult, 'r', 0.15, frame=pat)
    MO.rest(adult, pat + 14, ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r'])
    look_at(adult, f0, kid.arm.matrix_world @ PO.pb(kid, 'neck_01').head, dur=6, hold=dur + 6)
    expr(adult, fa, 'proud'); expr(kid, pat, 'smile')


def bandage_knee(adult, kid, f0, side='r', dur=36, place=True, dist=0.7, shift=0.24):
    """the kid sits; the adult kneels, one hand steadies the knee from behind, the other presses a plaster on the knee
    and smooths it (the plaster stays on), then a little pat.
    place=True: the adult is put `dist` in front of the kid, facing him, moved `shift` toward the kid's right: the
    adult kneels on the right knee with the LEFT foot planted forward, and that shin has to land outside the kid's legs
    (straight in front it stood right where the kid's calves hang)"""
    sc = bpy.context.scene
    if place:
        sc.frame_set(f0); bpy.context.view_layer.update()
        R3 = kid.arm.matrix_world.to_3x3()
        kfw = R3 @ Vector((0, -1, 0)); kfw.z = 0; kfw.normalize()
        krt = R3 @ Vector((-1, 0, 0)); krt.z = 0; krt.normalize()        # the kid's right
        root = kid.arm.matrix_world.translation
        p = Vector((root.x, root.y, adult.arm.location.z)) + kfw * dist + krt * shift
        knee = kid.arm.matrix_world @ PO.pb(kid, 'calf_' + side).head
        to = knee - p; to.z = 0                                         # face the knee being patched
        yaw = math.atan2(to.x, -to.y)
        MO._root_key(adult, 1, loc=p, rot=(0, 0, yaw)); MO._root_key(adult, f0, loc=p, rot=(0, 0, yaw))
        sc.frame_set(f0); bpy.context.view_layer.update()
    _crouch_to(adult, f0, 16)
    fa = f0 + 22
    sc.frame_set(fa); bpy.context.view_layer.update()
    kfw = (kid.arm.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    knee_b = kid.arm.matrix_world @ PO.pb(kid, 'calf_' + side).head
    up = Vector((0, 0, 1))
    top = _H()._skin(kid, knee_b, (up + kfw * 0.6).normalized(), gap=0.004)
    pl = G.box(None, kid.name + '_plaster', (0.05, 0.022, 0.004), MT.matte('#e8c9a6', 0.85, 0.02), tuple(top))
    pl.parent = kid.arm; pl.parent_type = 'BONE'; pl.parent_bone = 'calf_' + side
    bpy.context.view_layer.update(); Wp = pl.matrix_world.copy(); Wp.translation = top; pl.matrix_world = Wp   # keep its size (G.box sizes by scale)
    pl.hide_render = True; pl.keyframe_insert('hide_render', frame=fa + 6); pl.hide_render = False; pl.keyframe_insert('hide_render', frame=fa + 7)
    pl.hide_render = True; pl.keyframe_insert('hide_render', frame=1)
    PO.key(adult, MO.ARM_BONES, f0)
    for f in range(fa, fa + dur + 1, 2):
        u = (f - fa) / dur
        PO.hand_to(adult, 'r', top + up * 0.075 + kfw * 0.01 * math.sin(u * 12), frame=f); PO.curl(adult, 'r', 0.1, frame=f)
        klf = (kid.arm.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); kout = -klf if side == 'r' else klf
        PO.hand_to(adult, 'l', _H()._skin(kid, knee_b, kout, gap=0.035), frame=f); PO.curl(adult, 'l', 0.5, frame=f)   # outside of the knee
    MO.rest(adult, fa + dur + 16, ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r'])
    look_at(adult, fa - 6, top, dur=6, hold=dur); look_at(kid, fa - 4, top, dur=8, hold=dur)
    expr(kid, f0, 'teary'); expr(kid, fa + dur, 'brave_smile'); expr(adult, fa, 'soft')


def unwrap_gift(per, f0, gift, dur=36):
    """the gift on the lap / table: both hands lift the lid part off (ribbon + top come up and aside), a happy face"""
    sc = bpy.context.scene
    sc.frame_set(f0); bpy.context.view_layer.update()
    lid = [o for o in gift.children if o.name.startswith(('rib_x', 'rib_y', 'bow'))]
    E = bpy.data.objects.new(gift.name + '_lid', None); bpy.context.scene.collection.objects.link(E)
    E.matrix_world = gift.matrix_world.copy()
    bpy.context.view_layer.update()
    for o in lid:
        W = o.matrix_world.copy(); o.parent = E; o.matrix_world = W
    fw, lf, up = _axes(per)
    fa, fb = f0 + 14, f0 + 14 + dur
    E.keyframe_insert('location', frame=fa)
    E.location = E.location + up * 0.12 + lf * 0.25; E.keyframe_insert('location', frame=fb)
    E.rotation_euler.y = 0.0; E.keyframe_insert('rotation_euler', frame=fa)
    E.rotation_euler.y = math.radians(25); E.keyframe_insert('rotation_euler', frame=fb)
    PO.key(per, MO.ARM_BONES + ['spine_01'], f0)
    PO.setr(per, 'spine_01', x=22, frame=fa - 4); PO.setr(per, 'spine_01', x=10, frame=fb); PO.setr(per, 'spine_01', x=0, frame=fb + 14)
    for f in range(fa, fb + 1, 3):
        sc.frame_set(f); bpy.context.view_layer.update()
        c = E.matrix_world.translation + up * 0.03                     # fingers at the lid's edges
        PO.hand_to(per, 'l', c + lf * 0.08, frame=f); PO.hand_to(per, 'r', c - lf * 0.08, frame=f)
        PO.grip(per, 'l', 'pinch', frame=f); PO.grip(per, 'r', 'pinch', frame=f)
    MO.rest(per, fb + 14, ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r'])
    look_at(per, f0, gift.matrix_world.translation, dur=8, hold=dur + 10)
    expr(per, fa, 'surprised'); expr(per, fb - 6, 'joy')


def hand_backpack_to_kid(adult, kid, f0, bag, dur=16):
    """the adult holds the backpack out by its top loop, the kid takes it and swings it onto a shoulder"""
    hand_over(adult, kid, bag, f0, gside='r', tside='r', style='bag', dur=dur)
    shoulder_bag(kid, f0 + dur + 18, bag, side='r')
    expr(kid, f0 + dur + 14, 'smile')


def unlock_door(per, f0, lock, keys, side='r', turns=1):
    """the keys go to the lock (`lock` = the keyhole point on the door), the key goes in, the wrist turns, comes back"""
    HA = _H(); sc = bpy.context.scene
    if keys.name not in HA._HELD:
        HA.grab(per, side, keys, f0, 'phone')
    sc.frame_set(f0); bpy.context.view_layer.update()
    fw, lf, up = _axes(per)
    L_ = Vector(lock)
    d = L_ - Vector((per.arm.location.x, per.arm.location.y, L_.z)); d.z = 0; d.normalize()
    yaw = math.atan2(d.y, d.x)
    PO.key(per, _arm(side), f0)
    fa = f0 + 14
    for k, (f, rot) in enumerate(((fa, 0), (fa + 6, 0), (fa + 14, 80), (fa + 20, 80), (fa + 26, 0))):
        O = Matrix.Translation(L_ - d * (0.03 if k > 0 else 0.07)) @ Matrix.Rotation(yaw - math.pi / 2, 4, 'Z') @ \
            Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Rotation(math.radians(rot), 4, 'Y')
        carry(per, side, keys, f, O)
    look_at(per, f0, L_, dur=6, hold=30)
    expr(per, f0, 'neutral')


def wash_dish(per, f0, f1, dish, sink, side='l'):
    """at the sink (`sink` = a point in the basin): one hand holds the plate tilted in the basin, the other scrubs it
    in small circles; a rinse tilt at the end"""
    HA = _H(); sc = bpy.context.scene; o = 'r' if side == 'l' else 'l'
    take(per, side, dish, f0, 'flat', dur=14)
    fa = f0 + 22; S_ = Vector(sink)
    fw, lf, up = _axes(per)
    yaw = math.atan2(fw.y, fw.x)
    for f in range(fa, f1 + 1, 4):
        tilt = 50 if f < f1 - 16 else 75
        O = Matrix.Translation(S_ + up * 0.12) @ Matrix.Rotation(yaw + math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.radians(tilt), 4, 'X')
        carry(per, side, dish, f, O)
    PO.key(per, _arm(o), fa - 8)
    for f in range(fa, f1 - 16, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        c = dish.matrix_world.translation; n = (dish.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        a = (f - fa) * 0.7; rr = 0.04
        t1 = n.cross(up).normalized() if n.cross(up).length > 1e-3 else lf
        t2 = n.cross(t1).normalized()
        PO.hand_to(per, o, c + n * 0.05 + (t1 * math.cos(a) + t2 * math.sin(a)) * rr, frame=f); PO.curl(per, o, 0.5, frame=f)
    look_at(per, fa - 4, S_, dur=8, hold=f1 - fa)
    expr(per, fa, 'neutral')


def pan3(name='pan', loc=(0, 0, 0), rot=0, coll=None):
    """frying pan on the hob, handle toward -X (style 'handle' grabs it), a pancake on it (`<name>_cake`)"""
    R = _r(name, loc, rot, coll); dk = S('#2b2a29', 0.75)
    G.cyl(R, 'pan', 0.13, 0.035, dk, (0.27, 0, 0.018), seg=28)
    G.cyl(R, 'base', 0.12, 0.004, MT.matte('#4a4640', 0.7), (0.27, 0, 0.038), seg=28)
    G.rod(R, Vector((0.0, 0, 0.03)), Vector((0.14, 0, 0.03)), 0.012, dk, 'handle')
    cake = G.cyl(R, 'cake', 0.08, 0.014, MT.matte('#e0b06a', 0.85, 0.05), (0.27, 0, 0.047), seg=24)
    return R


def flip_pancake(per, f0, pan, side='l', flips=1):
    """holding the pan by its handle over the hob: a little dip, a quick upward flick, the pancake flies up, turns
    over and lands back in the pan"""
    sc = bpy.context.scene
    take(per, side, pan, f0, 'handle', dur=14)
    sc.frame_set(f0 + 14); bpy.context.view_layer.update()
    O0 = pan.matrix_world.copy(); up = Vector((0, 0, 1))
    cake = [o for o in pan.children if o.name.startswith('cake')]
    fa = f0 + 24
    for k in range(flips):
        f = fa + k * 30
        for ff, dz, tilt in ((f, 0.0, 0), (f + 6, -0.03, -6), (f + 10, 0.06, 10), (f + 22, 0.0, 0)):
            O = Matrix.Translation(up * (0.08 + dz)) @ O0 @ Matrix.Rotation(math.radians(tilt), 4, 'Y')
            carry(per, side, pan, ff, O)
        for c in cake:
            p0 = c.location.copy()
            c.keyframe_insert('location', frame=f + 10); c.keyframe_insert('rotation_euler', frame=f + 10)
            c.location = p0 + Vector((0, 0, 0.3)); c.rotation_euler.y = math.pi * 0.5; c.keyframe_insert('location', frame=f + 16)
            c.keyframe_insert('rotation_euler', frame=f + 16)
            c.location = p0; c.rotation_euler.y = math.pi; c.keyframe_insert('location', frame=f + 22); c.keyframe_insert('rotation_euler', frame=f + 22)
    look_at(per, fa - 6, O0.translation + Vector((0.27, 0, 0.2)), dur=6, hold=30 * flips)
    expr(per, fa + 12, 'grin')


def towel3(name='towel', loc=(0, 0, 0), rot=0, coll=None, col='#9fc4d8', s=1.0):
    """a towel lying flat on a table, 0.5 x 0.7 m at s=1 (s=0.6 = a hand towel). Pivots fold it: `<name>_half` turns
    the far half (+Y) over toward the near one, `<name>_quarter` / `_quarter2` fold the right side over the left."""
    R = _r(name, loc, rot, coll); m = MT.weave(col, 160.0, bump=0.1); w, h = 0.25 * s, 0.35 * s
    G.box(R, 'q1', (w, h, 0.008), m, (-w / 2, -h / 2, 0.004))
    Hh = bpy.data.objects.new(name + '_half', None); bpy.context.scene.collection.objects.link(Hh); Hh.parent = R
    G.box(Hh, 'q2', (w, h, 0.008), m, (-w / 2, h / 2, 0.004))
    Q = bpy.data.objects.new(name + '_quarter', None); bpy.context.scene.collection.objects.link(Q); Q.parent = R
    G.box(Q, 'q3', (w, h, 0.008), m, (w / 2, -h / 2, 0.004))
    Q2 = bpy.data.objects.new(name + '_quarter2', None); bpy.context.scene.collection.objects.link(Q2); Q2.parent = Hh
    G.box(Q2, 'q4', (w, h, 0.008), m, (w / 2, h / 2, 0.004))
    R['towel_s'] = s
    return R


def fold_laundry(per, f0, towel, dur=24):
    """standing at the table: both hands take the far edge and fold the towel in half toward the body, then fold the
    side over; a little smoothing pat"""
    sc = bpy.context.scene
    Hh, Q, Q2 = (bpy.data.objects[towel.name + n] for n in ('_half', '_quarter', '_quarter2'))
    fa, fb = f0 + 12, f0 + 12 + dur
    fc, fd = fb + 8, fb + 8 + dur
    Hh.keyframe_insert('rotation_euler', frame=fa); Hh.rotation_euler.x = -math.pi + 0.03; Hh.keyframe_insert('rotation_euler', frame=fb)
    for P_ in (Q, Q2):
        P_.keyframe_insert('rotation_euler', frame=fc)
    Q.rotation_euler.y = -math.pi + 0.03; Q.keyframe_insert('rotation_euler', frame=fd)
    Q2.rotation_euler.y = math.pi - 0.03; Q2.keyframe_insert('rotation_euler', frame=fd)
    PO.key(per, MO.ARM_BONES + ['spine_01', 'spine_02'], f0)
    for fr, k in ((fa - 4, 1.0), (fb, 0.6), (fc, 0.4), (fd, 0.4)):     # leans over the table to reach the far edge
        PO.setr(per, 'spine_01', x=34 * k, frame=fr); PO.setr(per, 'spine_02', x=12 * k, frame=fr)
    PO.setr(per, 'spine_01', x=0, frame=fd + 14); PO.setr(per, 'spine_02', x=0, frame=fd + 14)
    for f in range(fa, fd + 1, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        if f <= fb:
            ts = towel.get('towel_s', 1.0)
            edge = Hh.matrix_world @ Vector((-0.125 * ts, 0.33 * ts, 0.02)); edge2 = Hh.matrix_world @ Vector((-0.02 * ts, 0.33 * ts, 0.02))
            PO.hand_to(per, 'l', edge + Vector((0, 0, 0.03)), frame=f); PO.hand_to(per, 'r', edge2 + Vector((0, 0, 0.03)), frame=f)
        elif f >= fc:
            e = Q.matrix_world @ Vector((0.23 * towel.get('towel_s', 1.0), -0.1 * towel.get('towel_s', 1.0), 0.02))
            PO.hand_to(per, 'r', e + Vector((0, 0, 0.03)), frame=f)
        for s in ('l', 'r'):
            PO.grip(per, s, 'pinch', frame=f)
    MO.rest(per, fd + 14, ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r'])
    look_at(per, f0, towel.matrix_world.translation, dur=8, hold=fd - f0)
    expr(per, fa, 'soft')


MOVES_ITEMS += ['zip_jacket', 'fix_collar', 'bandage_knee', 'unwrap_gift', 'hand_backpack_to_kid', 'unlock_door',
                'wash_dish', 'flip_pancake', 'fold_laundry']


def beanie3(name='beanie', loc=(0, 0, 0), rot=0, coll=None, col='#c4322a', cuff='#efe4cf', r=0.1):
    """a knitted beanie (open side down, root at the rim centre); r = head radius it fits (kid ~0.1, adult ~0.11)"""
    R = _r(name, loc, rot, coll); m = MT.knit(col) if hasattr(MT, 'knit') else MT.matte(col, 0.9, 0.05)
    G.ball(R, 'crown', r * 1.05, m, (0, 0, 0.0), scale=(1, 1, 0.9), seg=16, rings=8)
    G.cyl(R, 'cuff', r * 1.08, r * 0.45, MT.matte(cuff, 0.9, 0.04), (0, 0, r * 0.15), seg=20)
    G.ball(R, 'pom', r * 0.28, MT.matte(cuff, 0.95, 0.05), (0, 0, r * 0.98), seg=10, rings=6)
    return R


def put_hat_on(adult, kid, f0, hat, dur=24):
    """the adult holds the beanie over the kid's head with both hands, lowers it on and gives it a little tug; from
    then on the hat stays on the kid's head (bone-parented). The kid looks up and smiles."""
    HA = _H(); sc = bpy.context.scene
    sc.frame_set(f0); bpy.context.view_layer.update()
    C, X, Y, Z, hr = HA._H(kid)
    top = C + Y * hr * 0.55                                            # where the rim sits on the head
    above = top + Vector((0, 0, 0.22))
    fa, fb = f0 + 12, f0 + 12 + dur
    hat.keyframe_insert('location', frame=f0); hat.keyframe_insert('rotation_euler', frame=f0)
    hat.location = above; hat.rotation_euler = (0, 0, hat.rotation_euler.z); hat.keyframe_insert('location', frame=fa)
    hat.keyframe_insert('rotation_euler', frame=fa)
    sc.frame_set(fb); bpy.context.view_layer.update()
    C2, X2, Y2, Z2, _ = HA._H(kid)
    hat.location = C2 + Y2 * hr * 0.55; hat.rotation_euler = Y2.to_track_quat('Z', 'Y').to_euler(); hat.keyframe_insert('location', frame=fb)
    hat.keyframe_insert('rotation_euler', frame=fb)
    con = hat.constraints.new('CHILD_OF'); con.target = kid.arm; con.subtarget = 'Head'
    bpy.context.view_layer.update()
    con.inverse_matrix = (kid.arm.matrix_world @ PO.pb(kid, 'Head').matrix).inverted() @ hat.matrix_world @ hat.matrix_basis.inverted()
    con.influence = 0.0; con.keyframe_insert('influence', frame=fb)
    con.influence = 1.0; con.keyframe_insert('influence', frame=fb + 1)
    PO.key(adult, MO.ARM_BONES, f0)
    for f in range(fa - 6, fb + 8, 2):
        sc.frame_set(f); bpy.context.view_layer.update()
        h = hat.matrix_world.translation; fw, lf, up = _axes(adult)
        tug = -0.015 if fb <= f <= fb + 4 else 0.0
        for s, sx in (('l', 1), ('r', -1)):
            PO.hand_to(adult, s, h + lf * sx * 0.12 + up * (0.03 + tug), frame=f); PO.grip(adult, s, 'pinch', frame=f)
    MO.rest(adult, fb + 20, ['clavicle_l', 'upperarm_l', 'lowerarm_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r'])
    look_at(adult, f0, top, dur=8, hold=dur + 8); look_at(kid, f0 + 2, C + Vector((0, 0, 0.5)), dur=8, hold=dur)
    expr(kid, fb + 2, 'grin'); expr(adult, fa, 'soft')


MOVES_ITEMS += ['put_hat_on']
