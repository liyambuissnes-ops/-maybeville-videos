"""Handling test (Dec 9): read_bedtime_story. The boy in bed under a blanket, dad on the bed edge reads; sleepy eyes."""
STORY = dict(
    frames=72, samples=12, room='boy_bedroom', variant='night',
    props=[dict(fn='P3.book', name='book', at='#bed_1', col='#c4532f')],
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown', glasses=True,
               colors=dict(top='#7a3a4a', bottom='#3a4a5a'), at='#bed_1'),
          dict(id='boy', kind='kid', hair='short', outfit='pajamas', skin='light', hair_col='brown',
               colors=dict(pj1='#9fc4d8', pj2='#ffffff'), at='#bed_1')],
    beats=[dict(f=1, who=['dad', 'boy'], do='read_bedtime_story', until=72, book='@book',
                bed_top='#bed_1+-0.38,0.1,0', kid_yaw=0, seat='#bed_1+0.12,-0.3,0', seat_yaw=120, turn_at=500)],
    camera=dict(shots=[dict(f=1, on=['dad', 'boy'], size='two')]),
    light=dict(view_k=4.0),
)
