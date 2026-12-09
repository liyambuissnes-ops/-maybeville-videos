"""Handling test (Dec 9): phone_photo. Mom takes a LANDSCAPE photo of her daughter, both hands, thumb on the shutter;
the screen shows the girl (a real portrait of the kit character)."""
STORY = dict(
    frames=60, samples=12, room='living', variant='golden',
    props=[dict(fn='P.phone', name='phone', at='#pair_a')],
    screens=[dict(on='phone', kind='photos', mode='one', images=['girl'], title='Camera')],
    cast=[dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf'), at='#pair_a'),
          dict(id='girl', kind='kid', hair='pigtails', outfit='dress', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#e9c46a'), at='#pair_b', expr='grin')],
    beats=[dict(f=-2, who='mom', do='turn_to', face='^girl', dur=2), dict(f=-10, who='mom', do='hold_phone', phone='@phone'),
           dict(f=4, who='mom', do='phone_photo', phone='@phone', at='^girl', dur=14, hold=26),
           dict(f=-4, who='girl', do='look_at', target_world='^mom', dur=1),
           dict(f=1, who='girl', do='expr', name='grin')],
    camera=dict(shots=[dict(f=1, on=['mom', 'girl'], size='two')]),
)
