"""Items test (Dec 10, step 4 A): unwrap_gift. The girl on the floor opens her present."""
STORY = dict(
    frames=84, samples=12, room='living', variant='golden',
    props=[dict(fn='P3.gift', name='gift', at='#table', col='#c4322a')],
    cast=[dict(id='girl', kind='kid', hair='pigtails', outfit='dress', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#e9c46a'), at='#pair_b', yaw=0)],
    beats=[dict(f=-8, who='girl', do='kneel', dur=4), dict(f=10, who='girl', do='unwrap_gift', gift='@gift')],
    camera=dict(start=(0.45, -2.85, 1.05), aim=(0.82, -1.75, 0.4), lens=30),   # low, in front of her
)


def extra(ctx):                      # the gift on the floor just in front of her knees
    import math
    g = ctx['cast']['girl']; y = g.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    ctx['objs']['gift'].location = g.arm.location + fw * 0.22
