"""Add captions + top-left label to rendered frames and export a 1080x1920 MP4, using only Blender (no ffmpeg/Python).
Run:  blender -b -P tools\\finish_clip.py -- FRAMES_DIR START END TEXT.json OUT.mp4
TEXT.json:
{
  "captions": [{"text": "your dad had a whistle.", "start": 1, "end": 56, "gold": false}, ...],   # frames relative to START=1
  "label":    {"title": "TIMES HE WHISTLED", "counts": [[1, "0"], [40, "1"]], "sub": "YOU'RE 6"},
  "brand":    "MAYBEVILLE"
}
Positions follow the Shorts safe zone in the skill: captions centred on x=540, y~1255; label at x>=60, y 260-480."""
import sys, os, json
import bpy

a = sys.argv[sys.argv.index('--') + 1:]
FR, S, E, TXT, OUT = os.path.abspath(a[0]), int(a[1]), int(a[2]), a[3], os.path.abspath(a[4])
AUDIO = os.path.abspath(a[5]) if len(a) > 5 else None   # optional WAV mixed into the MP4
spec = json.load(open(TXT, encoding='utf-8'))
N = E - S + 1
W, H = 1080, 1920
F_ITAL = 'C:/Windows/Fonts/georgiai.ttf'
F_SERIF = 'C:/Windows/Fonts/georgia.ttf'
F_SANS = 'C:/Windows/Fonts/segoeuib.ttf'
GOLD = (0.95, 0.76, 0.38, 1)
WHITE = (1, 1, 1, 1)

sc = bpy.context.scene
sc.sequence_editor_create()
ed = sc.sequence_editor
strips = ed.strips if hasattr(ed, 'strips') else ed.sequences
files = [os.path.join(FR, 'f_%04d.png' % f) for f in range(S, E + 1)]
try:
    st = strips.new_image('frames', files[0], 1, 1, fit_method='FIT')
except TypeError:
    st = strips.new_image('frames', files[0], 1, 1)
for p in files[1:]:
    st.elements.append(os.path.basename(p))
_im = bpy.data.images.load(files[0])
_sx = W / _im.size[0]
bpy.data.images.remove(_im)
try:
    if hasattr(st, 'fit_method'):
        st.fit_method = 'ORIGINAL'
    st.transform.scale_x = st.transform.scale_y = _sx   # upscale 540x960 -> 1080x1920
except Exception as ex:
    print('SCALE failed', ex)

_fonts = {}


def font(path):
    if path not in _fonts:
        _fonts[path] = bpy.data.fonts.load(path, check_existing=True)
    return _fonts[path]


ch = [2]


def add_text(body, f0, f1, x, y, size, fpath, color=WHITE, align='LEFT', shadow=True):
    f0 = max(1, f0); f1 = min(N, f1)
    if f1 < f0:
        return
    try:
        t = strips.new_effect('t', 'TEXT', ch[0], f0, length=f1 - f0 + 1)
    except TypeError:
        t = strips.new_effect('t', 'TEXT', ch[0], f0, frame_end=f1 + 1)
    ch[0] += 1
    t.text = body
    t.font_size = size
    t.color = color
    t.font = font(fpath)
    t.location = (x, y)
    if align == 'CENTER':
        try:
            t.wrap_width = 760 / W     # skill: caption lines <= 760 px, centred on x = 540
        except Exception:
            pass
    for k, v in (('anchor_x', align), ('anchor_y', 'CENTER'), ('alignment_x', align), ('align_x', align)):
        try:
            setattr(t, k, v)
        except Exception:
            pass
    if shadow:
        t.use_shadow = True
        t.shadow_color = (0, 0, 0, 0.55)
        for k, v in (('shadow_blur', 0.35), ('shadow_offset', 0.03)):
            try:
                setattr(t, k, v)
            except Exception:
                pass
    t.blend_type = 'ALPHA_OVER'
    return t


# captions: centred on x = 0.5, y = 1255 px from the top
for c in spec.get('captions', []):
    add_text(c['text'], c['start'], c['end'], 0.5, 1 - 1255 / H, 50 if not c.get("gold") else 60,
             F_ITAL, GOLD if c.get('gold') else WHITE, 'CENTER')
# optional top title (013): {"title": {"lines": ["What your mom did", "after she turned", "off the *light*"], "start": 1,
# "end": 72, "size": 66, "y": 340}}; *word* = yellow. Each line is centred on x = 540 (segments measured with blf).
tt = spec.get('title')
if tt:
    import blf
    YEL = (0.98, 0.83, 0.25, 1)
    sz = tt.get('size', 66); y0 = tt.get('y', 340); gap = tt.get('gap', int(sz * 1.18))
    fid = blf.load(F_SERIF)
    for i, line in enumerate(tt['lines']):
        segs = [(s, k % 2 == 1) for k, s in enumerate(line.split('*')) if s]
        try:
            blf.size(fid, sz); ws = [blf.dimensions(fid, s)[0] for s, _ in segs]
        except Exception:
            ws = [len(s) * sz * 0.5 for s, _ in segs]
        x = W / 2 - sum(ws) / 2
        for (s, yel), w_ in zip(segs, ws):
            add_text(s, tt.get('start', 1), tt.get('end', 72), x / W, 1 - (y0 + i * gap) / H, sz, F_SERIF,
                     YEL if yel else WHITE, 'LEFT')
            x += w_
# label (top-left, inside the safe zone)
lb = spec.get('label')
LX = 64 / W
if spec.get('brand'):
    add_text(spec['brand'], 1, N, LX, 1 - 262 / H, 24, F_SANS, GOLD)
if lb:
    add_text(lb['title'], 1, N, LX, 1 - 300 / H, 26, F_SANS)
    cs = lb['counts'] + [[N + 1, '']]
    for (fa, va), (fb, _) in zip(cs, cs[1:]):
        add_text(str(va), fa, fb - 1, LX, 1 - 352 / H, 72, F_SERIF)
    y_ = 412
    if lb.get('date'):                       # e.g. "SAT AUG 12 • 5:43 PM" (gold, like the reel)
        add_text(lb['date'], 1, N, LX, 1 - y_ / H, 22, F_SANS, GOLD); y_ += 34
    if lb.get('sub'):
        add_text(lb['sub'], 1, N, LX, 1 - y_ / H, 22, F_SANS, GOLD if lb.get('date') else WHITE)
    if lb.get('subs'):                       # a sub line that changes: [[frame, "YOU'RE 5"], [121, "YOU'RE 7"], ...]
        ss = lb['subs'] + [[N + 1, '']]
        for (fa, va), (fb, _) in zip(ss, ss[1:]):
            add_text(str(va), fa, fb - 1, LX, 1 - y_ / H, 22, F_SANS, GOLD if lb.get('date') else WHITE)

sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, N
r = sc.render
if hasattr(r.image_settings, 'media_type'):
    r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format = 'MPEG4'
r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'HIGH'
r.ffmpeg.audio_codec = 'NONE'
if AUDIO:
    snd = strips.new_sound('audio', AUDIO, ch[0] + 1, 1)
    r.ffmpeg.audio_codec = 'AAC'
    r.ffmpeg.audio_bitrate = 192
    r.ffmpeg.audio_channels = 'STEREO'
    r.ffmpeg.audio_mixrate = 48000
try:
    sc.view_settings.view_transform = 'Standard'
except Exception:
    pass
r.filepath = OUT
bpy.ops.render.render(animation=True)
d = os.path.dirname(OUT); base = os.path.splitext(os.path.basename(OUT))[0]
for fn in os.listdir(d):
    if fn.startswith(base) and fn.endswith('.mp4') and os.path.join(d, fn) != OUT:
        os.replace(os.path.join(d, fn), OUT)
# one still with the overlay for checking (frame 50)
sc.frame_set(min(50, N))
if hasattr(r.image_settings, 'media_type'):
    r.image_settings.media_type = 'IMAGE'
r.image_settings.file_format = 'PNG'
r.filepath = os.path.join(d, base + '_check.png')
bpy.ops.render.render(write_still=True)
print('MADE', OUT)
