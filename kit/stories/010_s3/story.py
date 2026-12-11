"""010 section 3 (day 3): the dead cars are pushed to the curbs, so people walk in the street now. A hand-painted
banner across the avenue: ASK US FOR DIRECTIONS; CASH ONLY in the shop window; a long line waits at an old payphone
on the near corner (it shuffles forward); pairs of strangers stand talking. Screens dark."""
STORY = dict(
    frames=120, samples=12, room='downtown', variant='outnight',
    text=dict(captions=[dict(text='so people asked each other.', start=1, end=120)],
              label=dict(title='DAYS WITHOUT AI', counts=[[1, '3']]), brand='MAYBEVILLE'),
)


def extra(ctx):
    import random, math, screens as SC, city_life as CL, rooms_city as RC
    G, MT = ctx['G'], ctx['MT']
    CL.screens_mode('off', glow=0.2)
    CL.flow_traffic('car', 1, 120, seed=31, lanes=((-6.0, -1), (-2.0, -1), (2.0, 1)))   # 2005 again: human drivers, yellow cabs
    for k, y in enumerate((30.0, 60.0, 95.0)):
        CL.drive(CL.taxi('cab_far%d' % k) if k % 2 else __import__('props2').car2('car_far%d' % k, (0, 0, 0), 0, None, colour='#2f6b9a'), 6.0, 1, y + 40, 8.5, 1, 120)
    cab = CL.taxi('cab_hail'); CL.drive(cab, 6.0, 1, -24.6, 8.5, 1, 120, stop=54, brake=30)   # pulls over for the raised arm
    hailer = CL.tiny_person('hailer', (8.75, -24.6, 0), seed=777); hailer.rotation_euler[2] = 1.5 * math.pi
    G.cyl(hailer, 'hailer_arm', 0.05, 0.62, MT.matte('#e9c46a', 0.8), (0.24, 0, 1.22), seg=8)
    # banner across the avenue between two poles + CASH ONLY sign on the NE corner shop
    for sx in (-1, 1):
        G.cyl(None, 'banner_pole', 0.12, 9.0, MT.metal('#3a3f44', 0.5), (sx * 8.6, 26.0, 0), seg=10)
    b = RC.screen_dev('banner_ask', (0.0, 26.0, 7.4), 0, 16.0, 2.6, frame='#7a4a2a')
    SC.put_screen(b, SC.screen('billboard', device='wide', mode='chalk', lines=['ASK US FOR DIRECTIONS :)'], size=58), glow=0.35)
    c = RC.screen_dev('sign_cash', (19.0, 11.5, 4.2), 0, 7.0, 2.4, frame='#7a4a2a')
    SC.put_screen(c, SC.screen('billboard', device='wide', mode='chalk', lines=['CASH ONLY'], size=110), glow=0.35)
    RC.payphone('payphone', (-12.9, -7.0, 0), -90)
    line = [CL.tiny_person('queue%d' % k, (-12.3, -8.4 - k * 1.1, 0), seed=300 + k) for k in range(9)]
    CL.crowd_walk(line[1:], [[(-12.3, -8.4 - k * 1.1), (-12.3, -8.4 - (k - 1) * 1.1 + 0.05)] for k in range(1, 9)], 30, 120, speed=0.6)
    for ob in line:
        if not ob.animation_data:
            ob.rotation_euler[2] = math.pi
    CL.sidewalk_walkers('sw', 1, 120, seed=15, lanes=((10.4, 1), (11.7, -1)), gap=(5, 8), speed=1.2)
    # pairs talking (1.0 m apart, facing each other) on the corners
    r = random.Random(3)
    for k, (x, y) in enumerate(((9.0, 10.2), (-9.0, 10.2), (9.0, -10.4), (-9.0, -10.6), (12.2, 31.0), (-12.2, 21.0))):
        a = CL.tiny_person('pair%da' % k, (x, y - 0.5, 0), seed=500 + k); b_ = CL.tiny_person('pair%db' % k, (x, y + 0.5, 0), seed=600 + k)
        a.rotation_euler[2] = math.pi; b_.rotation_euler[2] = 0.0
        for ob, ph in ((a, 0), (b_, 1.7)):
            for f in range(1, 121, 6):
                ob.location.z = 0.02 * abs(math.sin(f * 0.3 + ph)); ob.keyframe_insert('location', index=2, frame=f)
    # the thread: same spot, dad holds a big paper map, she points at it (stands beside him, not touching)
    g, d = CL.family(girl_at=(13.9, -23.6), dad_at=(14.9, -24.0))
    CL.face(d, (14.9, -40.0)); CL.face(g, (14.4, -24.6))
    CL.held(d, 'paper_map', (0.75, 0.02, 0.55), '#f1ead2', (0, -0.34, 1.22), tilt=-0.9)
    CL.held(d, 'map_road', (0.7, 0.025, 0.05), '#c4532f', (0, -0.345, 1.22), tilt=-0.9)
    CL.held(d, 'map_park', (0.22, 0.025, 0.18), '#7fb069', (0.18, -0.345, 1.3), tilt=-0.9)
    arm = __import__('geo').cyl(g, 'girl_point', 0.04, 0.38, MT.matte('#f6c21a', 0.7), (0.16, -0.05, 0.92), seg=8)
    arm.rotation_euler[0] = 1.1
    for f in range(1, 121, 12):
        g.location.z = 0.03 * abs(math.sin(f * 0.4)); g.keyframe_insert('location', index=2, frame=f)
    CL.night_lights()
