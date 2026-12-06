"""export every cast character as its own rigged FBX (body + skeleton, rest pose) for mocap / other animation tools.
blender -b --factory-startup -P checks/export_fbx.py -- OUT_DIR"""
import sys, os, re
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, LIB)
import bpy
A_ = sys.argv[sys.argv.index('--') + 1:]; out = A_[0]; os.makedirs(out, exist_ok=True)
ONLY = int(A_[1]) if len(A_) > 1 else None   # one character per Blender run (material caches)
src = open(os.path.join(LIB, 'checks', 'lineup.py'), encoding='utf-8').read()
CAST = eval(re.search(r'CAST = (\[.*?\n\])', src, re.S).group(1))
for i_, c in enumerate(CAST):
    if ONLY is not None and i_ != ONLY:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import importlib, people as PP, faces as F
    importlib.reload(F); importlib.reload(PP)
    c = dict(c); c.setdefault('expr', 'soft')
    p = PP.build_person(loc=(0, 0, 0), yaw_deg=0, **c)
    for pb in p.arm.pose.bones:                      # clean rest pose (bind pose) for retargeting
        pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    # FBX can't carry the layered face shader: flatten skin + eyes + mouth into ONE texture on a plain material
    import numpy as np
    def px(img):
        a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(-1, 4)
    fc = p.face; out_ = px(fc['base'].image).copy()
    for lay in (fc['eyes'].image, fc['mouth'].image):
        l = px(lay); al = l[:, 3:4]
        out_[:, :3] = out_[:, :3] * (1 - al) + l[:, :3] * al
    out_[:, 3] = 1.0
    W_, H_ = fc['base'].image.size
    flat = bpy.data.images.new(c['name'] + '_face_flat', W_, H_); flat.pixels.foreach_set(out_.ravel())
    fm = bpy.data.materials.new(c['name'] + '_face'); fm.use_nodes = True
    tx = fm.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = flat
    fm.node_tree.links.new(tx.outputs['Color'], fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.75
    p.head.data.materials.clear(); p.head.data.materials.append(fm)
    for ob in list(bpy.data.objects):
        ob.select_set(ob.type in ('ARMATURE', 'MESH'))
    for im in bpy.data.images:                        # face / cloth textures go out as PNG files next to the FBX
        if im.packed_file or im.is_dirty or im.source == 'GENERATED':
            try:
                im.filepath_raw = os.path.join(out, 'textures', im.name + '.png'); im.file_format = 'PNG'
                os.makedirs(os.path.dirname(im.filepath_raw), exist_ok=True); im.save()
            except Exception as e:
                print('TEX skip', im.name, e)
    f = os.path.join(out, c['name'] + '.fbx')
    bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                             bake_anim=False, path_mode='COPY', embed_textures=True, apply_unit_scale=True, axis_forward='-Y', axis_up='Z')
    print('FBX', c['name'], round(os.path.getsize(f) / 1e6, 2), 'MB', 'bones', len(p.arm.data.bones))
