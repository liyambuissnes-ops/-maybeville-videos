"""Acting test (Dec 10, step 4 E): goodbye_at_door. Grandma hugs the girl, takes her suitcase, walks out the door."""
STORY = dict(
    frames=200, samples=12, room='living', variant='day',
    props=[dict(fn='IT.suitcase3', name='case', at='#door_1+0.6,0.45,0', col='#c47a9a')],
    cast=[dict(id='gma', kind='grandma', hair='bun', outfit='cardigan', skin='light', hair_col='white',
               colors=dict(top='#7a9a6a', bottom='#4d5d73'), at='#pair_a'),
          dict(id='girl', kind='kid', hair='pigtails', outfit='dress', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#e9c46a'), at='#pair_b')],
    beats=[dict(f=4, who=['gma', 'girl'], do='goodbye_at_door', door='#door_1', out='#door_1.out', bag='@case')],
)
