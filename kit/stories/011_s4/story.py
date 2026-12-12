"""Video 011, section 4 (age 14). He sits up in bed on his phone (its light on his face, rain shadows on the wall). She is
in the doorway. He looks up ("stop, mom"). She nods, turns around and walks out."""
MOM = dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='tan', hair_col='auburn',
           colors=dict(top='#b5533c', bottom='#39424f', accent='#efe3c8', print='none', shoe='#efe3c8'))
TEEN = dict(id='kid', kind='teen', hair='short', outfit='hoodie', skin='tan', hair_col='dark_brown',
            colors=dict(top='#3a4048', bottom='#5a5f6e', accent='#e9e2d0', print='none', shoe='#e9e2d0'))

STORY = dict(
    frames=120, samples=12, room='grow_bedroom', variant='age14', drop=['pillow_seam*'],
    props=[dict(fn='P.phone', name='phone', at=(0, 0, 0), screen='chat', glow=2.4)],
    cast=[dict(MOM, at=(-0.05, 1.12), yaw=-72), dict(TEEN, at=(-1.3, 0.7), yaw=0)],
    beats=[
        dict(f=-4, who='kid', do='sit_up_in_bed', until=126, bed_top=(-1.3, 0.52, 0.71), prop=46, look=(-1.1, -0.2, 0.75)),
        dict(f=1, who='kid', do='phone_scroll', until=34, phone='@phone', side='r'),
        dict(f=36, who='kid', do='look_at', target_world='^mom', dur=10),
        dict(f=-4, who='kid', do='expr', eyes='annoyed', mouth='flat'), dict(f=40, who='kid', do='expr', eyes='annoyed', mouth='talk_a'),
        dict(f=50, who='kid', do='expr', eyes='annoyed', mouth='firm'),
        dict(f=1, who='mom', do='look_at', target_world='^kid', dur=8),
        dict(f=1, who='mom', do='expr', name='soft'), dict(f=40, who='mom', do='expr', eyes='sad', mouth='soft'),
        dict(f=44, who='mom', do='nod', times=1, deg=12),
        dict(f=58, who='mom', do='turn_around', dur=18),
        dict(f=100, who='mom', do='walk', until=120, path=[(-0.05, 1.12), (-0.06, 1.78)], arms=0.4),
    ],
    light=dict(view_k=4.0),
)


def extra(ctx):
    import bedtime as BT
    G, MT = ctx['G'], ctx['MT']
    G.box(None, 'pillow_back', (0.6, 0.15, 0.4), MT.weave('#e9e2d6'), (-1.3, 1.22, 0.90), rot=(-0.5, 0, 0), bevel=0.06, seg=3)
    BT.swing('door_hinge', [(1, -82)])                    # the door stands open, into the hall


def per_frame(ctx, f):
    if f == 1:
        import bedtime as BT
        bl = BT.tuck_in(ctx, 'kid', ctx['MT'].weave('#5a5f6e', 120.0, bump=0.1))
        BT.hands_on_edge(ctx['cast']['kid'], bl, 1, ctx['NF'], sides='l')           # left hand on the blanket the whole time
        BT.hands_on_edge(ctx['cast']['kid'], bl, 42, ctx['NF'], sides='r')          # the phone hand comes down after the scroll
