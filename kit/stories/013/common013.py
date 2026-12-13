"""Video 013 "What your mom did after she turned off the light" (plan v2, plans/013-plan.md). Shared pieces, exec'd by
every 013 story: cast, the kitchen doorway (a hole in the kitchen_night left wall, dark hall behind it), the lunchbox,
the name tag, the note close-up card, the teddy, the bedside lamp click, hide/show helpers. Story only, no library change."""
import math

ROOT = 'C:/Users/sisso/maybeville-videos/kit/stories/013'
BOY = dict(id='boy', kind='kid', hair='short', outfit='pajamas', skin='light', hair_col='brown',
           colors=dict(pj1='#9fc4d8', pj2='#f4efe4', shoe='#9fc4d8', sole='#9fc4d8'))
MOM = dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='brown',
           colors=dict(top='#c98a9a', bottom='#3a4a5a', accent='#f4efe4', shoe='#7a4a2a'))
NAME = 'LEO'                                   # the name on the tag

# ---------------------------------------------------------------- bedroom (boy_bedroom, night)
BED_TOP = (-1.05, 0.13, 0.52)                  # the boy lies near the bed edge (bed x -1.77..-0.77), head to +Y
SPOT_MOM_BED = (-0.42, 0.6)                    # mom beside the bed, facing it (-x)
STAND = (-0.42, 1.02, 0.0)                     # nightstand at the bed head, lamp on top
LAMP = (STAND[0] + 0.06, STAND[1] - 0.03, 0.84)          # her hand on top of the shade (a touch lamp: tap = click)
LAMP_CAM = dict(start=(0.3, 0.75, 1.15), aim=(-0.8, 1.05, 0.72), lens=28, fstop=4.0, focus=(-0.34, 1.0, 0.75))
BED_CAM = dict(start=(-0.75, -1.75, 1.45), aim=(-0.85, 0.75, 0.68), lens=26, fstop=5.0, focus=(-0.9, 0.6, 0.7))
BED_DROP = ['toys*']

# ---------------------------------------------------------------- kitchen (kitchen_night, one warm pendant)
KDROP = ['candle*', 'mug*', 'bowl*', 'milk*']
DOOR_U = 0.35                                  # doorway in the left wall (x = -2.0), world y -0.08 .. 0.78
TABLE = (-0.6, -0.55, 0.75)
SPOT_MOM_K = (-0.6, 0.02)                      # standing behind the table, facing the camera side (-y)
LUNCH = (-0.78, -0.62, 0.75)                   # lunchbox on the table
HIDE_2 = (-2.75, 0.6)                         # s2: the boy deep in the dark hall, half behind the jamb
HIDE_3 = (-2.45, 0.66)                         # s3: a little closer, peeking
KCAM = dict(start=(0.55, -2.35, 1.4), aim=(-0.95, 0.15, 0.95), lens=26, fstop=5.6, focus=(-0.6, 0.0, 1.0))


def kitchen_door():
    """patch rk.Room.build once: the kitchen_night room gets an open doorway (no slab) in its left wall to a DARK hall"""
    import rk
    if getattr(rk.Room, '_k013', False):
        return
    orig = rk.Room.build

    def build(self):
        if self.name == 'kitchen_n' and not self._built:
            self.door('left', DOOR_U, beyond='hall', night=True, slab=False, beyond_light=False, beyond_col='#6a5a4a')
        return orig(self)
    rk.Room.build = build; rk.Room._k013 = True


def kitchen_light():
    """one warm pendant: switch the under-cabinet strip off"""
    import bpy
    for o in bpy.data.objects:
        if o.name.startswith('under_cab') and o.type == 'LIGHT':
            o.data.energy = 0.0
        if o.name.startswith('under_cab_light'):
            o.hide_render = True


def vis(ob, f_on=None, f_off=None):
    """show an object (+children) from f_on, hide it from f_off (None = always/never)"""
    for o in [ob] + list(ob.children_recursive):
        if f_on is not None:
            o.hide_render = True; o.keyframe_insert('hide_render', frame=f_on - 1)
            o.hide_render = False; o.keyframe_insert('hide_render', frame=f_on)
        if f_off is not None:
            o.hide_render = False; o.keyframe_insert('hide_render', frame=f_off - 1)
            o.hide_render = True; o.keyframe_insert('hide_render', frame=f_off)


def hide_person(ctx, pid):
    per = ctx['cast'][pid]
    for o in [per.arm] + list(per.arm.children_recursive):
        o.hide_render = True


def _star(G, MT, name, c, r, z, col, rot=(0, 0, 0)):
    import bpy
    from mathutils import Euler, Vector
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((rr * math.cos(a), rr * math.sin(a), 0))
    me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)] + pts, [], [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)])
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    me.materials.append(MT.matte(col, 0.8)); ob.location = Vector(c) + Vector((0, 0, z)); ob.rotation_euler = Euler(rot)
    return ob


def lunchbox(ctx, at=LUNCH, lid_deg=-105, sandwich=True, apples=True, star=True, note=False):
    """teal lunchbox, lid hinged at the back edge (open lid_deg), sandwich (crusts off) + apple slices inside, a yellow
    star sticker on the lid. Returns dict of parts (for timed reveals)."""
    G, MT = ctx['G'], ctx['MT']
    import bpy
    x, y, z = at; w, d, h = 0.24, 0.17, 0.07
    teal = MT.matte('#3f9a9a', 0.8); inner = MT.matte('#e9e2d2', 0.9)
    out = {}
    out['base'] = G.box(None, 'lb_base', (w, d, h), teal, (x, y, z + h / 2), bevel=0.012)
    G.box(None, 'lb_inner', (w - 0.02, d - 0.02, 0.004), inner, (x, y, z + h - 0.002))
    G.box(None, 'lb_div', (0.008, d - 0.02, h - 0.01), inner, (x + 0.035, y, z + h / 2 + 0.003))
    hinge = bpy.data.objects.new('lb_hinge', None); bpy.context.scene.collection.objects.link(hinge)
    hinge.location = (x, y + d / 2, z + h); hinge.rotation_euler = (math.radians(lid_deg), 0, 0)
    lid = G.box(hinge, 'lb_lid', (w, d, 0.02), teal, (0, -d / 2, 0.01), bevel=0.01)
    out['hinge'] = hinge
    if star:
        out['star'] = _star(G, MT, 'lb_star', (0, -d / 2, 0), 0.035, 0.021, '#f2c94c'); out['star'].parent = hinge
    if sandwich:                                       # two crustless bread squares + filling, in the left part
        sw = bpy.data.objects.new('lb_sandwich', None); bpy.context.scene.collection.objects.link(sw)
        sw.location = (x - 0.04, y, z + h - 0.045)
        G.box(sw, 'sw_bread', (0.1, 0.1, 0.014), MT.matte('#f4e6c4', 0.95), (0, 0, 0.007), bevel=0.004)
        G.box(sw, 'sw_fill', (0.096, 0.096, 0.008), MT.matte('#c9844a', 0.9), (0, 0, 0.018), bevel=0.002)
        G.box(sw, 'sw_bread2', (0.1, 0.1, 0.014), MT.matte('#f4e6c4', 0.95), (0, 0, 0.029), bevel=0.004)
        out['sandwich'] = sw
    if apples:                                         # four apple slices, red skin side up, in the right part
        ap = bpy.data.objects.new('lb_apples', None); bpy.context.scene.collection.objects.link(ap)
        ap.location = (x + 0.078, y, z + h - 0.03)
        for i in range(4):
            G.ball(ap, 'apple_slice', 0.026, MT.matte('#f2e6b8', 0.9), (0, -0.05 + i * 0.033, 0.01), scale=(1.0, 0.45, 0.5), seg=16, rings=8)
            G.ball(ap, 'apple_skin', 0.0265, MT.matte('#c9342f', 0.8), (0.004, -0.05 + i * 0.033, 0.016), scale=(0.9, 0.42, 0.35), seg=16, rings=8)
        out['apples'] = ap
    if note:                                           # the folded note standing up behind the sandwich
        out['note'] = G.box(None, 'lb_note', (0.08, 0.004, 0.06), MT.matte('#fbf8f1', 0.9), (x - 0.04, y + 0.06, z + h + 0.01))
    return out


def name_tag(ctx, bag, letters_at=None):
    """white tag on the backpack front with NAME in marker; letters_at=[f, f, f] reveals one letter per frame (writing)"""
    G, MT = ctx['G'], ctx['MT']
    from mathutils import Vector
    bp = bag.matrix_world.translation
    c = Vector((bp.x - 0.05, bp.y - 0.094, bp.z + 0.24))
    G.box(None, 'tag_card', (0.1, 0.004, 0.055), MT.matte('#fbf8f1', 0.9), tuple(c))
    G.rod(None, tuple(c + Vector((0.04, 0, 0.027))), tuple(c + Vector((0.07, 0.01, 0.06))), 0.002, MT.matte('#2a2420', 0.7))
    ink = MT.matte('#1f2a44', 0.8); outs = []
    for i, ch in enumerate(NAME):
        t = G.text(None, ch, 0.04, ink, tuple(c + Vector((-0.03 + i * 0.03, -0.004, -0.012))),
                   font='C:/Windows/Fonts/segoeprb.ttf', extrude=0.0005)
        outs.append(t)
        if letters_at:
            vis(t, letters_at[i])
    return outs


NOTE_AT = (6.0, 0.0, 0.0)                              # the close-up card lives outside the room, own soft light
NOTE_CAM = dict(start=(6.0, -0.34, 0.06), aim=(6.0, 0.0, 0.0), lens=40, fstop=8.0, focus=(6.0, 0.0, 0.0))


def note_card(ctx):
    """the close-up card: cream paper on the wood table, 'You're braver than you think. Love, Mom' + a red heart"""
    G, MT = ctx['G'], ctx['MT']
    import bpy
    from mathutils import Vector
    o = Vector(NOTE_AT)
    G.box(None, 'nc_table', (0.9, 0.9, 0.02), MT.matte('#8a5530', 0.85), tuple(o + Vector((0, 0.3, -0.13))))
    paper = G.box(None, 'nc_paper', (0.27, 0.004, 0.2), MT.matte('#fbf6e9', 0.95), tuple(o + Vector((0, 0.012, 0))))
    ink = MT.matte('#1f2a44', 0.8)
    for i, ln in enumerate(("You're braver", 'than you think.', 'Love, Mom')):
        G.text(None, ln, 0.032, ink, tuple(o + Vector((0, 0.0, 0.068 - i * 0.048))), font='C:/Windows/Fonts/segoeprb.ttf', extrude=0.0003)
    G.text(None, '\u2665', 0.04, MT.matte('#d8343f', 0.7), tuple(o + Vector((0.0, 0.0, -0.082))), font='C:/Windows/Fonts/seguisym.ttf', extrude=0.0003)
    G.point_light(None, 'nc_light', tuple(o + Vector((-0.15, -0.35, 0.35))), 6.0, (1.0, 0.8, 0.55), 0.3)
    G.point_light(None, 'nc_fill', tuple(o + Vector((0.25, -0.3, -0.05))), 1.5, (0.8, 0.85, 1.0), 0.3)
    return paper


def teddy(ctx, name='teddy'):
    """small brown teddy (props.toys bear, 70%) -> root"""
    t = ctx['P'].toys(name, (0, 0, 0), 0, None, which=('bear',))
    t.scale = (0.7, 0.7, 0.7)
    return t


def lamp(ctx, f_click=None, f_reon=None):
    """the bedside lamp (nightstand2, on). f_click = light off from this frame (shade goes dark, bulb off)"""
    import bpy
    ns = ctx['objs'].get('stand')
    li = [o for o in ns.children_recursive if o.type == 'LIGHT']
    shade = [o for o in ns.children_recursive if 'lamp_shade' in o.name]
    if f_click is None:
        return
    for L in li:
        e = L.data.energy
        L.data.energy = e; L.data.keyframe_insert('energy', frame=f_click - 1)
        L.data.energy = 0.0; L.data.keyframe_insert('energy', frame=f_click)
    for s in shade:                                    # swap the glowing shade for a dark copy at the click
        import mats as MT
        dark = s.copy(); dark.data = s.data.copy(); dark.data.materials.clear(); dark.data.materials.append(MT.weave('#d8c8a6'))
        bpy.context.scene.collection.objects.link(dark); dark.parent = s.parent; dark.matrix_world = s.matrix_world.copy()
        vis(s, None, f_click); vis(dark, f_click)


def blanket(ctx, y_shift=0.0):
    """the quilt over the boy (chest to feet), cream turned-down edge; listed in scan_ignore (it is meant to cover him)"""
    G, MT = ctx['G'], ctx['MT']
    import bpy
    x, y, z = BED_TOP
    R = bpy.data.objects.new('blanket', None); bpy.context.scene.collection.objects.link(R)
    R.location = (x - 0.12, 0.5 + y_shift, z)
    G.box(R, 'blanket_body', (0.8, 1.0, 0.27), MT.matte('#3f6b9a', 0.9), (0, 0, 0.135), bevel=0.06)
    G.box(R, 'blanket_fold', (0.81, 0.12, 0.275), MT.matte('#efe4cc', 0.9), (0, 0.47, 0.138), bevel=0.05)
    ctx['objs']['blanket'] = R
    return R


def moon(ctx, f_click=None, desk_after=3.0):
    """cool blue moonlight from the window (always on); at the click the desk lamp drops to a glow -> blue dark"""
    import bpy
    G = ctx['G']
    G.area_light(None, 'moon_fill', (0.2, 1.0, 2.0), 90, 1.4, (0.55, 0.66, 1.0), rot=(math.radians(-50), 0, math.radians(20)))
    if f_click is None:
        return
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('desk_light'):
            e = o.data.energy
            o.data.energy = e; o.data.keyframe_insert('energy', frame=f_click - 1)
            o.data.energy = desk_after; o.data.keyframe_insert('energy', frame=f_click)


def raise_pendant(dz=0.22):
    """lift the pendant over the table so a leaning head clears its shade (scan: head inside shade)"""
    import bpy
    p = bpy.data.objects.get('pendant')
    if p:
        p.location.z += dz


def name_tag_flat(ctx, at, handle, letters_at=None):
    """a luggage tag lying flat on the table (string to the bag handle), NAME written on it letter by letter"""
    G, MT = ctx['G'], ctx['MT']
    from mathutils import Vector
    c = Vector(at)
    G.box(None, 'tag_card', (0.11, 0.06, 0.004), MT.matte('#fbf8f1', 0.9), tuple(c + Vector((0, 0, 0.002))))
    G.rod(None, tuple(c + Vector((0.05, 0.02, 0.004))), tuple(handle), 0.002, MT.matte('#2a2420', 0.7))
    ink = MT.matte('#1f2a44', 0.8)
    for i, ch in enumerate(NAME):
        t = G.text(None, ch, 0.042, ink, tuple(c + Vector((-0.032 + i * 0.032, 0, 0.0045))), rot=(0, 0, 0),
                   font='C:/Windows/Fonts/segoeprb.ttf', extrude=0.0004)
        if letters_at:
            vis(t, letters_at[i])


def hug_teddy(ctx, pid='boy'):
    """the teddy held against the boy's chest (bone-parented to spine_03: it moves with him). Listed in scan_ignore
    (a soft toy hugged to the body is meant to touch it)."""
    import bpy
    from mathutils import Vector, Matrix
    a = ctx['cast'][pid].arm
    bpy.context.view_layer.update()
    t = teddy(ctx, 'teddy')
    pb = a.pose.bones['spine_03']
    fwd = a.matrix_world.to_3x3() @ Vector((0, -1, 0)); fwd.z = 0; fwd.normalize()
    pos = (a.matrix_world @ pb.head) + fwd * 0.12 - Vector((0, 0, 0.1))
    W = Matrix.Translation(pos) @ Matrix.Rotation(a.rotation_euler.z, 4, 'Z') @ Matrix.Scale(0.7, 4)
    t.parent = a; t.parent_type = 'BONE'; t.parent_bone = 'spine_03'
    bpy.context.view_layer.update()
    t.matrix_world = W
    ctx['objs']['teddy'] = t
    return t


def drape_blanket(ctx, f_shape=30, x0=-1.74, x1=-0.62, y0=-0.35, y1=0.98, step=0.025, gap=0.03):
    """a quilt that BENDS around the boy: a grid whose height comes from rays cast down onto the posed boy + bed at
    frame f_shape, closed + blurred so it drapes over him (no gaps between the legs), hangs over the mattress edge
    (x > -0.77), cream turned-down band at the chest. Objects named 'blanket*' (scan_ignore: it is meant to cover him)."""
    import bpy, bmesh
    from mathutils import Vector
    MT = ctx['MT']; sc = bpy.context.scene; fr = sc.frame_current
    sc.frame_set(f_shape); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    skip = set(o.name for o in sc.objects if o.name.startswith('teddy') or o.name.startswith('b_'))
    for pid, per in ctx['cast'].items():                   # only the boy shapes the quilt (not mom leaning over it)
        if pid != 'boy':
            skip |= set(o.name for o in [per.arm] + list(per.arm.children_recursive))
    nx = int(round((x1 - x0) / step)) + 1; ny = int(round((y1 - y0) / step)) + 1
    H = [[0.52] * nx for _ in range(ny)]
    for j in range(ny):
        for i in range(nx):
            o = Vector((x0 + i * step, y0 + j * step, 1.6)); z = 0.52
            for _ in range(4):                                 # step past the teddy / anything skipped
                hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, Vector((0, 0, -1)))
                if not hit:
                    break
                if ob.name in skip or ob.name.startswith('blanket'):
                    o = loc - Vector((0, 0, 0.002)); continue
                boy = set(o.name for o in [ctx['cast']['boy'].arm] + list(ctx['cast']['boy'].arm.children_recursive))
                z = loc.z if ob.name in boy else 0.53; break      # only the boy lifts it; bed rail / wall do not
            H[j][i] = z
    raw = [r[:] for r in H]
    R = 3                                                      # close (dilate) so the cloth bridges the legs and arms
    D = [[max(raw[jj][ii] for jj in range(max(0, j - R), min(ny, j + R + 1)) for ii in range(max(0, i - R), min(nx, i + R + 1)))
          for i in range(nx)] for j in range(ny)]
    for _ in range(5):                                         # blur -> soft folds
        D = [[sum(D[jj][ii] for jj in range(max(0, j - 1), min(ny, j + 2)) for ii in range(max(0, i - 1), min(nx, i + 2))) /
              (len(range(max(0, j - 1), min(ny, j + 2))) * len(range(max(0, i - 1), min(nx, i + 2)))) for i in range(nx)] for j in range(ny)]
    me = bpy.data.meshes.new('blanket'); bm = bmesh.new(); V = {}
    for j in range(ny):
        for i in range(nx):
            x = x0 + i * step; y = y0 + j * step
            z = max(D[j][i], raw[j][i]) + gap
            if x > -0.77:                                      # off the mattress edge: the quilt hangs down the side
                z = min(z, 0.52 + gap) - (x + 0.77) * 1.6
            V[i, j] = bm.verts.new((x, y, z))
    band = y1 - 0.11
    for j in range(ny - 1):
        for i in range(nx - 1):
            fc = bm.faces.new((V[i, j], V[i + 1, j], V[i + 1, j + 1], V[i, j + 1]))
            fc.material_index = 1 if y0 + (j + 0.5) * step > band else 0
            fc.smooth = True
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('blanket', me); sc.collection.objects.link(ob)
    me.materials.append(MT.matte('#3f6b9a', 0.9)); me.materials.append(MT.matte('#efe4cc', 0.9))
    so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = 0.02; so.offset = 1.0
    sc.frame_set(fr); bpy.context.view_layer.update()
    ctx['objs']['blanket'] = ob
    return ob


def write_cues(ctx, shot, video_f0, cues):
    """cues.txt in the shot folder: '<shot frame>  <video frame>  <what>' (video frame = shot frame + video_f0 - 1)"""
    import os
    d = os.path.join('C:/Users/sisso/maybeville-videos/kit/stories', shot)
    with open(os.path.join(d, 'cues.txt'), 'w', encoding='utf-8') as fh:
        fh.write('# %s sound cues: shot frame, video frame (24 fps, video f1 = 0.00 s), what\n' % shot)
        for what, f in sorted(cues, key=lambda c: c[1]):
            fh.write('%4d  %4d  %6.2fs  %s\n' % (f, f + video_f0 - 1, (f + video_f0 - 2) / 24.0, what))
