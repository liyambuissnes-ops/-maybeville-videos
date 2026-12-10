"""Items test (Dec 10, step 4 A): hand_backpack_to_kid (mom -> girl, then it goes on her shoulder)."""
STORY = dict(
    frames=110, samples=12, room='entry', variant='day',
    props=[dict(fn='P3.backpack', name='bag', at='#seat_1', col='#d9453a')],
    cast=[dict(id='mom', kind='woman', hair='ponytail', outfit='cardigan', skin='light', hair_col='auburn',
               colors=dict(top='#7a9a6a', bottom='#4d5d73'), at='#pair_a'),
          dict(id='girl', kind='kid', hair='pigtails', outfit='hoodie', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#3a4a5a'), at='#pair_b')],
    beats=[dict(f=-2, who='mom', do='hold_phone', phone='@bag', style='bag'),
           dict(f=14, who=['mom', 'girl'], do='hand_backpack_to_kid', bag='@bag')],
)


def extra(ctx):
    import math
    m, g = ctx['cast']['mom'], ctx['cast']['girl']
    y = m.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    g.arm.location = m.arm.location + fw * 0.6
    g.arm.rotation_euler.z = y + math.pi
