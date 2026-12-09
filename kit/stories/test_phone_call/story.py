"""Handling test (Dec 9): phone_call (handling.py version; motions.phone_call popped). Dad standing takes a call: phone to the ear, talks."""
STORY = dict(
    frames=56, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='P.phone', name='phone', at='#pair_a')],
    screens=[dict(on='phone', kind='call', mode='active', name='Mom', timer='00:12')],
    cast=[dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='tan', hair_col='dark_brown',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#pair_a', yaw=20)],
    beats=[dict(f=1, who='dad', do='phone_call', phone='@phone', talk_frames=10, dur=22)],
    camera=dict(shots=[dict(f=1, on='dad', size='medium')]),
)
