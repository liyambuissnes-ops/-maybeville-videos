"""Items test (Dec 10, step 4 A): zip_jacket + fix_collar (mom kneels and zips the boy's hoodie, then straightens his collar)."""
STORY = dict(
    frames=150, samples=12, room='entry', variant='day',
    cast=[dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='tan', hair_col='black',
               colors=dict(top='#7a9a6a', bottom='#3a4a5a'), at='#pair_a'),
          dict(id='boy', kind='kid', hair='bowl', outfit='hoodie', skin='tan', hair_col='black',
               colors=dict(top='#e9c46a', bottom='#3a4a5a'), at='#pair_b')],
    beats=[dict(f=1, who=['mom', 'boy'], do='zip_jacket', dur=36, kneel=True),
           dict(f=90, who=['mom', 'boy'], do='fix_collar', dur=30),
           ],
)


def extra(ctx):                      # the boy right in front of mom (pair spots are ~0.9 m apart: out of reach)
    import math
    mom, boy = ctx['cast']['mom'], ctx['cast']['boy']
    y = mom.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    boy.arm.location = mom.arm.location + fw * 0.5
    boy.arm.rotation_euler.z = y + math.pi
