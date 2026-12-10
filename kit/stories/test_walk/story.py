"""Gait check (Dec 9): a plain walk across the park, for the JCHECK pop scan of motions.walk."""
STORY = dict(
    frames=96, samples=12, room='park', variant='sun',
    cast=[dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73'), at=(1.4, 1.6), yaw=90)],
    beats=[dict(f=1, who='mom', do='walk', until=90, path=[(1.4, 1.6), (-1.6, 1.9)])],
)
