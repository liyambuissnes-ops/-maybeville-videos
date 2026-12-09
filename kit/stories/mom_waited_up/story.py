"""5 s: 'she always just happened to be up.' 1:12 AM, night kitchen, mom alone at the table with her tea, the empty chair
across. She sips, hears the door (you, 17, coming home), looks up and smiles: 'oh, you're home.'"""

STORY = dict(
    frames=120, samples=16,
    room='kitchen_night', variant='night',
    drop=['pendant', 'table', 'chair1', 'chair2', 'mug', 'bowl', 'milk', 'candle', 'herb'],
    props=[
        dict(fn='P2.dining_table2', name='our_table', at=(0.63, 0.07, 0), w=0.9, d=0.7, wood='#8a5530'),
        dict(fn='P2.chair2', name='chair_empty', at=(0.55, 0.58, 0), rot=0, wood='#7a4a2a', cushion='#b8483a'),
        dict(fn='P2.chair2', name='chair_mom', at=(-0.12, 0.05, 0), rot=90, wood='#7a4a2a', cushion='#b8483a'),
        dict(fn='P2.pendant2', name='our_pendant', at=(0.45, 0.1, 2.65), shade='#2f5a44', drop=0.8, power=60),
        dict(fn='P.mug', name='mug_mom', at=(0.24, 0.02, 0.75), col='#3f5a7a', drink='#7a4a22'),
    ],
    cast=[
        dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
             colors=dict(top='#7a5a8a', bottom='#4d5d73', accent='#efe4cf', shoe='#5b3b28'), at=(-0.12, 0.05), yaw=90),
    ],
    beats=[
        dict(f=-6, who='mom', do='sit_chair', seat_world=(-0.12, 0.05, 0.45), yaw=90, dur=2),
        dict(f=1, who='mom', do='expr', name='sleepy'),
        dict(f=1, who='mom', do='gaze', dx=0, dy=-8),
        dict(f=4, who='mom', do='eat_drink', side='r', cup='@mug_mom', sips=1, after='sleepy'),
        dict(f=62, who='mom', do='look_at', target_world=(0.95, -1.15, 1.05), dur=8),
        dict(f=62, who='mom', do='gaze', dx=0, dy=0),
        dict(f=64, who='mom', do='expr', name='surprised'),
        dict(f=74, who='mom', do='expr', name='smile'),
        dict(f=82, who='mom', do='talk', until=100, seed=5, end='smile', nod=True, rate=3.0),
    ],
    camera=dict(start=(0.98, -1.2, 1.0), end=(0.9, -1.05, 0.99), aim='^mom', focus='^mom', lens=30, fstop=3.2),
    light=dict(lamps=[(0.45, 0.1, 1.82)], exposure=-0.5, view_k=4.0),
    text=dict(captions=[dict(text='she always "just happened" to be up.', start=1, end=120)],
              label=dict(title='NIGHTS SHE WAITED UP', counts=[[1, '1,286']], sub="YOU'RE 17 • 1:12 AM"),
              brand='MAYBEVILLE'),
)
