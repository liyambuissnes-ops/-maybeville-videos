"""Bug-guard test (Dec 10, step 5): sleeping kid carried on dad's shoulder while he walks (cheek on shoulder, not in his head)."""
STORY = dict(
    frames=96, samples=12, room='living', variant='night',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown',
               colors=dict(top='#3f6a8a', bottom='#4a4038'), at=(0.9, -1.4), yaw=90),
          dict(id='kid', kind='kid', hair='short', outfit='pajamas', skin='light', hair_col='brown', at=(0.9, -1.0))],
    beats=[dict(f=1, who='dad', do='walk', until=90, path=[(0.9, -1.4), (-0.2, -1.5)]),
           dict(f=1, who=['dad', 'kid'], do='carry_asleep_shoulder', until=96)],
)
