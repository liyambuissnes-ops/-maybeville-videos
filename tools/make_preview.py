"""Make a preview MP4 + contact sheet from rendered frames, using only Blender (no ffmpeg, no Python install).
Run:  blender -b -P tools\\make_preview.py -- FRAMES_DIR START END OUT_NAME [COLS]
Writes FRAMES_DIR\\..\\OUT_NAME.mp4 and FRAMES_DIR\\..\\OUT_NAME_contact.png (8 frames, evenly spaced).
Frames must be named f_NNNN.png."""
import sys, os
import bpy
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
FR, S, E, NAME = os.path.abspath(a[0]), int(a[1]), int(a[2]), a[3]
COLS = int(a[4]) if len(a) > 4 else 8
OUTDIR = os.path.dirname(FR)
files = [os.path.join(FR, 'f_%04d.png' % f) for f in range(S, E + 1)]
missing = [p for p in files if not os.path.exists(p)]
if missing:
    print('MISSING %d frames, first: %s' % (len(missing), missing[0])); sys.exit(1)

# ---------------- MP4 through the video sequencer
sc = bpy.context.scene
sc.sequence_editor_create()
ed = sc.sequence_editor
strips = ed.strips if hasattr(ed, 'strips') else ed.sequences
st = strips.new_image('frames', files[0], 1, 1)
for p in files[1:]:
    st.elements.append(os.path.basename(p))
img0 = bpy.data.images.load(files[0])
W, H = img0.size
UP = 2 if max(W, H) < 800 else 1          # tiny check frames -> upscale so phones show them properly
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W * UP, H * UP, 100
if hasattr(st, "fit_method"): st.fit_method = "ORIGINAL"
st.transform.scale_x = st.transform.scale_y = UP
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, len(files)
r = sc.render
if hasattr(r.image_settings, 'media_type'):   # Blender 5.x
    r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format = 'MPEG4'
r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'HIGH'
r.ffmpeg.audio_codec = 'NONE'
try:
    sc.view_settings.view_transform = 'Standard'
except Exception:
    pass
mp4 = os.path.join(OUTDIR, NAME + '.mp4')
r.filepath = mp4
bpy.ops.render.render(animation=True)
# Blender may append frame numbers to the name; normalise it
for fn in os.listdir(OUTDIR):
    if fn.startswith(NAME) and fn.endswith('.mp4') and os.path.join(OUTDIR, fn) != mp4:
        os.replace(os.path.join(OUTDIR, fn), mp4)

# phones / in-app players need the index first
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import faststart as _fs; print("FASTSTART", _fs.faststart(mp4))

# ---------------- contact sheet (COLS frames, half size, one row)
n = len(files)
pick = [files[round(i * (n - 1) / (COLS - 1))] for i in range(COLS)] if n >= COLS else files
tw, th = W // 2, H // 2
sheet = np.ones((th, tw * len(pick), 4), dtype=np.float32)
for i, p in enumerate(pick):
    im = bpy.data.images.load(p)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
    sheet[:, i * tw:(i + 1) * tw] = px[::2, ::2][:th, :tw]
    bpy.data.images.remove(im)
out = bpy.data.images.new('sheet', tw * len(pick), th, alpha=True)
out.pixels = sheet.ravel()
png = os.path.join(OUTDIR, NAME + '_contact.png')
out.filepath_raw = png
out.file_format = 'PNG'
out.save()
print('MADE', mp4)
print('MADE', png)
