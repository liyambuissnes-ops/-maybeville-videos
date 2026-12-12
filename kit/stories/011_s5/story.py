"""Video 011, section 5 (age 14, the same night, later). He sleeps. She is back on her knees, flashlight under the bed
(its glow leaks out from under it). She gets up and looks at the door to leave; behind her his EYES OPEN and he smiles."""
MOM = dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='tan', hair_col='auburn',
           colors=dict(top='#b5533c', bottom='#39424f', accent='#efe3c8', print='none', shoe='#efe3c8'))
TEEN = dict(id='kid', kind='teen', hair='short', outfit='hoodie', skin='tan', hair_col='dark_brown',
            colors=dict(top='#3a4048', bottom='#5a5f6e', accent='#e9e2d0', print='none', shoe='#e9e2d0'))

STORY = dict(
    frames=120, samples=12, room='grow_bedroom', variant='age14', drop=['pillow_seam*'],
    props=[dict(fn='BT.flashlight3', name='flashlight', at=(0, 0, 0)),
           dict(fn='BT.beam_dust', name='dust', at=(-0.78, 0.1, 0.27), size=(0.75, 0.75, 0.48), seed=23)],
    cast=[dict(MOM, at=(-0.18, 0.46), yaw=-46), dict(TEEN, at=(-1.3, 0.55), yaw=0)],
    beats=[
        dict(f=-4, who='kid', do='lie_asleep', until=126, bed_top_world=(-1.3, -0.32, 0.70), yaw=0),
        dict(f=-4, who='kid', do='expr', name='asleep'),
        dict(f=-4, who='mom', do='look_under_bed', until=124, gap=(-1.15, 0.12, 0.02), light='@flashlight', brace=(-0.81, 0.42, 0.43),
             brace_n=(1, 0, 0), up_at=52, up_dur=32, look_up=(-1.15, -0.25, 0.95)),
        dict(f=-4, who='mom', do='expr', name='soft'), dict(f=70, who='mom', do='expr', eyes='glad', mouth='soft'),
        dict(f=96, who='kid', do='expr', eyes='open', mouth='flat'), dict(f=106, who='kid', do='expr', eyes='glad', mouth='smile'),
    ],
    light=dict(view_k=4.0),
    camera=dict(shots=[dict(f=1), dict(f=90, start=(-1.27, 0.5, 1.45), aim=(-1.3, 1.13, 0.88), lens=32, fstop=5.6)]),   # the clue: his eyes open, close up
)


def extra(ctx):
    import bpy
    bpy.data.objects['nightstand_light'].data.energy = 14.0         # later: the lamp turned low


def per_frame(ctx, f):
    if f == 1:
        import bedtime as BT
        BT.tuck_in(ctx, 'kid', ctx['MT'].weave('#5a5f6e', 120.0, bump=0.1))
