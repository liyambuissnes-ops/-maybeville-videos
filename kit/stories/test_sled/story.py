"""Handling test (Dec 10, step 3): sled_pull. Dad tows the kid on a sled across the snowy backyard."""
STORY = dict(
    frames=120, samples=12, room='backyard_snow', variant='snow', drop=['sled'],   # the yard's own sled
    props=[dict(fn='RI.sled3', name='sled', at=(2.6, 0.9, 0.02))],
    cast=[dict(id='dad', kind='man', hair='short', outfit='puffer', skin='light', hair_col='brown', wear=['beanie', 'scarf'],
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at=(2.0, 0.9), yaw=90),
          dict(id='kid', kind='kid', hair='short', outfit='hoodie', skin='light', hair_col='brown', wear=['beanie'],
               colors=dict(top='#2f6b9a', bottom='#3a4a5a'), at=(2.6, 0.9), yaw=90)],
    beats=[dict(f=1, who=['dad', 'kid'], do='sled_pull', until=116, sled='@sled', path=[(2.0, 0.9), (-0.4, 1.3), (-2.2, 1.0)], rope=0.8)],
    camera=dict(start=(2.2, -3.8, 1.5), end=(-0.3, -3.8, 1.5), aim=(2.2, 1.0, 0.55), aim_end=(-0.4, 1.1, 0.55), lens=24),
)
