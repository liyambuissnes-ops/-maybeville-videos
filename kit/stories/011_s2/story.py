"""Video 011, section 2 (age 7, the closet). He sleeps. The closet door swings open, her flashlight sweeps the clothes
(the beam throws their shadows on the closet back), then she turns, looks at him asleep and smiles."""
MOM = dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='tan', hair_col='auburn',
           colors=dict(top='#b5533c', bottom='#39424f', accent='#efe3c8', print='none', shoe='#efe3c8'))
KID = dict(id='kid', kind='kid', hair='short', outfit='pajamas', skin='tan', hair_col='dark_brown',
           colors=dict(pj1='#f1e6c8', pj2='#d07a4a'))

STORY = dict(
    frames=120, samples=12, room='grow_bedroom', variant='age7', drop=['pillow_seam*'],
    props=[dict(fn='BT.flashlight3', name='flashlight', at=(0, 0, 0))],
    cast=[dict(MOM, at=(0.22, 0.74), yaw=131), dict(KID, at=(-1.3, 0.55), yaw=0)],
    beats=[
        dict(f=-4, who='kid', do='lie_asleep', until=126, bed_top_world=(-1.3, -0.1, 0.70), yaw=0),
        dict(f=-4, who='kid', do='expr', name='asleep'),
        dict(f=1, who='mom', do='shine', until=120, light='@flashlight', look_until=70,
             keys=[(1, (0.62, 1.3, 1.15)), (30, (0.98, 1.3, 1.3)), (55, (0.7, 1.25, 0.95)), (80, (0.3, 0.6, 0.0))]),
        dict(f=72, who='mom', do='turn_to', yaw_deg=-35, dur=18),
        dict(f=84, who='mom', do='look_at', target_world='^kid', dur=10),
        dict(f=1, who='mom', do='expr', name='soft'), dict(f=88, who='mom', do='expr', name='smile'),
    ],
    light=dict(view_k=4.0),
)


def extra(ctx):
    import bedtime as BT
    G, MT = ctx['G'], ctx['MT']
    pass
    BT.swing('closet_hinge_r', [(1, 30), (22, 105)])                 # the door swings open by itself, away from her


def per_frame(ctx, f):
    if f == 1:
        import bedtime as BT
        BT.tuck_in(ctx, 'kid', ctx['MT'].gingham('#f1e6c8', '#d07a4a', freq=16.0, name='blanket7'))
