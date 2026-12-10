"""Items test (Dec 10, step 4 A): give_gift. Dad holds out a present, the girl takes it with both hands."""
STORY = dict(
    frames=96, samples=12, room='living', variant='day',
    props=[dict(fn='P3.gift', name='gift', at='#table', col='#c4322a')],
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown',
               colors=dict(top='#2f6b9a', bottom='#3a4a5a'), at='#pair_a'),
          dict(id='girl', kind='kid', hair='pigtails', outfit='dress', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#e9c46a'), at='#pair_b')],
    beats=[dict(f=-2, who='dad', do='hold_phone', phone='@gift', style='flat'),     # already in his hand
           dict(f=20, who=['dad', 'girl'], do='give_gift', gift='@gift')],
)


def extra(ctx):                      # the girl 0.6 m in front of dad, facing him (pair spots are ~0.9 m apart)
    import math
    d, g = ctx['cast']['dad'], ctx['cast']['girl']
    y = d.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    g.arm.location = d.arm.location + fw * 0.6
    g.arm.rotation_euler.z = y + math.pi
