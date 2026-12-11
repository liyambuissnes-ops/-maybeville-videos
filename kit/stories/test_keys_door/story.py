"""Items test (Dec 10, step 4 A): unlock_door + put_keys_down. Dad unlocks the front door, then drops the keys in the
key bowl on the shelf by the mirror (right wall). Was the bench: bowing down to it put his head in the hanging coats."""
BOWL = (1.51, -0.42, 1.035)          # the entry's key bowl (key_shelf on the right wall, bowl root z 1.015) + the keys' rest
STORY = dict(
    frames=175, samples=12, room='entry', variant='day',
    props=[dict(fn='IT.keys3', name='keys', at='#seat_1')],
    cast=[dict(id='dad', kind='man', hair='short', outfit='puffer', skin='light', hair_col='brown',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#door_1+0.5,0.25,0', yaw=-90)],     # -90 = facing the door (-X)
    beats=[dict(f=-2, who='dad', do='hold_phone', phone='@keys'),
           dict(f=4, who='dad', do='unlock_door', lock='#door_1+0.12,0.4,1.0', keys='@keys'),
           dict(f=50, who='dad', do='walk_to', target=(1.0, -0.6, 0), face=BOWL, arms=0.6),
           dict(f=144, who='dad', do='put_keys_down', keys='@keys', spot=BOWL)],
)
