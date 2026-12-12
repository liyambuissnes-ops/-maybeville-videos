"""011 thumbnail poster (NOT in the video): section 5's moment from a higher, closer camera. She checks under the bed with
the flashlight; behind her, his eyes are open and he smiles. Rendered at 1080x1920 (frame 20 only)."""
import os, runpy
_s5 = runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '011_s5', 'story.py'))
MOM, TEEN, per_frame = _s5['MOM'], _s5['TEEN'], _s5['per_frame']
STORY = dict(_s5['STORY'])
STORY['beats'] = [b for b in STORY['beats'] if not (b.get('who') == 'kid' and b.get('do') == 'expr')] + [
    dict(f=-4, who='kid', do='expr', eyes='glad', mouth='smile')]
STORY['camera'] = dict(shots=[dict(f=1, start=(0.25, -0.95, 1.45), aim=(-0.85, 0.75, 0.5), lens=26, fstop=5.6)])


def extra(ctx):
    import bpy
    _s5['extra'](ctx)
    bpy.context.scene.render.resolution_percentage = 200
