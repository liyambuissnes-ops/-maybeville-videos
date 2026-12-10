"""Handling test (Dec 9): tie_shoes. Dad kneels in front of the kid, ties the shoe, gets up."""
STORY = dict(
    frames=110, samples=12, room='entry', variant='day',
    cast=[dict(id='kid', kind='kid', hair='bowl', outfit='hoodie', skin='tan', hair_col='dark_brown',
               colors=dict(top='#e9c46a', bottom='#2a3550'), at='#pair_b'),
          dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='tan', hair_col='dark_brown',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#pair_b')],
    beats=[dict(f=2, who=['dad', 'kid'], do='tie_shoes', until=108)],
    camera=dict(shots=[dict(f=1, on=['dad', 'kid'], size='two')]),
)


def extra(ctx):                      # dad 0.58 m in front (kneeling he is head-height with the kid) of the kid, facing him
    import math
    kid, dad = ctx['cast']['kid'], ctx['cast']['dad']
    y = kid.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    dad.arm.location = kid.arm.location + fw * 0.58
    dad.arm.rotation_euler.z = y + math.pi
