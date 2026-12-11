"""010 section 7 (day 31, morning): it STARTS on the moment AI comes back. The warm, busy 2005 street (cabs, walkers,
crowds on the sidewalks and the market side streets); the corner screens flicker on one by one, a drone lifts off the
mall roof, then the big NOVA screen lights up: AI IS BACK. RECONNECT? [YES] [NO]. Traffic stops, everyone turns to the
screen in waves; the girl turns to her dad instead. The end holds still on the choice."""
STORY = dict(
    frames=120, samples=12, room='downtown', variant='outnight',
    text=dict(captions=[dict(text='AI came back... would you go back?', start=1, end=120, gold=True)],
              label=dict(title='DAYS WITHOUT AI', counts=[[1, '31']]), brand='MAYBEVILLE'),
)
WALL = (34.0, 31.2)
ON = 38          # the big screen is solid from here


def extra(ctx):
    import math, random, city_life as CL, rooms_city as RC
    CL.screens_mode('off', f=1, glow=0.2)
    for nm, fs in (('scr_e1', (8, 10, 12)), ('scr_w1', (16, 18, 20)), ('video_wall', (32, 34, ON))):
        CL.screens_mode('reconnect', f=fs[0], glow=1.6, names=(nm,))
        CL.screens_mode('off', f=fs[1], glow=0.2, names=(nm,))
        CL.screens_mode('reconnect', f=fs[2], glow=1.6, names=(nm,))
    # a delivery drone wakes up on the mall roof and lifts off
    dr = RC.drone('drone_wake'); dr.scale = (2.6, 2.6, 2.6)
    for f, z in ((1, 20.15), (18, 20.15), (30, 23.0), (60, 31.0), (120, 40.0)):
        dr.location = (22.0, 17.0 + max(0, f - 30) * 0.08, z); dr.keyframe_insert('location', frame=f)
    CL.spin(dr, 18, 120)
    CL.flow_traffic('car', 1, 120, seed=71, gap=(11, 18), stop=ON + 2, brake=22)   # traffic brakes for the screen
    crowd = CL.crowd_spawn('c_mkt_w', 26, (-32.0, -14.0, -6.0, 6.0), seed=71) + CL.crowd_spawn('c_mkt_e', 26, (14.0, 32.0, -6.0, 6.0), seed=72)
    for k, (cx, cy) in enumerate(((10.6, 10.4), (-10.6, 10.4), (10.6, -10.4), (-10.6, -10.4))):
        crowd += CL.crowd_spawn('c_cor%d_' % k, 10, (cx - 2.2, cx + 2.2, cy - 2.2, cy + 2.2), seed=80 + k)
    for sx in (-1, 1):
        crowd += CL.crowd_spawn('c_sw%d_' % (sx + 1), 12, tuple(sorted((sx * 10.2, sx * 12.4)) + [14.0, 44.0]), seed=90 + sx)
        crowd += CL.crowd_spawn('c_sn%d_' % (sx + 1), 8, tuple(sorted((sx * 10.2, sx * 12.4)) + [-44.0, -30.0]), seed=94 + sx)
    r = random.Random(5)
    for ob in crowd:
        for f in (1, 14, 28):
            ob.location.z = 0.02 * r.random(); ob.keyframe_insert('location', index=2, frame=f)
        ob.keyframe_insert('rotation_euler', index=2, frame=1)
    crowd.sort(key=lambda o: (o.location.x - WALL[0]) ** 2 + (o.location.y - WALL[1]) ** 2)
    n = len(crowd)
    for i, ob in enumerate(crowd):
        CL.look_up([ob], ON + 3 + int(20 * i / n) + r.randint(0, 3), WALL, dur=10)
    # the thread: everyone looks up at the screen except her: she looks at her dad (he looks at the screen)
    g, d = CL.family()
    CL.face(g, (13.6, -40.0)); g.keyframe_insert('rotation_euler', index=2, frame=1)
    CL.face(d, (13.6, -40.0)); d.keyframe_insert('rotation_euler', index=2, frame=1)
    CL.look_up([d], ON + 4, WALL, dur=10)
    g.keyframe_insert('rotation_euler', index=2, frame=ON + 22)
    CL.face(g, CL.DAD); g.keyframe_insert('rotation_euler', index=2, frame=ON + 34)
    CL.night_lights()
