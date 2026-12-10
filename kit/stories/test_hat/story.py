"""Items test (Dec 10, step 4 A): put_hat_on. Mom puts a red beanie on the girl before going out (entry, snow day)."""
STORY = dict(
    frames=84, samples=12, room='entry', variant='day',
    props=[dict(fn='IT.beanie3', name='hat', at='#seat_1', r=0.1)],
    cast=[dict(id='mom', kind='woman', hair='bob', outfit='puffer', skin='light', hair_col='auburn',
               colors=dict(top='#2f6b9a', bottom='#3a4a5a'), at='#pair_a'),
          dict(id='girl', kind='kid', hair='pigtails', outfit='hoodie', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#3a4a5a'), at='#pair_b')],
    beats=[dict(f=10, who=['mom', 'girl'], do='put_hat_on', hat='@hat')],
)


def extra(ctx):                      # the girl 0.45 m in front of mom; the hat starts in mom's hands, chest high
    import math
    m, g = ctx['cast']['mom'], ctx['cast']['girl']
    y = m.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    g.arm.location = m.arm.location + fw * 0.45
    g.arm.rotation_euler.z = y + math.pi
    ctx['objs']['hat'].location = m.arm.location + fw * 0.3 + ctx['Vector']((0, 0, 1.05))
