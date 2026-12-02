# NORENDER pass: screen positions (1080x1920) of every gold-hand contact -> taps.json
import os, sys, json
os.environ['NORENDER'] = '1'
sys.argv = ['x', '--', '/tmp/d', '1', '0']
__file__ = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0] if False else __import__('inspect').getfile(lambda: 0))), 'scene_tap.py')
exec(open(__file__).read())
from bpy_extras.object_utils import world_to_camera_view
out = {}
for f in range(39, 889):
    CONTACTS.clear(); apply_frame(f); bpy.context.view_layer.update()
    pts = []
    for p in CONTACTS:
        v = world_to_camera_view(sc, cam, p)
        if 0.05 < v.x < 0.95 and 0.05 < v.y < 0.95 and v.z > 0: pts.append([int(v.x * 1080), int((1 - v.y) * 1920)])
    if pts: out[f] = pts
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'taps.json'), 'w'))
print('contact frames', len(out))
