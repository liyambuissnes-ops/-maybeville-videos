"""011 thumbnail text: big headline + red stakes pill over the poster render, 1080x1920, Blender VSE only.
run: blender -b --factory-startup -P kit/stories/011/thumb_text.py -- POSTER.png OUT.png"""
import sys, bpy
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.frame_start = sc.frame_end = 1; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
se = sc.sequence_editor_create()
strips = se.strips if hasattr(se, 'strips') else se.sequences
im = strips.new_image('poster', SRC, 1, 1); im.frame_final_duration = 1
try:
    im.transform.scale_x = im.transform.scale_y = 1080 / bpy.data.images.load(SRC).size[0]
except Exception:
    pass
FB = 'C:/Windows/Fonts/arialbd.ttf'


def text(t, y, size, col, ch=2, box=None):
    s = strips.new_effect(t[:20], 'TEXT', ch, 1, length=1)
    s.text = t; s.font_size = size; s.color = col + (1,)
    s.location = (0.5, 1 - y / 1920); s.anchor_x = 'CENTER'; s.anchor_y = 'CENTER'
    s.use_shadow = True; s.shadow_color = (0, 0, 0, 0.85)
    try:
        s.use_outline = True; s.outline_color = (0, 0, 0, 1); s.outline_width = 0.12
    except Exception:
        pass
    if box:
        s.use_box = True; s.box_color = box + (1,); s.box_margin = 0.025
    try:
        s.font = bpy.data.fonts.load(FB)
    except Exception:
        pass
    return s


text('SHE CHECKED', 250, 120, (1, 1, 1), 2)
text('EVERY NIGHT.', 390, 132, (1.0, 0.83, 0.2), 3)
text('HE KNEW.', 1760, 64, (1, 1, 1), 4, box=(0.78, 0.13, 0.12))
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('THUMB', OUT)
