"""Handling test (Dec 9): lift_overhead ('airplane'). The kid stands in front of dad facing away; up overhead, flying, back down."""
STORY = dict(
    frames=96, samples=12, room='backyard', variant='sun',
    cast=[dict(id='dad', kind='man', hair='short', outfit='tshirt', skin='light', hair_col='brown',
               colors=dict(top='#c4532f', print='none', bottom='#3a4a5a'), at='#pair_a', yaw=0),
          dict(id='kid', kind='kid', hair='short', outfit='tshirt_shorts', skin='light', hair_col='auburn',
               colors=dict(top='#2f6b9a', print='star', bottom='#e9c46a'), at='#pair_a+0,-0.36,0', yaw=0)],
    beats=[dict(f=4, who=['dad', 'kid'], do='lift_overhead', dur=26, hold=36)],
    camera=dict(shots=[dict(f=1, on=['dad', 'kid'], size='two')]),
)
