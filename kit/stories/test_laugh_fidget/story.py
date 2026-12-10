"""Acting test (Dec 10, step 4 E): laugh_together (dad + grandma) and nervous_fidget (the kid next to them)."""
STORY = dict(
    frames=96, samples=12, room='kitchen_day', variant='day',
    cast=[dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='light', hair_col='brown',
               colors=dict(top='#2f6b9a', bottom='#3a4a5a'), at='#pair_a'),
          dict(id='gma', kind='grandma', hair='bun', outfit='cardigan', skin='light', hair_col='white',
               colors=dict(top='#c47a9a', bottom='#4d5d73'), at='#pair_b'),
          dict(id='kid', kind='kid', hair='bowl', outfit='hoodie', skin='light', hair_col='brown',
               colors=dict(top='#e9c46a', bottom='#3a4a5a'), at='#pair_b+0.5,-0.5,0', yaw=200)],
    beats=[dict(f=1, who=['dad', 'gma'], do='laugh_together', until=90),
           dict(f=1, who='kid', do='nervous_fidget', until=90)],
)
