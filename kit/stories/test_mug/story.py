"""Items test (Dec 10, step 4 A): hold_warm + blow_on_drink. Mom at the kitchen table, both hands round her tea."""
STORY = dict(
    frames=120, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='P.mug', name='mug', at='#table+0.3,0.08,0', col='#e9c46a')],
    cast=[dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='auburn',
               colors=dict(top='#7a9a6a', bottom='#4d5d73', accent='#efe4cf'), at='#seat_1')],
    beats=[dict(f=-6, who='mom', do='sit_chair', seat_world='#seat_1', dur=2),
           dict(f=1, who='mom', do='hold_warm', until=66, mug='@mug'),
           dict(f=70, who='mom', do='blow_on_drink', mug='@mug')],
    camera=dict(start=(0.9, -1.7, 1.25), aim=(-0.05, -0.5, 0.95), lens=34),
)
