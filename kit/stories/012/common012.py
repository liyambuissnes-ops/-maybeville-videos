"""Video 012 shared pieces (exec'd by every 012 story): cast, room dressing (table, cake, garland), Mom's teal thumbnail,
the camera-thumb for the old photos, and the phone swipe between two photos. Story only, no library change."""
import os, math

ROOT = 'C:/Users/sisso/maybeville-videos/kit/stories/012'
TEAL = '#1fb5a8'
MOM_SKIN = 'light'

TEEN = dict(id='teen', kind='teen', hair='curly', outfit='sweater', skin='tan', hair_col='dark_brown',
            colors=dict(top='#6b2f55', bottom='#2f3a4f', accent='#efe3c8', shoe='#efe3c8'))
KID7 = dict(id='kid', kind='kid', hair='curly', outfit='dress', skin='tan', hair_col='dark_brown',
            colors=dict(top='#f2c94c', bottom='#f2c94c', accent='#ffffff', shoe='#e8475f'))
KID10 = dict(id='kid', kind='kid', hair='curly', outfit='tshirt', skin='tan', hair_col='dark_brown',
             colors=dict(top='#5fb0e8', print='star', print_col='#ffffff', bottom='#39424f', shoe='#efe3c8'))
MOM = dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin=MOM_SKIN, hair_col='brown',
           colors=dict(top='#2f6b6a', bottom='#39424f', accent='#efe4cf', shoe='#5b3b28'))

TABLE = (0.3, 0.15)                   # dining table centre; top at 0.75
CAKE = (0.3, 0.3, 0.75)
SPOT_TEEN = (0.3, 0.72)               # behind the table, facing the room camera (-y)
SPOT_MOM = (0.3, -0.75)               # across the cake, facing the teen
DROP = ['coffee*', 'mug*', 'book_open*', 'fruit*', 'armchair*', 'rug*', 'toy_basket*']


def room_props(candles, lit=True):
    return [dict(fn='P2.dining_table2', name='table', at=TABLE + (0,), w=1.2, d=0.75),
            dict(fn='P.cake', name='cake', at=CAKE, candles=candles, lit=lit, col='#f4b6c2', power=2)]


def garland(G, MT):
    """paper bunting across the back wall, above the window"""
    import bpy
    cols = ['#e8475f', '#f2c94c', '#1fb5a8', '#5fb0e8', '#ffffff', '#9fd6a5']
    y = 1.36; x0, x1 = -1.05, 0.75; n = 13
    for i in range(n):
        t = i / (n - 1); x = x0 + (x1 - x0) * t; z = 2.28 - 0.16 * math.sin(math.pi * t)
        me = bpy.data.meshes.new('flag%d' % i)
        me.from_pydata([(x - 0.06, y, z), (x + 0.06, y, z), (x, y, z - 0.13)], [], [(0, 1, 2)])
        ob = bpy.data.objects.new('garland_flag%d' % i, me); bpy.context.scene.collection.objects.link(ob)
        me.materials.append(MT.matte(cols[i % len(cols)], 0.9))
    G.rod(None, (x0 - 0.1, y + 0.005, 2.3), (x1 + 0.1, y + 0.005, 2.3), 0.003, MT.matte('#f4efe4', 0.9))


def teal_nail(ctx, who='mom'):
    """a teal nail on the right thumb tip (dorsal side), parented to the thumb bone"""
    import bpy
    G, MT = ctx['G'], ctx['MT']; per = ctx['cast'][who]; a = per.arm
    bn = 'thumb_02_r'
    nail = G.ball(None, 'mom_nail', 0.014, MT.matte(TEAL, 0.55), (0, 0, 0), scale=(1.0, 0.45, 1.25), seg=16, rings=8)
    nail.parent = a; nail.parent_type = 'BONE'; nail.parent_bone = bn
    L = a.data.bones[bn].length
    nail.location = (0.0, -L * 0.35, float(os.environ.get('NAIL_Z', '0.008')))   # bone parent: origin at the tail
    return nail


def cam_thumb(G, MT, cam, aim, lens=30, side=1):
    """a big out-of-focus thumb with a teal nail in the top-right corner of a photo camera"""
    from mathutils import Vector
    c = Vector(cam); f = (Vector(aim) - c).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    skin = MT.emission('#e3ab82', 0.9)
    tip = c + f * 0.10 + r * 0.03 * side + u * 0.046
    base = c + f * 0.12 + r * 0.085 * side + u * 0.12
    G.rod(None, tuple(tip), tuple(base), 0.019, skin)
    G.ball(None, 'thumb_tip', 0.019, skin, tuple(tip), seg=24, rings=12)
    nail = tip + (base - tip).normalized() * 0.012 - f * 0.012
    G.ball(None, 'thumb_nail', 0.015, MT.emission(TEAL, 0.9), tuple(nail), scale=(1, 1, 1), seg=20, rings=10)
    G.point_light(None, 'thumb_light', tuple(c - f * 0.05 + u * 0.03), 1.2, (1.0, 0.9, 0.8), 0.05)


def photo_png(age):
    return os.path.join(ROOT, 'photos', 'photo_%s.png' % age)


def wide_png(a, b):
    """[a | b] side by side (same size) -> new PNG, for the swipe"""
    import bpy, numpy as np
    out = os.path.join(ROOT, 'photos', 'wide_%s_%s.png' % (os.path.basename(a)[6:-4], os.path.basename(b)[6:-4]))
    if os.path.exists(out):
        return out
    ia = bpy.data.images.load(a); ib = bpy.data.images.load(b)
    w, h = ia.size
    pa = np.array(ia.pixels[:]).reshape(h, w, 4); pb = np.array(ib.pixels[:]).reshape(h, w, 4)
    gap = np.zeros((h, 16, 4)); gap[..., 3] = 1.0
    pw = np.concatenate([pa, gap, pb], axis=1)
    im = bpy.data.images.new('wide', pw.shape[1], h); im.pixels = pw.ravel().tolist()
    im.filepath_raw = out; im.file_format = 'PNG'; im.save()
    return out


def swipe(dev, a, b, fa, fb, f_on=None):
    """show photo a, then slide to photo b (b comes in from the right) between fa and fb (eased; fa/fb can be outside
    the clip so the swipe crosses a cut). a is the left half of a wide image."""
    import screens as SC
    w = wide_png(a, b)
    ob = SC.put_screen(dev, w, f=f_on)
    mat = ob.data.materials[0]; mp = mat.node_tree.nodes['scroll']
    half = 0.5 - 8 / 1096.0
    mp.inputs['Scale'].default_value[0] = half
    def ease(t):
        t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
    for f in range(int(min(fa, 1)), int(fb) + 2):
        k = ease((f - fa) / float(fb - fa))
        mp.inputs['Location'].default_value[0] = (1.0 - half) * k
        mp.inputs['Location'].keyframe_insert('default_value', index=0, frame=f)
    return ob

# the opening close-up (s1 and the end of s5 = the loop seam): camera at her right side, face left, phone right
CLOSE_CAM = dict(start=(-0.5, 1.0, 1.62), aim=(0.15, 0.45, 1.2), lens=26, fstop=4.0, focus=(0.2, 0.45, 1.25))

# --- Liyams Dec 12: better outfits, wider shots, more party decorations ---
TEEN['colors'] = dict(top='#7b3f6e', bottom='#3d5a80', accent='#f4efe4', shoe='#f4efe4', sole='#d9d2c4')
MOM['colors'] = dict(top='#e9c46a', bottom='#2f3a4f', accent='#f4efe4', shoe='#7a4a2a')
KID7['colors'] = dict(top='#f2c94c', bottom='#f2c94c', accent='#ffffff', shoe='#e8475f', dress_pattern='dots')
KID10['colors'] = dict(top='#5fb0e8', print='star', print_col='#ffffff', bottom='#3d5a80', shoe='#f4efe4')


def party(G, MT):
    """balloon bunches, a second garland, wrapped gifts, paper plates + party hats: matte, no shine"""
    import bpy
    garland(G, MT)
    cols = ['#e8475f', '#f2c94c', '#1fb5a8', '#5fb0e8', '#f4b6c2']
    white = MT.matte('#f4efe4', 0.9)
    # balloon bunches tied at the table's back corners and by the sofa
    for (bx, by, bz), n in (((-0.32, 0.48, 0.75), 3), ((0.92, 0.48, 0.75), 3), ((1.55, 1.1, 0.0), 4)):
        for i in range(n):
            a = i * 2.1 + bx; h = (1.0 if bz > 0 else 1.55) + 0.12 * (i % 2)
            top = (bx + 0.16 * math.cos(a), by + 0.12 * math.sin(a), bz + h)
            G.rod(None, (bx, by, bz), top, 0.0025, white)
            G.ball(None, 'party_balloon', 0.15, MT.matte(cols[(i + n) % len(cols)], 0.6),
                   (top[0], top[1], top[2] + 0.17), scale=(1, 1, 1.18), seg=32, rings=16)
    # a second, lower garland on the right wall over the sofa
    x = 2.08
    for i in range(9):
        t = i / 8.0; y = -0.7 + 1.9 * t; z = 2.05 - 0.12 * math.sin(math.pi * t)
        me = bpy.data.meshes.new('flagr%d' % i)
        me.from_pydata([(x, y - 0.055, z), (x, y + 0.055, z), (x, y, z - 0.12)], [], [(0, 1, 2)])
        ob = bpy.data.objects.new('garland_r%d' % i, me); bpy.context.scene.collection.objects.link(ob)
        me.materials.append(MT.matte(cols[i % len(cols)], 0.9))
    # wrapped gifts on the table end and the floor
    for (gx, gy, gz), s, c in (((0.78, 0.0, 0.75), 0.13, 0), ((-0.15, -0.02, 0.75), 0.1, 2), ((1.15, 0.55, 0.0), 0.22, 3),
                               ((-0.55, 0.65, 0.0), 0.18, 1)):
        G.box(None, 'gift', (s, s, s * 0.8), MT.matte(cols[c], 0.85), (gx, gy, gz + s * 0.4), bevel=0.004)
        G.box(None, 'gift_rib', (s * 1.01, 0.02, s * 0.81), white, (gx, gy, gz + s * 0.4), bevel=0.001)
        G.box(None, 'gift_rib', (0.02, s * 1.01, s * 0.81), white, (gx, gy, gz + s * 0.4), bevel=0.001)
    # paper plates + a cone party hat on the table
    for px in (-0.05, 0.62):
        G.cyl(None, 'plate', 0.09, 0.006, white, (px, -0.05, 0.752), seg=32)
    me = bpy.data.meshes.new('hatm'); import bmesh; bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.05, radius2=0.0, depth=0.14); bm.to_mesh(me); bm.free()
    for hx, c in ((0.0, 3), (0.66, 0)):
        ob = bpy.data.objects.new('party_hat', me); bpy.context.scene.collection.objects.link(ob)
        ob.location = (hx, 0.12, 0.822); me.materials.append(MT.matte(cols[c], 0.85)) if not me.materials else None

# --- Liyams Dec 12: the photos are the whole FAMILY at the cake, Mom is the one missing (she took them) ---
KID7['hair'] = 'pigtails'; KID10['hair'] = 'ponytail'; TEEN['hair'] = 'long'
DAD = dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='tan', hair_col='black', glasses=True,
           colors=dict(tartan_base='#3f6e8c', bottom='#2f3a4f', shoe='#5b3b28'))
GMA = dict(id='gma', kind='grandma', hair='bun', outfit='cardigan', skin='tan', hair_col='#c9c4bd',
           colors=dict(top='#9fd6a5', bottom='#5a4a6a', accent='#f4efe4', shoe='#5b3b28'))
BRO = {4: dict(id='bro', kind='toddler', hair='short', outfit='overalls', skin='tan', hair_col='dark_brown',
               colors=dict(top='#e8475f', bottom='#5fb0e8', shoe='#f4efe4')),
       7: dict(id='bro', kind='kid', hair='short', outfit='tshirt', skin='tan', hair_col='dark_brown',
               colors=dict(top='#e8475f', print='none', bottom='#3d5a80', shoe='#f4efe4')),
       14: dict(id='bro', kind='teen', hair='short', outfit='hoodie', skin='tan', hair_col='dark_brown',
                colors=dict(top='#3f7a46', bottom='#2f3a4f', shoe='#f4efe4'))}
SPOT_DAD = (-0.22, 0.98); SPOT_GMA = (0.82, 0.98); SPOT_BRO = (0.1, 1.16)
PHOTO_CAM = (0.3, -1.15, 1.32); PHOTO_AIM = (0.3, 0.8, 1.13)


def family(bro_age, kid=None):
    c = [dict(DAD, at=SPOT_DAD, yaw=8), dict(GMA, at=SPOT_GMA, yaw=-8), dict(BRO[bro_age], at={4: (-0.12, -0.42), 7: (-0.04, 0.66), 14: SPOT_BRO}[bro_age], yaw=10)]
    return c + ([dict(kid, at=SPOT_TEEN, yaw=0)] if kid else [])


def family_beats():
    return [dict(f=-4, who='dad', do='expr', name='grin'), dict(f=-4, who='gma', do='expr', name='smile'),
            dict(f=-4, who='bro', do='expr', name='joy')]

# hook + loop seam (s1 and the end of s5): she holds the phone out toward us (show_phone to a hidden viewer at the
# camera), puzzled face behind it, the photo readable on the screen
VIEWER = dict(id='viewer', kind='man', hair='short', outfit='tshirt', skin='tan', hair_col='dark_brown', at=(0.34, -0.55), yaw=180)
CLOSE_CAM = dict(start=(0.33, -1.4, 1.45), aim=(0.3, 0.6, 1.12), lens=24, fstop=8.0, focus='^teen')


def hide_person(ctx, pid, f=None):
    per = ctx['cast'][pid]
    for o in [per.arm] + list(per.arm.children_recursive):
        if f is None:
            o.hide_render = True
        else:
            o.hide_render = False; o.keyframe_insert('hide_render', frame=f - 1)
            o.hide_render = True; o.keyframe_insert('hide_render', frame=f)
