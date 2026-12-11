"""Screens + portraits (Dec 9, 2026): real readable phone / tablet / laptop / TV screens and real "photos" of kit people.

In a story (kit/stories/README.md):  screens=[dict(on='phone', kind='chat', name='Mom', msgs=[...]), ...]
In code:
  png = screen('chat', name='Mom', msgs=[dict(me=False, text='are you home?', time='11:40 PM'), dict(me=True, text='5 min')],
               typing=False, read='Read 11:42 PM')         -> cached PNG (rendered once, in its own Blender)
  png = portrait(dict(kind='woman', hair='bun', ...), expr='smile', bg='#e9c46a')  -> cached PNG of a kit character
  put_screen(device_root, png, f=1, glow=1.0, scroll=None)  -> shows png on the device's 'screen' part from frame f
  framed_photo(name, loc, rot, coll, person=..., ...) / polaroid(...)  -> props with a portrait in them (walls, fridge)
Kinds: chat, call (mode incoming | active | missed), video_call, lock, voicemail, photos (grid | one), home, tv
(cartoon | game | news), laptop (doc | email). device = phone (400x860), tablet (720x960), laptop (960x600), tv (960x540).
Screens are the only glowing things (emission, slightly dim). No real brand names or logos: apps are invented.
"""
import os, sys, json, hashlib, subprocess, math

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache')
SCREEN_V = 4
SIZES = dict(phone=(400, 860), tablet=(720, 960), laptop=(960, 600), tv=(960, 540), wide=(960, 540), tall=(540, 960), alert=(900, 420))
FONTS = dict(reg='C:/Windows/Fonts/segoeui.ttf', semi='C:/Windows/Fonts/seguisb.ttf', bold='C:/Windows/Fonts/segoeuib.ttf',
             light='C:/Windows/Fonts/segoeuil.ttf', icon='C:/Windows/Fonts/segmdl2.ttf', serif='C:/Windows/Fonts/georgia.ttf')
IC = dict(phone='\ue717', mail='\ue715', camera='\ue722', msg='\ue8bd', home='\ue80f', send='\ue724', photo='\ue91b',
          settings='\ue713', music='\ue8d6', clock='\ue823', map='\ue707', note='\ue70b', mic='\ue720', video='\ue714',
          keypad='\ue75f', speaker='\ue767', back='\ue72b', info='\ue946', play='\ue768', person='\ue77b', cal='\ue787',
          weather='\ue706', cart='\ue7bf', game='\ue7fc', search='\ue721', heart='\ueb51', star='\ue734', hangup='\ue778')


def _key(d):
    return hashlib.sha1(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:12]


def _run(mode, spec, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    js = out + '.json'
    json.dump(spec, open(js, 'w', encoding='utf-8'), default=str)
    import bpy
    r = subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '-P', os.path.abspath(__file__), '--', mode, js, out],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if not os.path.exists(out):
        raise RuntimeError('screens: %s render failed\n%s\n%s' % (mode, r.stdout[-1500:], r.stderr[-800:]))
    return out


def screen(kind, device=None, **content):
    """-> path of a cached PNG for this screen (same content = same file, rendered only once)"""
    device = device or dict(tv='tv', laptop='laptop').get(kind, 'phone')
    spec = dict(kind=kind, device=device, v=SCREEN_V, **content)       # bump SCREEN_V when a layout changes
    out = os.path.join(CACHE, 'screens', '%s_%s_%s.png' % (device, kind, _key(spec)))
    return out if os.path.exists(out) else _run('screen', spec, out)


def portrait(person, expr='smile', bg='#e9c46a', size=(400, 500), framing='head', look=(0, 0), samples=12):
    """-> PNG of kit character(s) (person = a cast-style dict, or a list of them for a group photo).
    framing: head (head + shoulders) | half (waist up). bg: a colour, or 'room' (warm wall + a lamp glow)."""
    spec = dict(person=person, expr=expr, bg=bg, size=list(size), framing=framing, look=list(look), samples=samples, v=4)
    out = os.path.join(CACHE, 'portraits', 'p_%s.png' % _key(spec))
    return out if os.path.exists(out) else _run('portrait', spec, out)


def _img(x):
    """content values may be a PNG path, a person dict (-> portrait) or a colour"""
    if isinstance(x, dict) and 'kind' in x:
        return portrait(x, expr=x.get('expr', 'smile'), bg=x.get('bg', '#e9c46a'))
    if isinstance(x, list) and x and isinstance(x[0], dict):
        return portrait(x, expr=x[0].get('expr', 'smile'), bg=x[0].get('bg', '#e9c46a'), size=(560, 420))
    return x


# ======================================================================= in the scene: put a screen on a device
def screen_mat(name, png, glow=1.0, scroll=None):
    """matte screen: image as emission (slightly dim) + the same image as base colour. scroll=(window, ...) -> a Mapping
    node whose Location Y can be keyed (scroll a tall chat)."""
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    im = bpy.data.images.load(png, check_existing=True)
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; tx.interpolation = 'Cubic'; tx.extension = 'CLIP'
    uv = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'scroll'
    win = 1.0
    if scroll:
        win = min(1.0, scroll)
        mp.inputs['Scale'].default_value[1] = win
    nt.links.new(uv.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], tx.inputs['Vector'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = glow
    bs = nt.nodes.new('ShaderNodeBsdfDiffuse')
    add = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(tx.outputs['Color'], em.inputs['Color']); nt.links.new(tx.outputs['Color'], bs.inputs['Color'])
    nt.links.new(bs.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (0.2, 0.2, 0.2, 1)
    return m


def _screen_part(dev):
    for o in [dev] + list(dev.children_recursive):
        if o.type == 'MESH' and o.name.split('.')[0].endswith('screen'):
            return o
    raise KeyError('no screen part under %s' % dev.name)


_SHOWN = {}


def put_screen(dev, png, f=None, glow=1.0, scroll=None, scroll_frames=None):
    """show png on the device's screen part from frame f (None = always). Each call adds a UV-mapped copy of the screen
    face; earlier copies hide at f. scroll=window fraction (tall image), scroll_frames=(fa, fb): scroll down fa->fb."""
    import bpy
    from mathutils import Vector
    scr = _screen_part(dev)
    lo = Vector([min(v.co[i] for v in scr.data.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in scr.data.vertices) for i in range(3)])
    d = hi - lo; thin = min(range(3), key=lambda i: d[i])
    ax_u, ax_v = (0, 2) if thin == 1 else ((0, 1) if thin == 2 else (1, 2))
    front = lo[thin] - 0.0004 if thin == 1 else hi[thin] + 0.0004    # phones / TVs face -Y; flat screens face +Z
    vs = []
    for (a, b) in ((0, 0), (1, 0), (1, 1), (0, 1)):
        p = [0, 0, 0]; p[thin] = front
        p[ax_u] = lo[ax_u] + d[ax_u] * a; p[ax_v] = lo[ax_v] + d[ax_v] * b
        vs.append(p)
    me = bpy.data.meshes.new(scr.name + '_img'); me.from_pydata(vs, [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new(); [setattr(uvl.data[i], 'uv', uvp) for i, uvp in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    ob = bpy.data.objects.new(scr.name + '_img', me)
    for c in scr.users_collection:
        c.objects.link(ob)
    ob.parent = scr; ob.matrix_parent_inverse.identity()
    mat = screen_mat(scr.name + '_m%d' % len(_SHOWN.get(scr.name, [])), png, glow, scroll)
    me.materials.append(mat)
    scr.hide_render = True
    lst = _SHOWN.setdefault(scr.name, [])
    if f is not None:
        for o_prev in lst:
            o_prev.hide_render = False; o_prev.keyframe_insert('hide_render', frame=f - 1)
            o_prev.hide_render = True; o_prev.keyframe_insert('hide_render', frame=f)
        ob.hide_render = True; ob.keyframe_insert('hide_render', frame=max(0, f - 1))
        ob.hide_render = False; ob.keyframe_insert('hide_render', frame=f)
    lst.append(ob)
    if scroll and scroll < 1.0:
        mp = mat.node_tree.nodes['scroll']; top = 1.0 - scroll
        fa, fb = scroll_frames or (f or 1, (f or 1) + 48)
        mp.inputs['Location'].default_value[1] = top; mp.inputs['Location'].keyframe_insert('default_value', index=1, frame=fa)
        mp.inputs['Location'].default_value[1] = 0.0; mp.inputs['Location'].keyframe_insert('default_value', index=1, frame=fb)
    return ob


def screen_on(dev, kind, f=None, glow=None, **content):
    """build + show in one go. A tall chat scrolls when content has scroll=(fa, fb)."""
    sf = content.pop('scroll', None)
    device = content.pop('device', None) or ('tablet' if 'tablet' in dev.name else 'tv' if 'tv' in dev.name else
                                              'laptop' if 'laptop' in dev.name else 'phone')
    png = screen(kind, device=device, **content)
    win = None
    if sf:
        import bpy
        im = bpy.data.images.load(png, check_existing=True); win = SIZES[device][1] / im.size[1]
    g = glow if glow is not None else dict(tv=1.6, laptop=1.1).get(device, 1.0)
    return put_screen(dev, png, f=f, glow=g, scroll=win, scroll_frames=tuple(sf) if sf else None)


# ======================================================================= props with real photos in them
def framed_photo(name='photo', loc=(0, 0, 0), rot=0, coll=None, person=None, img=None, w=0.22, h=0.28,
                 frame_col='#6a4024', mat_border=True, expr='smile', bg='#e9c46a', stand=False):
    """picture frame (facing -Y) with a portrait of kit people in it. person = cast-style dict or a list (group).
    stand=True: a little standing frame for a shelf / nightstand, else for a wall."""
    import geo as G, mats as MT
    R = G.root(name, loc, rot, coll)
    png = img or portrait(person, expr=expr, bg=bg, size=(400, int(400 * h / w)) if not isinstance(person, list) else (560, int(560 * h / w)))
    fm = MT.solid(frame_col, 0.6) if hasattr(MT, 'solid') else None
    b = 0.022
    for (sx, sz, x, z) in ((w + 2 * b, b, 0, h / 2 + b / 2), (w + 2 * b, b, 0, -h / 2 - b / 2), (b, h, -w / 2 - b / 2, 0), (b, h, w / 2 + b / 2, 0)):
        G.box(R, 'frame', (sx, 0.02, sz), fm, (x, 0, z), bevel=0.004)
    inner_w, inner_h = (w - 0.03, h - 0.03) if mat_border else (w, h)
    if mat_border:
        G.box(R, 'mat', (w, 0.004, h), MT.solid('#f2ead8', 0.9), (0, -0.004, 0))
    _photo_plane(R, name + '_pic', png, inner_w, inner_h, (0, -0.0075, 0))
    if stand:
        G.box(R, 'leg', (0.03, 0.12, 0.012), fm, (0, 0.05, -h / 2 + 0.02), rot=(math.radians(-60), 0, 0))
    return R


def polaroid(name='polaroid', loc=(0, 0, 0), rot=0, coll=None, person=None, img=None, w=0.09, tilt=0.0, expr='grin',
             bg='#9fc4d8', magnet='#c4322a'):
    """polaroid print (white border, thicker at the bottom) for a fridge / cork board, facing -Y. tilt = deg in its plane"""
    import geo as G, mats as MT
    R = G.root(name, loc, rot, coll)
    R.rotation_euler[1] = math.radians(tilt)
    h = w * 1.2
    G.box(R, 'card', (w, 0.0015, h), MT.solid('#f4f1ea', 0.9), (0, 0, 0))
    png = img or portrait(person, expr=expr, bg=bg, size=(400, 400))
    _photo_plane(R, name + '_pic', png, w * 0.86, w * 0.86, (0, -0.0009, h / 2 - w * 0.07 - w * 0.43))
    if magnet:
        G.cyl(R, 'magnet', 0.009, 0.006, MT.solid(magnet, 0.5), (0, -0.003, h / 2 - 0.006), rot=(math.radians(90), 0, 0))
    return R


def _photo_plane(parent, name, png, w, h, loc):
    """matte (non-glowing) picture plane facing -Y"""
    import bpy
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new()
    for i, uvp in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uvl.data[i].uv = uvp
    ob = bpy.data.objects.new(name, me)
    (parent.users_collection[0] if parent.users_collection else bpy.context.scene.collection).objects.link(ob)
    ob.parent = parent; ob.location = loc
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes.get('Principled BSDF'); b.inputs['Roughness'].default_value = 0.8
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(png, check_existing=True)
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    me.materials.append(m)
    return ob


# ======================================================================= subprocess: UI drawing (2D, flat, EEVEE)
class UI:
    """2D layout in pixels (0,0 = top-left). Each element is a flat emission mesh / text; later = on top."""

    def __init__(self, W, H, bg):
        import bpy
        self.bpy = bpy; self.W, self.H = W, H; self.z = 0.0; self.fonts = {}
        sc = bpy.context.scene
        sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = W, H
        sc.render.resolution_percentage = 100; sc.render.film_transparent = False
        try:
            sc.eevee.taa_render_samples = 16
        except Exception:
            pass
        sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
        wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
        wd.node_tree.nodes['Background'].inputs['Color'].default_value = (0, 0, 0, 1)
        cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H) / 100.0
        cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
        cam.location = (W / 200.0, -H / 200.0, 10)
        self.mats = {}
        self.rect(0, 0, W, H, bg)

    def _col(self, h):
        h = h.lstrip('#')
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        return [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c]

    def mat(self, h):
        if h in self.mats:
            return self.mats[h]
        bpy = self.bpy
        m = bpy.data.materials.new(h); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value = self._col(h) + [1]; e.inputs['Strength'].default_value = 1.0
        nt.links.new(e.outputs[0], o.inputs['Surface']); self.mats[h] = m
        return m

    def _ob(self, name, verts, faces, mat, uv=None):
        bpy = self.bpy; self.z += 0.001
        me = bpy.data.meshes.new(name); me.from_pydata([(x / 100.0, -y / 100.0, self.z) for x, y in verts], [], faces)
        if uv:
            ul = me.uv_layers.new()
            for poly in me.polygons:
                for li in poly.loop_indices:
                    ul.data[li].uv = uv[me.loops[li].vertex_index]
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        return ob

    @staticmethod
    def _rr(x, y, w, h, r, n=8):
        r = max(0.0, min(r, w / 2, h / 2)); pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for k in range(n + 1):
                a = math.radians(a0 + 90 * k / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts

    def rect(self, x, y, w, h, col, r=0):
        pts = self._rr(x, y, w, h, r) if r else [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        return self._ob('r', pts, [tuple(range(len(pts)))], self.mat(col))

    def circle(self, cx, cy, r, col, n=48):
        pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        return self._ob('c', pts, [tuple(range(n))], self.mat(col))

    def image(self, png, x, y, w, h, r=0, circle=False, cover=True):
        """picture, cropped to fill (cover) the box; rounded corners or a circle"""
        bpy = self.bpy
        im = bpy.data.images.load(png, check_existing=True); iw, ih = im.size
        ar_b, ar_i = w / h, iw / ih
        su, sv = (ar_b / ar_i, 1.0) if (ar_i > ar_b) == cover else (1.0, ar_i / ar_b)
        if circle:
            n = 48; pts = [(x + w / 2 + w / 2 * math.cos(2 * math.pi * k / n), y + h / 2 + h / 2 * math.sin(2 * math.pi * k / n)) for k in range(n)]
        else:
            pts = self._rr(x, y, w, h, r) if r else [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        uv = [(0.5 + ((px - x) / w - 0.5) * su, 0.5 - ((py - y) / h - 0.5) * sv) for px, py in pts]
        m = bpy.data.materials.new('img'); m.use_nodes = True; nt = m.node_tree
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage')
        t.image = im; nt.links.new(t.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs['Surface'])
        return self._ob('i', pts, [tuple(range(len(pts)))], m, uv=uv)

    def font(self, key):
        if key not in self.fonts:
            self.fonts[key] = self.bpy.data.fonts.load(FONTS.get(key, key), check_existing=True)
        return self.fonts[key]

    def text(self, s, x, y, size, col='#2b2522', font='reg', align='LEFT', width=None, rot=0.0, valign='TOP'):
        """text with its top at y (valign CENTER: centred on y); width = wrap width (px). -> (w, h) in px"""
        bpy = self.bpy; self.z += 0.001
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = self.font(font); cu.size = size / 100.0
        cu.align_x = align; cu.align_y = valign; cu.space_line = 1.05
        if width:
            cu.text_boxes[0].width = width / 100.0
            if align == 'CENTER':
                cu.text_boxes[0].x = -width / 200.0
            elif align == 'RIGHT':
                cu.text_boxes[0].x = -width / 100.0
        ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
        ob.location = (x / 100.0, -y / 100.0, self.z); ob.rotation_euler[2] = math.radians(rot)
        cu.materials.append(self.mat(col))
        bpy.context.view_layer.update()
        return ob.dimensions.x * 100, ob.dimensions.y * 100

    def measure(self, s, size, font='reg', width=None):
        bpy = self.bpy
        cu = bpy.data.curves.new('m', 'FONT'); cu.body = s; cu.font = self.font(font); cu.size = size / 100.0
        cu.align_y = 'TOP'; cu.space_line = 1.05
        if width:
            cu.text_boxes[0].width = width / 100.0
        ob = bpy.data.objects.new('m', cu); bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update(); d = ob.dimensions.x * 100, ob.dimensions.y * 100
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
        return d

    def icon(self, name, cx, cy, size, col='#ffffff', rot=0.0):
        self.text(IC.get(name, name), cx, cy, size, col, 'icon', 'CENTER', valign='CENTER', rot=rot)

    def heart(self, cx, cy, s, col='#e0453a'):
        self.circle(cx - s * 0.25, cy - s * 0.1, s * 0.27, col); self.circle(cx + s * 0.25, cy - s * 0.1, s * 0.27, col)
        self._ob('h', [(cx - s * 0.5, cy - 0.02 * s), (cx + s * 0.5, cy - 0.02 * s), (cx, cy + s * 0.5)], [(0, 1, 2)], self.mat(col))

    def smiley(self, cx, cy, s):
        self.circle(cx, cy, s / 2, '#f6c453')
        for dx in (-0.16, 0.16):
            self.circle(cx + dx * s, cy - 0.1 * s, 0.05 * s, '#5a3a1a')
        pts = [(cx + 0.24 * s * math.cos(math.radians(a)), cy + 0.05 * s + 0.2 * s * math.sin(math.radians(a))) for a in range(10, 171, 16)]
        inner = [(px, py - 0.05 * s) for px, py in reversed(pts)]
        allp = pts + inner
        self._ob('m', allp, [tuple(range(len(allp)))], self.mat('#5a3a1a'))

    def emoji(self, name, cx, cy, s):
        (self.heart if name == 'heart' else self.smiley)(cx, cy, s)

    def avatar(self, cx, cy, r, who=None, img=None, col='#c4532f'):
        if img:
            self.image(img, cx - r, cy - r, 2 * r, 2 * r, circle=True)
        else:
            self.circle(cx, cy, r, col)
            self.text((who or '?')[:1].upper(), cx, cy, r * 1.1, '#ffffff', 'semi', 'CENTER', valign='CENTER')

    def status(self, time='11:42', dark=False):
        c = '#ffffff' if dark else '#2b2522'
        self.text(time, 34, 18, 26, c, 'semi')
        for k in range(4):
            self.rect(self.W - 126 + k * 9, 38 - 6 - k * 4, 6, 8 + k * 4, c)
        self.rect(self.W - 78, 24, 42, 20, c, r=5); self.rect(self.W - 75, 27, 30, 14, '#3f9a5a' if not dark else '#ffffff', r=3)
        self.rect(self.W - 35, 30, 4, 8, c, r=1)

    def save(self, out):
        sc = self.bpy.context.scene; sc.render.filepath = out; sc.render.image_settings.file_format = 'PNG'
        self.bpy.ops.render.render(write_still=True)


# --------------------------------------------------------------------- screen layouts
def _chat(u, c):
    W = u.W
    u.status(c.get('time', '11:42'))
    u.rect(0, 64, W, 96, '#fbf8f2'); u.rect(0, 159, W, 2, '#e3dccd')
    u.icon('back', 30, 112, 28, '#2f6b9a')
    u.avatar(88, 112, 30, c.get('name'), _img(c.get('avatar')), c.get('avatar_col', '#c4532f'))
    u.text(c.get('name', 'Mom'), 132, 86, 30, '#2b2522', 'semi')
    sub = 'typing...' if c.get('typing') else c.get('sub', 'online')
    u.text(sub, 133, 124, 20, '#3f9a5a' if c.get('typing') else '#8a8378')
    y = 186; maxw = int(W * 0.68); fs = c.get('size', 28)
    if c.get('day'):
        tw, _ = u.measure(c['day'], 18, 'semi'); u.rect(W / 2 - tw / 2 - 14, y, tw + 28, 30, '#e8e1d2', r=15)
        u.text(c['day'], W / 2, y + 4, 18, '#6e675c', 'semi', 'CENTER'); y += 46
    for m in c.get('msgs', []):
        me = m.get('me', False)
        if m.get('text') is None and m.get('emoji'):
            s = 72; cx = W - 30 - s / 2 if me else 30 + s / 2
            u.emoji(m['emoji'], cx, y + s / 2, s); y += s + 16; continue
        txt = m.get('text', '')
        tw, th = u.measure(txt, fs)
        wrap = tw > maxw - 36
        tw, th = u.measure(txt, fs, width=maxw - 36) if wrap else (tw, th)
        if wrap:
            tw = maxw - 36
        emo = m.get('emoji'); ew = 40 if emo else 0
        bw, bh = tw + 36 + ew, max(th, fs * 1.1) + 26
        x = W - 22 - bw if me else 22
        u.rect(x, y, bw, bh, '#2f6b9a' if me else '#ffffff', r=24)
        u.text(txt, x + 18, y + 11, fs, '#ffffff' if me else '#2b2522', width=(maxw - 36) if wrap else None)
        if emo:
            u.emoji(emo, x + bw - 30, y + bh / 2, 30)
        y += bh + 6
        if m.get('time'):
            u.text(m['time'], (W - 26) if me else 28, y, 16, '#9a9284', align='RIGHT' if me else 'LEFT'); y += 22
        y += 8
    if c.get('typing'):
        u.rect(22, y, 92, 50, '#ffffff', r=25)
        for k in range(3):
            u.circle(46 + k * 22, y + 25, 6.5, '#9a9284')
        y += 64
    if c.get('read'):
        u.text(c['read'], W - 26, y - 4, 17, '#8a8378', align='RIGHT'); y += 26
    yb = max(u.H, y + 100) - 92                              # input bar
    u.rect(0, yb - 8, W, 100, '#fbf8f2')
    u.rect(20, yb + 6, W - 104, 54, '#ffffff', r=27); u.text(c.get('draft', 'Message'), 44, yb + 17, 22, '#2b2522' if c.get('draft') else '#a89f90')
    u.circle(W - 50, yb + 33, 27, '#2f6b9a'); u.icon('send', W - 50, yb + 33, 24)
    return y + 100


def _call(u, c):
    W, H = u.W, u.H; mode = c.get('mode', 'incoming')
    if mode == 'missed':
        u.status(c.get('time', '11:42'))
        u.text('Recents', 30, 80, 44, '#2b2522', 'bold'); y = 150
        for e in c.get('list', [('Dad', 3, '11:02 PM')]):
            name, n, t = (list(e) + [1, ''])[:3]
            u.rect(30, y + 86, W - 60, 1.5, '#e3dccd')
            u.avatar(62, y + 42, 28, name, None, '#7a8a9a')
            u.text('%s%s' % (name, ' (%d)' % n if n and n > 1 else ''), 106, y + 14, 28, '#d0453a' if n else '#2b2522', 'semi')
            u.text('missed call' if n else 'mobile', 107, y + 50, 19, '#8a8378')
            u.text(t, W - 70, y + 26, 19, '#8a8378', align='RIGHT'); u.icon('info', W - 44, y + 40, 22, '#2f6b9a')
            y += 92
        u.rect(0, H - 96, W, 96, '#fbf8f2')
        for k, ic in enumerate(('star', 'clock', 'person', 'keypad')):
            u.icon(ic, W * (k + 0.5) / 4, H - 50, 30, '#2f6b9a' if ic == 'clock' else '#a89f90')
        return H
    u.rect(0, 0, W, H, '#2a3340'); u.rect(0, H * 0.55, W, H * 0.45, '#232b36')
    u.status(c.get('time', '11:42'), dark=True)
    u.avatar(W / 2, 250, 110, c.get('name'), _img(c.get('avatar')), '#c4532f')
    u.text(c.get('name', 'Mom'), W / 2, 386, 46, '#ffffff', 'semi', 'CENTER')
    u.text(c.get('sub', 'incoming call' if mode == 'incoming' else c.get('timer', '02:14')), W / 2, 450, 24, '#c9d2dc', align='CENTER')
    if mode == 'incoming':
        for cx, col, lab, ic_ in ((W * 0.27, '#d9453a', 'Decline', 'hangup'), (W * 0.73, '#3fa45a', 'Accept', 'phone')):
            u.circle(cx, H - 170, 50, col); u.icon(ic_, cx, H - 170, 42)
            u.text(lab, cx, H - 104, 20, '#ffffff', align='CENTER')
    else:
        for k, (ic, lab) in enumerate((('mic', 'mute'), ('keypad', 'keypad'), ('speaker', 'speaker'))):
            cx = W * (k + 0.5) / 3; u.circle(cx, H - 330, 42, '#3a4554'); u.icon(ic, cx, H - 330, 30)
            u.text(lab, cx, H - 276, 18, '#c9d2dc', align='CENTER')
        u.circle(W / 2, H - 150, 48, '#d9453a'); u.icon('hangup', W / 2, H - 150, 40)
    return H


def _video_call(u, c):
    W, H = u.W, u.H
    img = _img(c.get('who')) or c.get('img')
    if img:
        u.image(img, 0, 0, W, H)
    u.rect(0, 0, W, 130, '#1e242c')
    u.text(c.get('name', 'Mom'), W / 2, 50, 30, '#ffffff', 'semi', 'CENTER'); u.text(c.get('timer', '04:12'), W / 2, 90, 20, '#c9d2dc', align='CENTER')
    me = _img(c.get('me'))
    if me:
        u.rect(W - 152, H - 330, 128, 178, '#ffffff', r=18); u.image(me, W - 148, H - 326, 120, 170, r=15)
    for k, (ic, col) in enumerate((('mic', '#3a4554'), ('phone', '#d9453a'), ('video', '#3a4554'))):
        cx = W * (k + 0.5) / 3; u.circle(cx, H - 90, 38, col); u.icon('hangup' if ic == 'phone' else ic, cx, H - 90, 30)
    return H


def _lock(u, c):
    W, H = u.W, u.H
    wp = _img(c.get('wallpaper'))
    if wp and os.path.exists(str(wp)):
        u.image(wp, 0, 0, W, H)
    else:
        u.rect(0, 0, W, H, c.get('wallpaper', '#2f4f6f')); u.circle(W * 0.8, H * 0.85, W * 0.7, '#3f5f7f'); u.circle(W * 0.1, H * 0.2, W * 0.45, '#36577a')
    u.status(c.get('time', '11:42'), dark=True)
    u.text(c.get('date', 'Tuesday, December 9'), W / 2, 120, 26, '#ffffff', 'semi', 'CENTER')
    u.text(c.get('time', '11:42'), W / 2, 150, 140, '#ffffff', 'light', 'CENTER')
    y = 360
    for n in c.get('notes', []):
        body = n.get('text', '')
        _, th = u.measure(body, 22, width=W - 120)
        h = 96 + th
        u.rect(22, y, W - 44, h, '#e9e6e0', r=22)
        u.rect(40, y + 16, 34, 34, n.get('col', '#3fa45a'), r=9); u.icon(n.get('icon', 'msg'), 57, y + 33, 20)
        u.text(n.get('app', 'MESSAGES').upper(), 84, y + 20, 16, '#6e675c', 'semi')
        u.text(n.get('when', 'now'), W - 40, y + 20, 16, '#6e675c', align='RIGHT')
        u.text(n.get('title', 'Mom'), 40, y + 52, 23, '#2b2522', 'semi')
        u.text(body, 40, y + 52 + 30, 22, '#2b2522', width=W - 120)
        y += h + 34 + 12
    u.rect(W / 2 - 70, H - 26, 140, 7, '#ffffff', r=3.5)
    return H


def _voicemail(u, c):
    W = u.W
    u.status(c.get('time', '11:42')); u.text('Voicemail', 30, 80, 44, '#2b2522', 'bold')
    new = c.get('new', 1)
    u.text('%d new voicemail%s' % (new, '' if new == 1 else 's'), 31, 140, 21, '#d0453a', 'semi'); y = 190
    for e in c.get('list', [('Mom', '0:42', 'Yesterday')]):
        name, dur, when = (list(e) + ['', ''])[:3]
        u.circle(44, y + 30, 7, '#2f6b9a') if y < 200 + 92 * new - 1 else None
        u.text(name, 66, y + 10, 28, '#2b2522', 'semi'); u.text(when, W - 30, y + 16, 19, '#8a8378', align='RIGHT')
        u.text('%s' % dur, 67, y + 48, 19, '#8a8378'); u.rect(30, y + 88, W - 60, 1.5, '#e3dccd')
        y += 96
    if c.get('playing'):
        y += 10; u.rect(30, y, W - 60, 6, '#e3dccd', r=3); u.rect(30, y, (W - 60) * c.get('playing', 0.3), 6, '#2f6b9a', r=3)
        u.circle(W / 2, y + 80, 40, '#2f6b9a'); u.icon('play', W / 2 + 3, y + 80, 30)
    return u.H


def _photos(u, c):
    W, H = u.W, u.H
    u.status(c.get('time', '11:42'))
    imgs = [_img(x) for x in c.get('images', [])]
    if c.get('mode') == 'one':
        u.rect(0, 0, W, H, '#14171b'); u.status(c.get('time', '11:42'), dark=True)
        u.icon('back', 30, 96, 26, '#ffffff'); u.text(c.get('title', 'Dec 9, 2026'), W / 2, 80, 22, '#ffffff', 'semi', 'CENTER')
        im = imgs[0] if imgs else None
        if im and str(im).lower().endswith('.png'):
            u.image(im, 0, 150, W, H - 300, cover=False)
        u.icon('heart', W * 0.5, H - 70, 32, '#ffffff')
        return H
    u.text(c.get('title', 'Recents'), 26, 74, 40, '#2b2522', 'bold'); u.text(c.get('sub', '%d photos' % max(c.get('n', 15), len(imgs))), 27, 126, 19, '#8a8378')
    s = (W - 6) / 3; y0 = 166
    cols = ('#c4532f', '#e9c46a', '#3f7a46', '#2f6b9a', '#9fc4d8', '#c98a62', '#7a3a4a', '#f2b6c4', '#d9bf8f')
    for k in range(c.get('n', 15)):
        r_, q = divmod(k, 3); x = q * (s + 3); y = y0 + r_ * (s + 3)
        if y > H - 100:
            break
        im = imgs[k] if k < len(imgs) else None
        if im and str(im).lower().endswith('.png'):
            u.image(im, x, y, s, s)
        else:
            u.rect(x, y, s, s, im if isinstance(im, str) and im.startswith('#') else cols[k % len(cols)])
    u.rect(0, H - 96, W, 96, '#fbf8f2')
    for k, lab in enumerate(('Library', 'For You', 'Albums', 'Search')):
        u.text(lab, W * (k + 0.5) / 4, H - 52, 18, '#2f6b9a' if k == 0 else '#a89f90', 'semi', 'CENTER')
    return H


APPS = (('Messages', 'msg', '#3fa45a'), ('Phone', 'phone', '#3fa45a'), ('Camera', 'camera', '#5a5f66'), ('Photos', 'photo', '#e9a23a'),
        ('Clock', 'clock', '#2b2522'), ('Weather', 'weather', '#3f8ad9'), ('Maps', 'map', '#4fa86a'), ('Notes', 'note', '#e9c46a'),
        ('Music', 'music', '#d9453a'), ('Calendar', 'cal', '#ffffff'), ('Mail', 'mail', '#2f6b9a'), ('Shop', 'cart', '#c4532f'),
        ('Games', 'game', '#7a3a6a'), ('Settings', 'settings', '#8a8f96'), ('Video', 'video', '#c4322a'), ('Search', 'search', '#3f5f62'))


def _home(u, c):
    W, H = u.W, u.H
    wp = _img(c.get('wallpaper'))
    if wp and os.path.exists(str(wp)):
        u.image(wp, 0, 0, W, H)
    else:
        u.rect(0, 0, W, H, c.get('wallpaper', '#c98a62')); u.circle(W * 0.2, H * 0.3, W * 0.6, '#d9a070'); u.circle(W, H, W * 0.8, '#b8734a')
    u.status(c.get('time', '11:42'), dark=True)
    s = 72; gap = (W - 4 * s) / 5
    for k, (name, ic, col) in enumerate(APPS[:12]):
        r_, q = divmod(k, 4); x = gap + q * (s + gap); y = 110 + r_ * 128
        u.rect(x, y, s, s, col, r=18); u.icon(ic, x + s / 2, y + s / 2, 34, '#c4322a' if col == '#ffffff' else '#ffffff')
        u.text(name, x + s / 2, y + s + 8, 16, '#ffffff', 'semi', 'CENTER')
        if name == 'Messages' and c.get('badge'):
            u.circle(x + s - 4, y + 4, 15, '#d9453a'); u.text(str(c['badge']), x + s - 4, y + 4, 17, '#ffffff', 'semi', 'CENTER', valign='CENTER')
    u.rect(16, H - 128, W - 32, 104, '#ffffff', r=32)
    for k, (name, ic, col) in enumerate(APPS[:4]):
        x = gap + k * (s + gap); u.rect(x, H - 112, s, s, col, r=18); u.icon(ic, x + s / 2, H - 112 + s / 2, 34)
    return H


def _tv(u, c):
    W, H = u.W, u.H; k = c.get('show', 'cartoon')
    if k == 'cartoon':
        u.rect(0, 0, W, H, '#8fd0f0'); u.circle(W * 0.82, H * 0.2, 60, '#ffd84a')
        u.circle(W * 0.25, H * 1.25, W * 0.45, '#5fb04a'); u.circle(W * 0.8, H * 1.35, W * 0.5, '#4f9a3e')
        for cx in (0.2, 0.45, 0.7):
            u.circle(W * cx, H * 0.22, 40, '#ffffff'); u.circle(W * cx + 40, H * 0.22, 30, '#ffffff')
        bx, by = W * 0.42, H * 0.62
        u.circle(bx, by, 80, c.get('hero', '#e9573f')); u.circle(bx - 26, by - 20, 20, '#ffffff'); u.circle(bx + 26, by - 20, 20, '#ffffff')
        u.circle(bx - 22, by - 18, 9, '#2b2522'); u.circle(bx + 30, by - 18, 9, '#2b2522'); u.rect(bx - 28, by + 26, 56, 12, '#7a1e1e', r=6)
        u.circle(W * 0.66, H * 0.7, 46, '#f2b6c4'); u.circle(W * 0.66 - 14, H * 0.66, 9, '#2b2522'); u.circle(W * 0.66 + 14, H * 0.66, 9, '#2b2522')
    elif k == 'game':
        u.rect(0, 0, W, H, '#3a3f8a'); u.rect(0, H - 70, W, 70, '#7a4a2a'); u.rect(0, H - 82, W, 14, '#4fb04a')
        for x, y, w in ((140, 330, 160), (420, 250, 200), (700, 330, 160)):
            u.rect(x, y, w, 30, '#c97a3a'); u.rect(x, y, w, 8, '#e9a24a')
        for x in (180, 230, 480, 530, 580, 740):
            u.circle(x, 220 if 420 < x < 640 else 300, 12, '#ffd84a')
        u.rect(300, H - 140, 50, 58, '#d9453a', r=6); u.rect(312, H - 128, 10, 10, '#ffffff'); u.rect(328, H - 128, 10, 10, '#ffffff')
        u.text('SCORE %s' % c.get('score', '04210'), 30, 24, 34, '#ffffff', 'bold'); u.text('x %s' % c.get('lives', 3), W - 40, 24, 34, '#ffffff', 'bold', 'RIGHT')
    else:
        u.rect(0, 0, W, H, '#2f4a6a'); u.rect(0, H * 0.5, W, H * 0.5, '#26405e'); u.rect(W * 0.55, 60, W * 0.38, H * 0.45, '#5f86ad', r=8)
        u.circle(W * 0.3, H * 0.45, 70, '#e3b48a'); u.rect(W * 0.3 - 110, H * 0.45 + 70, 220, 200, '#3a3f4a', r=40)
        u.rect(0, H - 150, W, 64, '#c4322a'); u.text(c.get('tag', 'BREAKING'), 24, H - 140, 30, '#ffffff', 'bold')
        u.rect(0, H - 86, W, 52, '#ffffff'); u.text(c.get('headline', 'Snow day: schools closed tomorrow'), 24, H - 80, 30, '#2b2522', 'semi')
        u.rect(0, H - 34, W, 34, '#1e2a3a'); u.text(c.get('ticker', 'WEATHER  -2 C  ·  SPORTS  4-1  ·  TRAFFIC  CLEAR'), 24, H - 30, 20, '#ffffff')
    return H


def _laptop(u, c):
    W, H = u.W, u.H
    u.rect(0, 0, W, H, '#e8e4dc'); u.rect(0, 0, W, 40, '#d6d0c4')
    for k, col in enumerate(('#d9453a', '#e9a23a', '#3fa45a')):
        u.circle(24 + k * 22, 20, 7, col)
    if c.get('page', 'doc') == 'email':
        u.text('Inbox', 120, 8, 20, '#2b2522', 'semi'); u.rect(0, 40, 300, H - 40, '#f4f1ea')
        for k, (frm, sub) in enumerate(c.get('list', [('Mom', 'Sunday dinner?'), ('School', 'Field trip form'), ('Dad', 'photos from the lake')])):
            y = 56 + k * 84; u.rect(0, y - 8, 300, 82, '#dfe8f0' if k == 0 else '#f4f1ea')
            u.text(frm, 20, y, 22, '#2b2522', 'semi'); u.text(sub, 20, y + 34, 18, '#6e675c')
        u.text(c.get('title', 'Sunday dinner?'), 330, 64, 32, '#2b2522', 'semi')
        u.text(c.get('body', 'Hi sweetheart,\n\nAre you coming home on Sunday? I made your favourite.\n\nLove, Mom'), 330, 120, 22, '#2b2522', width=W - 370)
    else:
        u.rect(W * 0.18, 56, W * 0.64, H - 56, '#ffffff')
        u.text(c.get('title', 'My Hero'), W * 0.24, 90, 34, '#2b2522', 'serif')
        u.text(c.get('body', 'My dad gets up before the sun. He makes my lunch and he never forgets the note.'), W * 0.24, 150, 21, '#2b2522', 'serif', width=W * 0.52)
        for k in range(6):
            u.rect(W * 0.24, 290 + k * 34, W * (0.52 - 0.12 * (k == 5)), 10, '#d8d2c6', r=5)
    return H


def _billboard(u, c):
    """city screens (video 010): mode ad | ad2 | error | off | reconnect | chalk | map. Works on any size."""
    W, H = u.W, u.H; md = c.get('mode', 'ad'); s = min(W, H) / 540.0
    if md in ('ad', 'ad2'):
        bg, fg, acc = c.get('cols', ('#2f7fc4', '#ffffff', '#ffd84a') if md == 'ad' else ('#f0a23a', '#2b2522', '#ffffff'))
        u.rect(0, 0, W, H, bg)
        u.circle(W * 0.78, H * 0.18, 140 * s, acc)
        hx, hy, hw = W * 0.5, H * (0.3 if H > W else 0.3), 150 * s           # friendly robot head
        u.rect(hx - hw / 2, hy - hw * 0.4, hw, hw * 0.8, fg, r=40 * s)
        u.rect(hx - 4 * s, hy - hw * 0.4 - 40 * s, 8 * s, 40 * s, fg); u.circle(hx, hy - hw * 0.4 - 44 * s, 12 * s, acc)
        for ex in (-0.22, 0.22):
            u.circle(hx + hw * ex, hy - 8 * s, 20 * s, bg)
        u.rect(hx - 34 * s, hy + 34 * s, 68 * s, 12 * s, bg, r=6 * s)
        u.text(c.get('brand', 'NOVA AI'), W / 2, H * 0.52, (150 if H > W else 200) * s, fg, 'bold', 'CENTER', width=W * 0.98)
        u.text(c.get('line', 'your whole day, planned.'), W / 2, H * 0.52 + (190 if H > W else 230) * s, (66 if H > W else 80) * s, fg, 'semi', 'CENTER', width=W * 0.98)
    elif md == 'error':
        u.rect(0, 0, W, H, '#14161c'); u.rect(0, 0, W, 10 * s, '#d9453a'); u.rect(0, H - 10 * s, W, 10 * s, '#d9453a')
        u.circle(W / 2, H * 0.24, 70 * s, '#d9453a'); u.text('!', W / 2, H * 0.24, 100 * s, '#ffffff', 'bold', 'CENTER', valign='CENTER')
        u.text(c.get('title', 'AI OFFLINE'), W / 2, H * 0.4, (150 if H > W else 190) * s, '#ffffff', 'bold', 'CENTER', width=W * 0.98)
        u.text(c.get('line', 'ERROR 503  ·  NO RESPONSE'), W / 2, H * 0.4 + (330 if H > W else 210) * s, (52 if H > W else 64) * s, '#ff8a7a', 'semi', 'CENTER', width=W * 0.98)
    elif md == 'off':
        u.rect(0, 0, W, H, '#101317'); u.rect(W * 0.1, H * 0.12, W * 0.08, H * 0.76, '#171b21')
    elif md == 'reconnect':
        u.rect(0, 0, W, H, '#0f1a33')
        u.text('AI IS BACK.', W / 2, H * 0.06, (150 if H > W else 210) * s, '#ffffff', 'bold', 'CENTER', width=W * 0.98)
        u.text('RECONNECT?', W / 2, H * 0.06 + (300 if H > W else 230) * s, (100 if H > W else 130) * s, '#9fc4ff', 'semi', 'CENTER', width=W * 0.98)
        bw, bh, by = (210 if H > W else 300) * s, (120 if H > W else 140) * s, H * 0.68
        u.rect(W / 2 - bw - 30 * s, by, bw, bh, '#3fae5a', r=20 * s); u.text('YES', W / 2 - bw / 2 - 30 * s, by + bh / 2, 96 * s, '#ffffff', 'bold', 'CENTER', valign='CENTER')
        u.rect(W / 2 + 30 * s, by, bw, bh, '#5a6070', r=20 * s); u.text('NO', W / 2 + bw / 2 + 30 * s, by + bh / 2, 96 * s, '#ffffff', 'bold', 'CENTER', valign='CENTER')
    elif md == 'chalk':
        u.rect(0, 0, W, H, '#7a4a2a'); u.rect(16 * s, 16 * s, W - 32 * s, H - 32 * s, '#2f3d36')
        lines = c.get('lines', ['CASH ONLY'])
        n = len(lines); sz = c.get('size', 74) * s
        for k, ln in enumerate(lines):
            u.text(ln, W / 2, H / 2 + (k - (n - 1) / 2) * sz * 1.25, sz, ('#f4efe2', '#f6c453', '#f2b6c4')[k % 3],
                   'C:/Windows/Fonts/segoeprb.ttf', 'CENTER', valign='CENTER')
    elif md == 'alert':                                     # phone-style emergency alert card (video 010)
        u.rect(0, 0, W, H, '#f4f4f6'); u.rect(0, 0, W, 96, '#d9453a')
        u.circle(56, 48, 30, '#ffffff'); u.text('!', 56, 48, 46, '#d9453a', 'bold', 'CENTER', valign='CENTER')
        u.text(c.get('head', 'EMERGENCY ALERT'), 104, 48, 44, '#ffffff', 'bold', valign='CENTER')
        u.text(c.get('title', 'AI HAS DISAPPEARED'), W / 2, 150, 84, '#1e2226', 'bold', 'CENTER', width=W * 0.94)
        u.text(c.get('line', 'Every AI on Earth just went offline.'), W / 2, 290, 46, '#5a6070', 'semi', 'CENTER', width=W * 0.94)
    elif md == 'map':
        u.rect(0, 0, W, H, '#e8e2cf')
        for k in range(7):
            u.rect(0, H * (k + 0.5) / 7, W, 14 * s, '#ffffff'); u.rect(W * (k + 0.5) / 7, 0, 14 * s, H, '#ffffff')
        u.rect(W * 0.6, H * 0.1, W * 0.25, H * 0.25, '#a8d08a'); u.circle(W * 0.3, H * 0.6, 26 * s, '#d9453a')
        u.text(c.get('title', 'CITY MAP'), 24 * s, 20 * s, 40 * s, '#2b2522', 'bold')
    return H


LAYOUTS = dict(chat=_chat, call=_call, video_call=_video_call, lock=_lock, voicemail=_voicemail, photos=_photos,
               home=_home, tv=_tv, laptop=_laptop, billboard=_billboard)


def _render_screen(spec, out):
    import bpy
    W, H = SIZES[spec.get('device', 'phone')]
    kind = spec['kind']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if kind == 'chat':                                       # chats can run long: measure first, then draw at full height
        u = UI(W, H, '#f2ece0'); need = _chat(u, spec)
        if need > H:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            u = UI(W, int(need), '#f2ece0'); _chat(u, spec)
    else:
        u = UI(W, H, '#f2ece0'); LAYOUTS[kind](u, spec)
    u.save(out)


# ======================================================================= subprocess: portrait of kit people
def _render_portrait(spec, out):
    import bpy
    sys.path.insert(0, HERE)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import render_util as RU, people as PP, pose as PO, faces as FA, mats as MT, geo as G
    from palette import CLOTH, HAIR, SKIN, SHOE
    from mathutils import Vector
    W, H = spec['size']
    RU.setup(samples=spec.get('samples', 12), w=W, h=H)
    ppl = spec['person'] if isinstance(spec['person'], list) else [spec['person']]
    tall = dict(baby=0.55, toddler=0.8, kid=1.1, teen=1.55)
    xs = [(i - (len(ppl) - 1) / 2) * 0.46 for i in range(len(ppl))]
    heads = []
    for i, c in enumerate(ppl):
        c = dict(c); pid = c.pop('id', 'p%d' % i); c.pop('bg', None); ex = c.pop('expr', spec.get('expr', 'smile'))
        colors = {k: (CLOTH.get(v, SHOE.get(v, v)) if isinstance(v, str) else v) for k, v in c.pop('colors', {}).items()}
        for k_ in ('at', 'yaw'):
            c.pop(k_, None)
        sk = c.pop('skin', 'light'); hc = c.pop('hair_col', 'brown')
        per = PP.build_person(pid, c.pop('kind', 'man'), c.pop('hair', 'short'), c.pop('outfit', 'tshirt'),
                              skin=SKIN.get(sk, sk), colors=colors, hair_col=HAIR.get(hc, hc), expr=ex,
                              loc=(xs[i], 0, 0), yaw_deg=0, **c)
        PO.relax(per)
        try:
            FA.set_expr(per.face, ex)
            FA.set_gaze(per.face, *spec.get('look', (0, 0)))
        except Exception as e:
            print('face', e)
        bpy.context.view_layer.update()
        heads.append((per.arm.matrix_world @ PO.pb(per, 'Head').head + Vector((0, 0, per.head_r * 1.1)), per.head_r))
    top = max(h[0].z + h[1] * 1.7 for h in heads); low = min(h[0].z for h in heads)
    cx = sum(h[0].x for h in heads) / len(heads)
    half = spec.get('framing') == 'half'
    span_z = (top - low) + (0.75 if half else 0.42)
    span_x = (max(h[0].x for h in heads) - min(h[0].x for h in heads)) + 0.5
    aim_z = top - span_z * 0.48
    lens = 60
    vis_h = max(span_z, span_x * H / W) * 1.08
    dist = vis_h / (2 * math.tan(math.atan(18 / lens)))      # portrait sensor fit: 36 mm on the long side
    if W > H:
        dist = vis_h / (2 * math.tan(math.atan(18 * H / W / lens)))
    cam_loc = Vector((cx, -dist, aim_z + 0.04))
    RU.camera(tuple(cam_loc), (cx, 0, aim_z), lens=lens, fstop=4.0, focus=(cx, 0, aim_z + 0.1))
    bg = spec.get('bg', '#e9c46a')
    if bg == 'room':
        G.box(None, 'wall', (6, 0.1, 4), MT.solid('#c98a62', 0.9), (cx, 0.9, 1.5))
        pass
    else:
        G.box(None, 'wall', (6, 0.1, 4), MT.solid(bg, 0.9), (cx, 0.9, 1.5))
    G.area_light(None, 'key', (cx - 1.2, -1.6, top + 0.8), 110, 1.4, (1.0, 0.9, 0.78), rot=(math.radians(55), 0, math.radians(-35)))
    G.area_light(None, 'fill', (cx + 1.6, -1.2, top), 40, 2.0, (0.8, 0.88, 1.0), rot=(math.radians(70), 0, math.radians(50)))
    RU.world('#8a7360', 0.3)
    RU.render(out)                                           # the kit's own look (faceted, matte) like every video frame


def _main():
    a = sys.argv[sys.argv.index('--') + 1:]
    sys.path.insert(0, HERE)
    if a[0] in ('screen', 'portrait'):
        spec = json.load(open(a[1], encoding='utf-8'))
        (_render_screen if a[0] == 'screen' else _render_portrait)(spec, a[2])
        print('MADE', a[2])
    elif a[0] == 'demo':                                     # every kind once -> cache, for a check sheet
        import bpy
        for kind, kw in DEMO:
            print(kind, screen(kind, **kw))


DEMO = [
    ('chat', dict(name='Mom', msgs=[dict(me=False, text='are you still up?', time='11:38 PM'),
                                    dict(me=True, text='yeah why'), dict(me=False, text='i made too much soup. come get some tomorrow', emoji='heart'),
                                    dict(me=True, text='ok mom'), dict(me=False, emoji='smile')], read='Read 11:42 PM', day='Today')),
    ('chat', dict(name='Dad', msgs=[dict(me=True, text='landed!')], typing=True)),
    ('call', dict(name='Mom', mode='incoming')),
    ('call', dict(name='Dad', mode='active', timer='02:14')),
    ('call', dict(mode='missed', list=[('Dad', 3, '11:02 PM'), ('Mom', 1, '9:40 PM'), ('Grandma', 0, 'Yesterday')])),
    ('lock', dict(time='11:42', notes=[dict(title='Mom', text='did you eat?'), dict(app='Phone', title='Dad', text='Missed call (3)', col='#d9453a', icon='phone')])),
    ('voicemail', dict(new=1, list=[('Mom', '0:42', 'Yesterday'), ('Dentist', '0:18', 'Mon')], playing=0.35)),
    ('photos', dict()),
    ('home', dict(badge=3)),
    ('tv', dict(show='cartoon')), ('tv', dict(show='game')), ('tv', dict(show='news')),
    ('laptop', dict(page='email')), ('laptop', dict(page='doc')),
]


if __name__ == '__main__' and '--' in sys.argv:
    _main()
