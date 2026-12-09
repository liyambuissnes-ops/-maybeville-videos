"""Handling test (Dec 9): show_phone. A boy on the sofa turns his phone to his dad: screen faces dad's eyes, dad looks."""
STORY = dict(
    frames=60, samples=12, room='living', variant='day',
    props=[dict(fn='P.phone', name='phone', at='#seat_1')],
    screens=[dict(on='phone', kind='photos', mode='one', images=['dad'], title='Today')],
    cast=[dict(id='boy', kind='kid', hair='short', outfit='tshirt', skin='light', hair_col='brown',
               colors=dict(top='#2f6b9a', print='none', bottom='navy'), at='#seat_2'),
          dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown', beard=True,
               colors=dict(top='#3f5f62', bottom='#4d4a44'), at='#seat_3')],
    beats=[dict(f=-40, who='boy', do='sit_chair', seat_world='#seat_2', dur=2),
           dict(f=-40, who='dad', do='sit_chair', seat_world='#seat_3', dur=2),
           dict(f=-20, who='boy', do='hold_phone', phone='@phone'),
           dict(f=2, who=['boy', 'dad'], do='show_phone', phone='@phone', dur=20, hold=20),
           dict(f=1, who='boy', do='expr', name='grin'), dict(f=24, who='dad', do='expr', name='laugh')],
    camera=dict(shots=[dict(f=1, on=['boy', 'dad'], size='two')]),
)
