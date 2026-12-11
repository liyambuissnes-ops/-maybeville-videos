"""Walk smoothness check (Dec 11): man, woman and kid each walk a path with a turn in the park.
Scan every frame (bug_check -Step 1): any POP = a jerky step / foot slide / turn snap."""
STORY = dict(
    frames=150, samples=8, room='park', variant='sun',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='tan', hair_col='brown',
               colors=dict(top='#3f6a8a', bottom='#4a4038'), at=(1.6, 0.4), yaw=90),
          dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73'), at=(1.4, 1.6), yaw=90),
          dict(id='kid', kind='kid', hair='short', outfit='tshirt', skin='light', hair_col='brown',
               colors=dict(top='mustard', bottom='navy'), at=(1.4, 2.8), yaw=90)],
    beats=[dict(f=1, who='dad', do='walk', until=140, path=[(1.6, 0.4), (-0.6, 0.4), (-1.4, -0.8)]),
           dict(f=6, who='mom', do='walk', until=140, path=[(1.4, 1.6), (-0.8, 1.6), (-1.8, 2.6)]),
           dict(f=10, who='kid', do='walk', until=140, path=[(1.4, 2.8), (-0.4, 2.8), (-0.4, 3.8)])],
)
