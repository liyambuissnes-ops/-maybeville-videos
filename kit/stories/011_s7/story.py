"""Video 011, section 7 (age 18, the twist). Under the bed her light finds a note taped to the bottom of the bed.
CUT to the note: "no monsters. thank you, mom." dated the night he told her to stop. Then her face, laughing and crying.
VFX: warm light bouncing off the paper onto her face."""
MOM = dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='tan', hair_col='auburn',
           colors=dict(top='#b5533c', bottom='#39424f', accent='#efe3c8', print='none', shoe='#efe3c8'))
NOTE = (-1.28, 0.28, 0.335)

STORY = dict(
    frames=120, samples=12, room='grow_bedroom', variant='age18',
    props=[dict(fn='BT.flashlight3', name='flashlight', at=(0, 0, 0)),
           dict(fn='BT.note3', name='note', at=NOTE, date='oct 3')],
    cast=[dict(MOM, at=(-0.18, 0.46), yaw=-46)],
    beats=[
        dict(f=-4, who='mom', do='look_under_bed', until=124, gap=(-1.28, 0.28, 0.2), light='@flashlight', brace=(-0.81, 0.42, 0.43),
             brace_n=(1, 0, 0), up_at=96, up_dur=20, sweep=0.02),
        dict(f=-4, who='mom', do='expr', eyes='sad', mouth='soft'), dict(f=20, who='mom', do='expr', name='surprised'),
        dict(f=97, who='mom', do='expr', eyes='teary', mouth='laugh'),
    ],
    light=dict(view_k=4.0),
    camera=dict(shots=[dict(f=1), dict(f=35, start=(-1.22, 0.02, 0.05), aim=NOTE, lens=40, fstop=5.6), dict(f=97, on='mom', size='close')]),
)


def extra(ctx):
    import bpy, math
    nt = bpy.data.objects['note']; nt.rotation_euler = (math.radians(90), 0, 0)     # taped flat to the bottom of the bed
    G = ctx['G']
    G.point_light(None, 'paper_bounce', (NOTE[0] + 0.25, NOTE[1] - 0.1, 0.25), 0.0, (1.0, 0.82, 0.6), 0.08)
    pl = bpy.data.objects['paper_bounce']
    for f, e in ((1, 0.0), (20, 6.0), (120, 6.0)):
        pl.data.energy = e; pl.data.keyframe_insert('energy', frame=f)
