"""TEST ONLY (Liyams, Dec 11): section 1 from mom's eyes, peeking under the bed with the flashlight. Same scene as 011_s1."""
import os, runpy
_s1 = runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '011_s1', 'story.py'))
MOM, KID, extra, per_frame = _s1['MOM'], _s1['KID'], _s1['extra'], _s1['per_frame']
STORY = dict(_s1['STORY'], camera=dict(shots=[dict(f=1, start=(-0.68, 0.42, 0.11), aim=(-1.4, 0.2, 0.04), lens=20, fstop=4.0)]))
