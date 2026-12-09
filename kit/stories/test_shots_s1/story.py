"""Step-0 test, shot 1 of test_shots (Dec 9): living room, NO hand-measured coordinates. Dad in the armchair ('#seat_1'),
girl on the sofa ('#seat_2'); one camera cut inside the story: room camera, then an auto close-up on the girl."""

STORY = dict(
    frames=48, samples=12,
    room='living', variant='golden',
    cast=[
        dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown',
             colors=dict(top='#3f5f62', bottom='#4d4a44', shoe='#5b3b28'), at='#seat_1'),
        dict(id='girl', kind='kid', hair='pigtails', outfit='tshirt', skin='light', hair_col='auburn',
             colors=dict(top='mustard', print='none', bottom='navy'), at='#seat_2'),
    ],
    beats=[
        dict(f=-6, who='dad', do='sit_chair', seat_world='#seat_1', dur=2),
        dict(f=-6, who='girl', do='sit_chair', seat_world='#seat_2', dur=2),
        dict(f=1, who='dad', do='look_at', target_world='^girl', dur=1),
        dict(f=1, who='girl', do='look_at', target_world='^dad', dur=1),
        dict(f=1, who='girl', do='expr', name='smile'),
        dict(f=4, who='dad', do='talk', until=22, seed=2, end='smile', nod=False, rate=3.0),
        dict(f=30, who='girl', do='expr', name='grin'),
        dict(f=34, who='girl', do='nod', times=1, deg=8),
    ],
    camera=dict(shots=[
        dict(f=1),                                             # the room's own camera
        dict(f=25, on='girl', size='close', push=0.06),        # cut: auto close-up, slow push
    ]),
)
