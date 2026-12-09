"""009 copy of tools/finish_clip.py + the floating LAST TIME tag (follows TAG.json from scene_009.py).
Run: blender -b -P kit/009/finish_009.py -- FRAMES_DIR START END TEXT.json OUT.mp4 [AUDIO.wav]
TEXT.json extra key: "tag": {"text": "LAST TIME", "start": 1, "end": 120, "fade": 10}
Add captions + top-left label to rendered frames and export a 1080x1920 MP4, using only Blender (no ffmpeg/Python).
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
# label (top-left, inside the safe zone)
lb = spec.get('label')
LX = 64 / W
if spec.get('brand'):
    add_text(spec['brand'], 1, N, LX, 1 - 262 / H, 30 if spec.get('labels') else 24, F_SANS, GOLD)
if lb:
    add_text(lb['title'], 1, N, LX, 1 - 300 / H, 26, F_SANS)
    cs = lb['counts'] + [[N + 1, '']]
    for (fa, va), (fb, _) in zip(cs, cs[1:]):
        add_text(str(va), fa, fb - 1, LX, 1 - 352 / H, 72, F_SERIF)
    y_ = 412 if lb['counts'] else 342
    if lb.get('date'):                       # e.g. "SAT AUG 12 • 5:43 PM" (gold, like the reel)
        add_text(lb['date'], 1, N, LX, 1 - y_ / H, 22, F_SANS, GOLD); y_ += 34
    if lb.get('sub'):
        add_text(lb['sub'], 1, N, LX, 1 - y_ / H, 22, F_SANS, GOLD if lb.get('date') else WHITE)
# Liyams Dec 9: no floating pill; the moment lives in a BIGGER top-left label that changes per section
# "labels": [{"start", "end", "title", "sub", "gold": bool}]  (global frames; brand drawn once above it)
for lab in spec.get('labels', []):
    add_text(lab['title'], lab['start'], lab['end'], LX, 1 - 318 / H, 46, F_SANS, GOLD if lab.get('gold') else WHITE)
    if lab.get('sub'):
        add_text(lab['sub'], lab['start'], lab['end'], LX, 1 - 378 / H, 32, F_SANS, GOLD)


# the floating tag: a soft gold pill over the two of them, moves with them (anchor exported by scene_009.py)
tg = spec.get('tag')
if tg:
    anc = json.load(open(os.path.join(FR, 'tag.json')))
    t = add_text(tg['text'], tg['start'], tg['end'], 0.5, 0.5, tg.get('size', 34), 'C:/Windows/Fonts/georgiab.ttf',
                 (0.24, 0.13, 0.05, 1), 'CENTER', shadow=False)
    for k, v in (('use_box', True), ('box_color', (1.0, 0.84, 0.5, 0.92)), ('box_margin', 0.012), ('box_roundness', 1.0)):
        try:
            setattr(t, k, v)
        except Exception as ex:
            print('TAG attr', k, ex)
    try:
        t.wrap_width = 0
    except Exception:
        pass
    fd = tg.get('fade', 10)
    for f in range(tg['start'], tg['end'] + 1):
        x, y = anc[str(f)] if str(f) in anc else anc[str(min(int(k) for k in anc))]
        bob = 4 * __import__('math').sin(f * 0.12)
        t.location = (x / W, 1 - (y + bob + tg.get('dy', 0)) / H); t.keyframe_insert('location', frame=f)
        al = min(1.0, (f - tg['start'] + 1) / fd, (tg['end'] - f + 1) / fd)
        t.blend_alpha = max(0.0, al); t.keyframe_insert('blend_alpha', frame=f)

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
