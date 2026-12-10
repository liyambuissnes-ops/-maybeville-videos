"""Handling test (Dec 9): wipe_tears + hold_face. Mom on one knee in front of the crying boy: her thumb wipes his
tears, then both hands hold his face."""
STORY = dict(
    frames=96, samples=12, room='hallway', variant='day',
    cast=[dict(id='mom', kind='woman', hair='bob', outfit='cardigan', skin='light', hair_col='auburn',
               colors=dict(top='#3f6b45', bottom='#4d4a44'), at='#pair_a'),
          dict(id='boy', kind='kid', hair='short', outfit='hoodie', skin='light', hair_col='brown',
               colors=dict(top='#c4532f', bottom='#2a3550'), at='#pair_a+0,0,0')],
    beats=[dict(f=-30, who='mom', do='kneel', dur=2),
           dict(f=2, who=['mom', 'boy'], do='wipe_tears', strokes=2, hold=6),
           dict(f=52, who=['mom', 'boy'], do='hold_face', hold=30)],
    camera=dict(shots=[dict(f=1, on=['mom', 'boy'], size='two')]),
)


def extra(ctx):                      # the boy stands 0.5 m in front of mom, facing her (no anchor for that spot)
    import math
    mom, boy = ctx['cast']['mom'], ctx['cast']['boy']
    y = mom.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    boy.arm.location = mom.arm.location + fw * 0.5
    boy.arm.rotation_euler.z = y + math.pi
