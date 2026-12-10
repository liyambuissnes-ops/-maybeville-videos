"""Items test (Dec 10, step 4 A): tablet_hold. Grandma on the sofa looks at photos on a tablet held in both hands."""
STORY = dict(
    frames=72, samples=12, room='living', variant='day',
    props=[dict(fn='IT.tablet3', name='tablet', at='#table')],
    cast=[dict(id='gma', kind='grandma', hair='bun', outfit='cardigan', skin='light', hair_col='white', glasses=True,
               colors=dict(top='#c47a9a', bottom='#4d5d73'), at='#seat_3')],
    beats=[dict(f=-6, who='gma', do='sit_chair', seat_world='#seat_3', dur=2),
           dict(f=1, who='gma', do='tablet_hold', until=72, tablet='@tablet')],
    screens=[dict(on='tablet', kind='photos', f=1, images=['gma'], mode='one')],
)
