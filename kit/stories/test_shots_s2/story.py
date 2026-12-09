"""Step-0 test, shot 2 of test_shots (Dec 9): sunny kitchen, NO hand-measured coordinates. The boy sits on the bench
('#seat_2'), mom stands at '#pair_a', turns to him and talks; a cut to an auto medium shot of mom."""

STORY = dict(
    frames=60, samples=12,
    room='kitchen_day', variant='day',
    cast=[
        dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
             colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf', shoe='#5b3b28'), at='#pair_a', yaw=150),
        dict(id='boy', kind='kid', hair='short', outfit='tshirt', skin='light', hair_col='brown',
             colors=dict(top='#2f6b9a', print='none', bottom='navy'), at='#seat_2'),
    ],
    beats=[
        dict(f=-6, who='boy', do='sit_chair', seat_world='#seat_2', dur=2),
        dict(f=-4, who='boy', do='look_at', target_world='^mom', dur=1),
        dict(f=1, who='mom', do='expr', name='smile'),
        dict(f=12, who='mom', do='turn_to', face='^boy', dur=28),
        dict(f=36, who='mom', do='talk', until=54, seed=4, end='smile', nod=False, rate=3.0),
        dict(f=44, who='boy', do='expr', name='grin'),
    ],
    camera=dict(shots=[
        dict(f=1),                                             # the room's own camera
        dict(f=37, on='mom', size='medium', push=0.08),     # cut: auto medium shot on mom
    ]),
)
