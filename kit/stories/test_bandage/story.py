"""Items test (Dec 10, step 4 A): bandage_knee. The boy sits on the bench, dad kneels and puts a plaster on his knee."""
STORY = dict(
    frames=96, samples=12, room='entry', variant='day',
    cast=[dict(id='boy', kind='kid', hair='bowl', outfit='tshirt_shorts', skin='tan', hair_col='black',
               colors=dict(top='#2f6b9a', print='none', bottom='#e9c46a'), at='#seat_1'),
          dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='tan', hair_col='black',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#front_1')],
    beats=[dict(f=-6, who='boy', do='sit_chair', seat_world='#seat_1', dur=2),
           dict(f=4, who=['dad', 'boy'], do='bandage_knee', side='r')],
)


def extra(ctx):                      # dad 0.45 m in front of the bench, facing the boy
    import math
    b, d = ctx['cast']['boy'], ctx['cast']['dad']
    y = b.arm.rotation_euler.z
    fw = ctx['Vector']((math.sin(y), -math.cos(y), 0))
    d.arm.location = b.arm.location + fw * 0.68                      # kneeling clear of his feet
    d.arm.rotation_euler.z = y + math.pi
