"""Handling test (Dec 9): phone_type. A teen on the sofa types with both thumbs (other hand on the far edge); insert."""
STORY = dict(
    frames=48, samples=12, room='living', variant='day',
    props=[dict(fn='P.phone', name='phone', at='#seat_3', case='#c4532f')],
    screens=[dict(on='phone', kind='chat', name='Mom', msgs=[dict(me=False, text='dinner at 7?'), dict(me=True, text='yes!! can Sam come')],
                  draft='omw home', typing=False)],
    cast=[dict(id='teen', kind='teen', hair='ponytail', outfit='hoodie', skin='tan', hair_col='dark_brown',
               colors=dict(top='#3f6b9a', bottom='#2a3550'), at='#seat_2')],
    beats=[dict(f=-40, who='teen', do='sit_chair', seat_world='#seat_2', dur=2),
           dict(f=-24, who='teen', do='phone_type', until=200, phone='@phone'),
           dict(f=1, who='teen', do='expr', name='smile')],
    camera=dict(shots=[dict(f=1, on='teen', size='medium'), dict(f=25, insert='phone')]),
)
