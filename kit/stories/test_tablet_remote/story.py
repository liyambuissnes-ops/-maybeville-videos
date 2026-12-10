"""Items test (Dec 10, step 4 A): tablet_tap (kid on the loveseat) + point_remote (dad at the TV)."""
STORY = dict(
    frames=96, samples=12, room='living_tv', variant='day',
    props=[dict(fn='IT.tablet3', name='tablet', at='#seat_1+0,0,0.3'), dict(fn='IT.remote3', name='remote', at='#seat_2+0,0,0.3')],
    cast=[dict(id='kid', kind='kid', hair='short', outfit='hoodie', skin='brown', hair_col='black',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#seat_1'),
          dict(id='dad', kind='man', hair='short', outfit='tshirt', skin='brown', hair_col='black',
               colors=dict(top='#7a9a6a', print='none', bottom='#3a4a5a'), at='#seat_2')],
    beats=[dict(f=-6, who='kid', do='sit_chair', seat_world='#seat_1', dur=2),
           dict(f=-6, who='dad', do='sit_chair', seat_world='#seat_2', dur=2),
           dict(f=1, who='kid', do='tablet_tap', until=96, tablet='@tablet'),
           dict(f=20, who='dad', do='point_remote', remote='@remote', at=(-1.6, 0.6, 0.9))],
    screens=[dict(on='tablet', kind='photos', f=1, images=['kid', ['dad', 'kid']], mode='grid')],
    camera=dict(start=(-0.15, 0.6, 1.2), aim=(1.24, 0.6, 0.82), lens=26),   # in front of the loveseat, facing them
)
