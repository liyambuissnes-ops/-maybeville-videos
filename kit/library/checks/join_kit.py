"""join out/kitparts/*.blend into one kit file: People scene + one scene per move"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
out, parts, clips = a[0], a[1], a[2:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(parts, '_people.blend'))
for c in clips:
    f = os.path.join(parts, c + '.blend')
    if not os.path.exists(f):
        print('KIT missing', c); continue
    with bpy.data.libraries.load(f, link=False) as (src, dst):
        dst.scenes = [c]
    for t in list(bpy.data.texts):
        if t.name.startswith('kit_faces.py.'): bpy.data.texts.remove(t)
txt = bpy.data.texts.get('kit_faces.py')
if txt is None:
    with bpy.data.libraries.load(os.path.join(parts, clips[0] + '.blend'), link=False) as (src, dst):
        dst.texts = ['kit_faces.py']
    txt = bpy.data.texts['kit_faces.py']
txt.use_module = True; txt.use_fake_user = True
rd_keep = True
rd = bpy.data.texts.new('READ_ME'); rd.use_fake_user = True
rd.from_string('''MAYBEVILLE KIT
- Scene "People": every body kind (grandpa, grandma, dad, mom, teen, sister, boy, toddler, baby).
- Moves: one scene per move (wave, walk, door ...). Press Space to play.
- Rooms: room_<name>_day / room_<name>_night (22 rooms).
- Props: props_lights, props_furniture, props_decor, props_small. More props live inside the rooms.
- Pick any of them in the Scene menu (top right).
- Scenes "holding" and "twist": people holding a mug, phone, bag, bottle, plate; palms down / in / up.
- Every person has TWIST bones (upperarm_twist_01, lowerarm_twist_01, thigh_twist_01 - they move by themselves,
  following the hand / limb twist) and HOLD sockets hand_prop_l / hand_prop_r: parent any item to them.
  Helpers: pose.grip, pose.hand_orient, pose.twist, motions.hold_item (see D:/Maybevillevideos/kit_characters/README.txt).
- Dec 8 moves: phone, eat, read, laptop, brush, stir, boxcarry, catch, dance, cheer, facepalm, think, sneak, slip.
- Scene "props_hand": book, laptop, bowl, spoon, wooden spoon, toothbrush, box, ball, sandwich, ice cream, apple,
  gift, backpack, umbrella (props3.py). Scene "faces": every expression in turn - the timeline markers are the names.
- Faces (expressions, blinks, eyes) need Python: when Blender shows "Auto-run disabled", click Allow Execution, or
  Preferences > Save & Load > Auto Run Python Scripts.
- Built from C:/Users/sisso/maybeville-videos/kit/library (people.py, pose.py, motions.py). Rebuild: sh checks/build_kit.sh OUT.blend
''')
if bpy.context.window: bpy.context.window.scene = bpy.data.scenes['People']   # background: People is already the open scene
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('KIT saved', out, 'scenes', len(bpy.data.scenes), [s.name for s in bpy.data.scenes][:60])
