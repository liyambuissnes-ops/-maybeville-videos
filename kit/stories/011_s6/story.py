"""Video 011, section 6 (age 18). He moved out: the bed is made, the shelves empty, one box. She kneels by the bed and
looks at it, then, out of habit, clicks the flashlight on and looks under it. VFX: cold empty moonlight + dust."""
MOM = dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='tan', hair_col='auburn',
           colors=dict(top='#b5533c', bottom='#39424f', accent='#efe3c8', print='none', shoe='#efe3c8'))

STORY = dict(
    frames=120, samples=12, room='grow_bedroom', variant='age18',
    props=[dict(fn='BT.flashlight3', name='flashlight', at=(0, 0, 0)),
           dict(fn='BT.beam_dust', name='dust', at=(-0.78, 0.1, 0.27), size=(0.75, 0.75, 0.48), seed=37)],
    cast=[dict(MOM, at=(-0.18, 0.46), yaw=-46)],
    beats=[
        dict(f=1, who='mom', do='look_under_bed', until=124, gap=(-1.15, 0.12, 0.02), light='@flashlight', brace=(-0.81, 0.42, 0.43),
             brace_n=(1, 0, 0), down_dur=26, wait=44),
        dict(f=1, who='mom', do='flashlight_on', light='@flashlight', on=False),
        dict(f=74, who='mom', do='flashlight_on', light='@flashlight', on=True),
        dict(f=1, who='mom', do='expr', eyes='sad', mouth='soft'), dict(f=96, who='mom', do='expr', name='teary'),
    ],
    light=dict(view_k=4.0, exposure=-0.85),   # the empty room read too murky at -1.45
)


def extra(ctx):
    import bpy
    mk = bpy.data.objects['moon_key']; mk.data.energy = 22.0         # no lamp now: cold moonlight carries the room
