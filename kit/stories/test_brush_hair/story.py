"""Handling test (Dec 9): brush_hair. The girl sits on the kitchen chair, mom stands behind and brushes her hair."""
STORY = dict(
    frames=84, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='P3.hairbrush', name='brush', at='#table')],
    cast=[dict(id='girl', kind='kid', hair='long', outfit='pajamas', skin='light', hair_col='auburn',
               colors=dict(pj1='#f2b6c4', pj2='#ffffff'), at='#seat_1'),
          dict(id='mom', kind='woman', hair='bun', outfit='sweater', skin='light', hair_col='dark_brown',
               colors=dict(top='#e9c46a', bottom='#4d5d73'), at='#seat_1')],
    beats=[dict(f=-40, who='girl', do='sit_chair', seat_world='#seat_1', dur=2),
           dict(f=1, who=['mom', 'girl'], do='brush_hair', until=84, brush='@brush')],
    camera=dict(shots=[dict(f=1, on=['mom', 'girl'], size='two')]),
)


def extra(ctx):                      # mom 0.40 m behind the seated girl, facing the same way
    import math
    girl, mom = ctx['cast']['girl'], ctx['cast']['mom']
    y = girl.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    lf = ctx['Vector']((math.cos(y), math.sin(y), 0))
    mom.arm.location = girl.arm.location - fw * 0.40 + lf * 0.10      # brushing shoulder behind her head, clear of the chair
    mom.arm.rotation_euler.z = y
