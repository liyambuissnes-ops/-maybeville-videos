"""Bug-guard test (Dec 10, step 5): dad and mom hug (heads must stay cheek to cheek, never inside)."""
STORY = dict(
    frames=72, samples=12, room='living', variant='day',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown',
               colors=dict(top='#3f6a8a', bottom='#4a4038'), at=(0.165, -1.61), yaw=90),
          dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73'), at=(0.585, -1.61), yaw=-90)],
    beats=[dict(f=6, who=['dad', 'mom'], do='hug', dur=14, hold=40)],
)
