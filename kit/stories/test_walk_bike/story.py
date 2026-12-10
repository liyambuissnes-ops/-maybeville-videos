"""Handling test (Dec 10, step 3): walk_bike. A teen walks the bike along the sidewalk by the handlebars."""
STORY = dict(
    frames=96, samples=12, room='street', variant='sun',
    props=[dict(fn='RI.bike3', name='bike', at=(2.0, 1.45, 0.12), paint='#2f6b9a')],
    cast=[dict(id='teen', kind='teen', hair='curly', outfit='hoodie', skin='brown', hair_col='black',
               colors=dict(top='#e9c46a', bottom='#3a4a5a'), at=(2.0, 1.85), yaw=90)],
    beats=[dict(f=1, who='teen', do='walk_bike', until=92, bike='@bike', path=[(2.0, 1.45), (-1.4, 1.5)], side='r')],
    camera=dict(start=(1.4, -2.3, 1.15), end=(-0.9, -2.3, 1.15), aim=(1.6, 1.6, 0.85), aim_end=(-0.9, 1.6, 0.85), lens=30),
)
