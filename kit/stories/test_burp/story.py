"""Handling test (Dec 9): burp_on_shoulder. Dad holds the baby upright on his shoulder and pats the back."""
STORY = dict(
    frames=48, samples=12, room='nursery', variant='night',
    cast=[dict(id='dad', kind='man', hair='short', outfit='tshirt', skin='light', hair_col='brown',
               colors=dict(top='#3f6b45', print='none', bottom='#3a4a5a'), at='#pair_a', yaw=200),
          dict(id='baby', kind='baby', hair='baby', outfit='onesie', skin='light', hair_col='brown',
               colors=dict(top='#f2b6c4'), at='#pair_a')],
    beats=[dict(f=1, who=['dad', 'baby'], do='burp_on_shoulder', until=48)],
    camera=dict(shots=[dict(f=1, on='dad', size='medium')]),
    light=dict(view_k=4.0),
)
