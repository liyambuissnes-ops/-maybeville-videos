"""Template test (Dec 9): night kitchen, mom and son at the table; she says something, he looks up and smiles.
Only kit pieces + one tiny extra() (a booster seat), to prove the runner end to end."""

STORY = dict(
    frames=72, samples=16,
    room='kitchen_night', variant='night',
    drop=['pendant', 'table', 'chair1', 'chair2', 'mug', 'bowl', 'milk', 'candle', 'herb'],
    props=[
        dict(fn='P2.dining_table2', name='our_table', at=(0.63, 0.07, 0), w=0.9, d=0.7, wood='#8a5530'),
        dict(fn='P2.chair2', name='chair_boy', at=(0.55, 0.58, 0), rot=0, wood='#7a4a2a', cushion='#b8483a'),
        dict(fn='P2.chair2', name='chair_mom', at=(-0.12, 0.05, 0), rot=90, wood='#7a4a2a', cushion='#b8483a'),
        dict(fn='P2.pendant2', name='our_pendant', at=(0.51, 0.12, 2.65), shade='#2f5a44', drop=0.8, power=70),
        dict(fn='P.mug', name='mug_mom', at=(0.23, 0.0, 0.75), col='#3f5a7a', drink='#4a2a18'),
    ],
    cast=[
        dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
             colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf', shoe='#5b3b28'), at=(-0.12, 0.05), yaw=90),
        dict(id='boy', kind='kid', hair='spiky', outfit='tshirt', skin='light', hair_col='brown',
             colors=dict(top='mustard', print='none', bottom='navy', shoes='socks', sock='#8a8f96'), at=(0.55, 0.58)),
    ],
    beats=[
        dict(f=-6, who='mom', do='sit_chair', seat_world=(-0.12, 0.05, 0.45), yaw=90, dur=2),
        dict(f=-6, who='boy', do='sit_chair', seat_world=(0.55, 0.58, 0.535), yaw=0, dur=2),
        dict(f=1, who='mom', do='expr', name='soft'),
        dict(f=1, who='boy', do='expr', name='soft'),
        dict(f=1, who='boy', do='gaze', dx=0, dy=-10),
        dict(f=10, who='mom', do='look_at', target_world='^boy', dur=12),
        dict(f=14, who='mom', do='expr', name='smile'),
        dict(f=18, who='mom', do='talk', until=40, seed=3, end='smile', nod=False, rate=3.0),
        dict(f=24, who='boy', do='look_at', target_world='^mom', dur=10),
        dict(f=26, who='boy', do='expr', name='surprised'),
        dict(f=38, who='boy', do='expr', name='grin'),
        dict(f=48, who='mom', do='nod', times=1, deg=8),
        dict(f=50, who='boy', do='expr', name='smile'),
    ],
    camera=dict(start=(0.98, -1.2, 0.99), end=(0.93, -1.08, 0.98), aim=(0.24, 0.24, 0.96), lens=26, fstop=4.0,
                focus=(0.3, 0.2, 0.95)),
    light=dict(lamps=[(0.51, 0.12, 1.82)], exposure=-0.5, view_k=4.0),
    text=dict(captions=[dict(text='template test.', start=1, end=72)],
              label=dict(title='TEST', counts=[[1, '1']], sub='DEC 9'), brand='MAYBEVILLE'),
)


def extra(ctx):                       # a one-off: booster cushion on the boy's chair
    G, MT = ctx['G'], ctx['MT']
    R = G.root('extras')
    G.box(R, 'booster', (0.36, 0.34, 0.07), MT.weave('#8a6a4a', 120.0, name='booster'), (0.55, 0.56, 0.5), bevel=0.01)
