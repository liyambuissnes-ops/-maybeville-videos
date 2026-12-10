"""Handling test (Dec 9, step 3): push_stroller. Mom pushes the baby along the sidewalk (y 0.86-2.46, top z 0.12)."""
STORY = dict(
    frames=120, samples=12, room='street', variant='sun',
    cast=[dict(id='mom', kind='woman', hair='ponytail', outfit='cardigan', skin='tan', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf'), at=(2.4, 1.66), yaw=90),
          dict(id='baby', kind='baby', hair='baby', outfit='onesie', skin='tan', hair_col='dark_brown',
               colors=dict(top='#e9c46a'), at=(1.0, 1.66), yaw=90)],
    beats=[],
    camera=dict(start=(1.2, -2.3, 1.15), end=(-1.4, -2.3, 1.15), aim=(2.1, 1.7, 0.85), aim_end=(-0.9, 1.7, 0.85), lens=30),
)


def extra(ctx):
    import riding as RI
    import bpy
    st = RI.stroller3('stroller', loc=(1.6, 1.66, 0.12), col='#3f6b9a')
    ctx['objs']['stroller'] = st
    mom = ctx['cast']['mom']; mom.arm.location.z = 0.12
    RI.push_stroller(mom, 1, 116, [(2.4, 1.66), (-1.8, 1.66)], st, baby=ctx['cast']['baby'])
