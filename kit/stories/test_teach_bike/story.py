"""Handling test (Dec 10, step 3): teach_bike. Dad jogs beside the kid holding the saddle, lets go, stops and claps."""
STORY = dict(
    frames=120, samples=12, room='street', variant='sun',
    props=[dict(fn='RI.bike3', name='bike', at=(2.6, 1.35, 0.12), paint='#c4532f', s=0.72, training_wheels=False)],
    cast=[dict(id='kid', kind='kid', hair='pigtails', outfit='overalls', skin='light', hair_col='auburn',
               colors=dict(top='#f2b6c4', bottom='#2f6b9a'), at=(2.6, 1.35), yaw=90),
          dict(id='dad', kind='man', hair='short', outfit='tshirt', skin='light', hair_col='brown',
               colors=dict(top='#2f6b9a', print='none', bottom='#3a4a5a'), at=(2.4, 1.85), yaw=90)],
    beats=[dict(f=1, who=['dad', 'kid'], do='teach_bike', until=120, bike='@bike', path=[(2.6, 1.35), (-2.4, 1.4)],
                let_go=56, side='r')],
    camera=dict(start=(1.8, -2.5, 1.2), end=(-1.0, -2.5, 1.2), aim=(2.0, 1.6, 0.8), aim_end=(-1.2, 1.6, 0.8), lens=28),
)
