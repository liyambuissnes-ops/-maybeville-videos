"""Video 011, section 1 (age 5, the ask). Frame 1: mom is already on her knees with the flashlight under the bed while the
kid holds the blanket up to his chin, scared. She comes up, looks at him, smiles, thumbs up. He relaxes."""

MOM = dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='tan', hair_col='auburn',
           colors=dict(top='#b5533c', bottom='#39424f', accent='#efe3c8', print='none', shoe='#efe3c8'))
KID = dict(id='kid', kind='kid', hair='short', outfit='pajamas', skin='tan', hair_col='dark_brown',
           colors=dict(pj1='#e9eef2', pj2='#5f93b8'))

STORY = dict(
    frames=120, samples=12, room='grow_bedroom', variant='age5', drop=['pillow_seam*'],
    props=[dict(fn='BT.flashlight3', name='flashlight', at=(0, 0, 0)),
           dict(fn='BT.beam_dust', name='dust', at=(-0.78, 0.1, 0.27), size=(0.75, 0.75, 0.48))],
    cast=[dict(MOM, at=(-0.18, 0.46), yaw=-46), dict(KID, at=(-1.3, 0.7), yaw=0)],
    beats=[
        dict(f=-4, who='kid', do='sit_up_in_bed', until=126, bed_top=(-1.3, 0.72, 0.71), prop=46, look=(-0.3, -0.9, 0.85)),
        dict(f=-4, who='mom', do='look_under_bed', until=124, gap=(-1.15, 0.12, 0.02), light='@flashlight', brace=(-0.81, 0.42, 0.43), brace_n=(1, 0, 0), up_at=38, up_dur=32,
             look_up=(-1.15, -0.25, 0.95)),
        dict(f=76, who='mom', do='thumbs_up', side='r', until=124, toward='^kid'),
        dict(f=-4, who='mom', do='expr', name='soft'), dict(f=66, who='mom', do='expr', name='smile'),
        dict(f=-4, who='kid', do='expr', eyes='worried', mouth='frown_blush'), dict(f=88, who='kid', do='expr', name='smile'),
    ],
    light=dict(view_k=4.0),
    # Liyams Dec 11: a cut to her eyes under the bed (f14-40), then back to the room camera
    camera=dict(shots=[dict(f=1), dict(f=14, start=(-0.68, 0.42, 0.11), aim=(-1.4, 0.2, 0.04), lens=20, fstop=4.0), dict(f=41)]),
)


def extra(ctx):
    G, MT = ctx['G'], ctx['MT']                            # a second pillow behind his back
    G.box(None, 'pillow_back', (0.6, 0.15, 0.4), MT.weave('#f4efe4'), (-1.3, 1.28, 0.90), rot=(-0.5, 0, 0), bevel=0.06, seg=3)
    # what the flashlight finds under the bed: a lost sock and a toy block (nothing scary)
    G.box(None, 'lost_sock', (0.07, 0.17, 0.018), MT.matte('#e07a5f', 0.9), (-1.3, 0.2, 0.009), rot=(0, 0, 0.5), bevel=0.008, seg=2)
    G.box(None, 'toy_block', (0.07, 0.07, 0.07), MT.matte('#e9c46a', 0.8), (-1.52, 0.36, 0.035), rot=(0, 0, 0.3), bevel=0.006)


def per_frame(ctx, f):
    if f == 1:                                             # after the beats: lay the blanket over his real pose
        import bedtime as BT
        b = ctx['spec']['bed']; MT = ctx['MT']; kid = ctx['cast']['kid']
        neck = (kid.arm.matrix_world @ ctx['PO'].pb(kid, 'neck_01').head).y
        bl = BT.drape_blanket([kid], 1, (b['x'], b['foot_y'] + 0.06), (b['x'], neck - 0.15), b['w'], b['top'],
                         mat=MT.gingham('#f4efe4', '#e9c46a', freq=18.0, name='blanket5'), fold=MT.weave('#f4efe4', 160.0, bump=0.15))
        BT.hands_on_edge(kid, bl, 1, ctx['NF'])
