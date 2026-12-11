"""PNG frames -> 1080x1920 H.264 MP4 using only Blender's sequencer (no ffmpeg needed).
  blender -b --factory-startup -P kit/maps/encode_mp4.py -- FRAMES_DIR OUT.mp4"""
import sys, os, glob
import bpy

a = sys.argv[sys.argv.index('--') + 1:]
FR, OUT = os.path.abspath(a[0]), os.path.abspath(a[1])
files = sorted(glob.glob(os.path.join(FR, 'f_*.png')))
sc = bpy.context.scene
sc.sequence_editor_create(); ed = sc.sequence_editor
strips = ed.strips if hasattr(ed, 'strips') else ed.sequences
st = strips.new_image('frames', files[0], 1, 1)
for f in files[1:]:
    st.elements.append(os.path.basename(f))
st.transform.filter = 'BILINEAR'
im = bpy.data.images.load(files[0]); w, h = im.size
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
if w != 1080:
    st.transform.scale_x = st.transform.scale_y = 1080 / w
sc.frame_start, sc.frame_end = 1, len(files)
sc.render.fps = 24
r = sc.render
if hasattr(r.image_settings, 'media_type'):
    r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'; r.ffmpeg.constant_rate_factor = 'HIGH'; r.ffmpeg.audio_codec = 'NONE'
r.filepath = OUT
bpy.ops.render.render(animation=True)
print('MP4', OUT, len(files), 'frames')
