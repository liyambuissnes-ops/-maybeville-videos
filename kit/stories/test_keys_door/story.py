"""Items test (Dec 10, step 4 A): unlock_door + put_keys_down. Dad unlocks the front door, then sets the keys down."""
STORY = dict(
    frames=140, samples=12, room='entry', variant='day',
    props=[dict(fn='IT.keys3', name='keys', at='#seat_1')],
    cast=[dict(id='dad', kind='man', hair='short', outfit='puffer', skin='light', hair_col='brown',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#door_1+0.5,0.25,0', yaw=90)],
    beats=[dict(f=-2, who='dad', do='hold_phone', phone='@keys'),
           dict(f=4, who='dad', do='unlock_door', lock='#door_1+0.12,0.4,1.0', keys='@keys'),
           dict(f=50, who='dad', do='walk_to', target='#seat_1+0.1,-0.32,0', face='#seat_1'),
           dict(f=110, who='dad', do='put_keys_down', keys='@keys', spot='#seat_1+0.15,0,0')],
)
