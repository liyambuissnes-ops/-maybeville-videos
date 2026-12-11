"""010 section 4 (day 7): normal cars and yellow cabs in the middle lanes, bikes in the outer lanes (12 riders, each in its own
lane), a street musician plays on the near corner with a ring of people listening. Screens dark."""
import random
STORY = dict(
    frames=120, samples=12, jt=0.13, room='downtown', variant='sun',
    cast=[dict(id='busker', kind='man', hair='curly', outfit='tartan_shirt', skin='brown', hair_col='black', beard=True,
               colors=dict(tartan_base='#c4322a', bottom='#3a3a44'), at=(-10.6, -10.6), yaw=0)],
    beats=[
        dict(f=1, who='busker', do='expr', name='smile'),
        dict(f=1, who='busker', do='talk', until=118, seed=7, end='smile', rate=2.6),
        dict(f=6, who='busker', do='clap', claps=4),
        dict(f=46, who='busker', do='clap', claps=4),
        dict(f=86, who='busker', do='clap', claps=4),
    ],
    text=dict(captions=[dict(text='the city got louder.', start=1, end=120)],
              label=dict(title='DAYS WITHOUT AI', counts=[[1, '7']]), brand='MAYBEVILLE'),
)


def extra(ctx):
    import math, city_life as CL, rk
    CL.screens_mode('off', glow=0.2)
    CL.flow_traffic('car', 1, 120, seed=41, lanes=((-2.0, -1), (2.0, 1)), gap=(11, 18))   # cars in the middle lanes, bikes outside
    r = random.Random(4); rides = []
    paints = ('#c4532f', '#2f6b9a', '#e9c46a', '#3f7a46', '#2fa89a', '#7a2a5a', '#f4efe2')
    for lx, hd in ((-5.2, -1), (-6.8, -1), (5.2, 1), (6.8, 1)):
        for k in range(3):
            y0 = (r.uniform(18, 26) + k * 16) if hd < 0 else (r.uniform(-34, -26) + k * 16)
            rides.append(([(lx, y0), (lx, y0 + hd * 10), (lx, y0 + hd * 20)], r.choice(paints)))
    CL.rider_bikes('rb', rides, 1, 120, seed=5)
    g = rk.guitar('guitar', (-11.1, -10.9, 0.0), 0.0); g.rotation_euler = (math.radians(-10), 0, 0)
    ring = []
    for k in range(9):
        a = math.radians(60 + k * 27)
        x, y = -10.6 + 2.2 * math.cos(a), -10.6 + 2.2 * math.sin(a)
        p = CL.tiny_person('fan%d' % k, (x, y, 0), seed=700 + k, kid=k % 4 == 0)
        p.rotation_euler[2] = math.atan2(-10.6 - y, -10.6 - x) + math.pi / 2; ring.append(p)
    CL.sidewalk_walkers('sw', 1, 120, seed=16, y_range=(14, 80), lanes=((10.4, 1), (11.7, -1)), gap=(5, 8), speed=1.2)
    # the thread: same spot, she bounces to the music, both turned toward the busker
    g, d = CL.family()
    CL.face(g, (-10.6, -10.6)); CL.face(d, (-10.6, -10.6))
    for f in range(1, 121, 3):
        g.location.z = 0.09 * abs(math.sin(f * 0.33)); g.keyframe_insert('location', index=2, frame=f)
