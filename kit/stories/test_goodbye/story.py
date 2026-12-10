"""Acting test (Dec 10, step 4 E): walk_to + look_back + wave_goodbye. Dad walks off down the sidewalk and looks
back; the kid at the gate waves slowly."""
STORY = dict(
    frames=120, samples=12, room='street', variant='sun',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='brown', hair_col='black',
               colors=dict(top='#7a3a4a', bottom='#3a4a5a'), at=(1.4, 1.7), yaw=90),
          dict(id='kid', kind='kid', hair='curly', outfit='pajamas', skin='brown', hair_col='black',
               colors=dict(pj1='#9fc4d8', pj2='#ffffff'), at=(1.9, 2.1), yaw=-30)],
    beats=[dict(f=1, who='dad', do='look_back', until=110, path=[(1.4, 1.7), (-1.6, 1.65)], at='^kid'),
           dict(f=20, who='kid', do='wave_goodbye', side='r')],
    camera=dict(start=(2.6, -1.8, 1.3), aim=(0.4, 1.8, 1.0), lens=26),
)


def extra(ctx):
    for k in ('dad', 'kid'):
        ctx['cast'][k].arm.location.z = 0.12
