"""010 section 1 (day 0, 8 AM), the 003-style overlook: rush hour. Four lanes of cars + robo-taxis + buses, cross
traffic waiting, 10 delivery drones, crowds walking both sidewalks and waiting on the corners, every screen selling
AI. Frame 66: EVERYTHING FREEZES: traffic brakes dead (cars stop in the crossing), drones lose power and sink,
every screen flips to AI OFFLINE, walkers stop, then the crowd turns to the big screen."""
import random
FREEZE = 48
WALL = (34.0, 31.2)
STORY = dict(
    frames=120, samples=12, room='downtown', variant='sun',
    text=dict(captions=[dict(text='one morning, every AI on Earth stopped.', start=1, end=120)],
              label=dict(title='DAYS WITHOUT AI', counts=[[1, '0']]), brand='MAYBEVILLE'),
)

ADS = [('video_wall', 'wide', dict(mode='ad', brand='NOVA AI', line='your whole day, planned.'))]
_ad = [dict(mode='ad2', brand='ASK ORBI', line='it already knows.'),
       dict(mode='ad', brand='DRIVE-LESS', line='robo-taxi in 2 min', cols=('#3f7a46', '#ffffff', '#ffd84a')),
       dict(mode='ad2', brand='NOVA AI', line='never think twice.', cols=('#7a2a5a', '#ffffff', '#f6c453')),
       dict(mode='ad', brand='SKYDROP', line='delivered by drone', cols=('#c4322a', '#ffffff', '#ffd84a')),
       dict(mode='ad2', brand='ORBI HOME', line='your house, on autopilot', cols=('#2fa89a', '#ffffff', '#ffd84a')),
       dict(mode='ad', brand='NOVA AI', line='always on.')]
for k, nm in enumerate(('e1', 'w1')):
    ADS.append(('scr_' + nm, 'tall' if nm in ('e2', 'w2') else 'wide', _ad[k % len(_ad)]))


def extra(ctx):
    import bpy, screens as SC, city_life as CL, rooms_city as RC
    P2 = ctx['P2']; rnd = random.Random(10)
    for name, dev, spec in ADS:
        ob = bpy.data.objects[name]
        SC.put_screen(ob, SC.screen('billboard', device=dev, **spec), f=1, glow=1.4)
        SC.put_screen(ob, SC.screen('billboard', device=dev, mode='error'), f=FREEZE, glow=1.4)
    # avenue traffic: x<0 toward the camera, x>0 away; every car in a lane has the same speed (no catching up)
    cols = ('#e9c46a', '#e9c46a', '#c4322a', '#2f6b9a', '#3f7a46', '#f4efe2', '#e9a03a', '#5a6070')
    n = 0
    for lane, hd, v, y_first in ((-6.0, -1, 8.0, -24.0), (-2.0, -1, 9.0, -16.0), (2.0, 1, 9.0, 2.5), (6.0, 1, 8.0, -9.0)):
        y = y_first
        while y < 120:
            if rnd.random() < 0.12 and abs(lane) > 5:
                ob = RC.city_bus('bus%d' % n, col=rnd.choice(('#c4532f', '#2f6b9a'))); L = 11.0
            elif rnd.random() < 0.45:
                ob = RC.robo_taxi('taxi%d' % n, stripe=rnd.choice(('#2fa89a', '#e9a03a'))); L = 4.6
            else:
                ob = P2.car2('car%d' % n, (0, 0, 0), 0, None, colour=rnd.choice(cols)); L = 4.6
            CL.drive(ob, lane, hd, y + L / 2, v, 1, 120, stop=FREEZE, brake=7)
            y += L + rnd.uniform(3.0, 7.0); n += 1
    # cross traffic waits at the lights (still), the queue reaches out of frame
    for lane, side in ((-3.5, 1), (3.5, -1)):
        for k in range(6):
            ob = RC.robo_taxi('wait%d_%d' % (side, k)) if k % 2 else P2.car2('wait%d_%d' % (side, k), (0, 0, 0), 0, None, colour=rnd.choice(cols))
            CL.park(ob, side * (16.0 + k * 6.2), lane, 180 if side > 0 else 0)
    # drones: crossing over the avenue at 14-34 m in all directions
    for k in range(10):
        p0 = (rnd.uniform(-30, 30), rnd.uniform(-5, 70), rnd.uniform(14, 34))
        vel = (rnd.uniform(-5, 5), rnd.uniform(-3, 5), 0)
        d = RC.drone('drone%d' % k, box_col=rnd.choice(('#c79a62', '#e9c46a', '#f4efe2')))
        d.scale = (2.6, 2.6, 2.6)
        CL.fly(d, p0, vel, 1, 120, stop=FREEZE, sink=3.0, seed=k)
        CL.spin(d, 1, 120, stop=FREEZE)
    # crowds: walkers in 2 lanes per sidewalk (opposite directions), waiters on the 4 corners
    walkers, paths = [], []
    for sx in (-1, 1):
        for li, (lx, hd) in enumerate(((10.2, 1), (11.5, -1))):
            y = -40.0 + rnd.uniform(0, 3)
            while y < 75:
                ob = CL.tiny_person('walk%d_%d_%d' % (sx, li, len(walkers)), (sx * lx, y, 0), seed=len(walkers) + 7)
                walkers.append(ob); paths.append([(sx * lx, y), (sx * lx, y + hd * 14.0)])
                y += rnd.uniform(4.2, 6.5)
    CL.crowd_walk(walkers, paths, 1, 120, speed=1.3, stop=FREEZE, seed=3)
    waiters = []
    for k, (cx, cy) in enumerate(((10.5, 10.5), (-10.5, 10.5), (10.5, -10.5), (-10.5, -10.5))):
        waiters += CL.crowd_spawn('wait_c%d_' % k, 9, (cx - 2.2, cx + 2.2, cy - 2.2, cy + 2.2), seed=20 + k)
    CL.look_up(walkers + waiters, FREEZE + 10, WALL, dur=14)
    # the thread: the girl in the yellow raincoat, glued to a glowing tablet; it dies at the freeze, she looks at her dad
    import math
    g, d = CL.family()
    CL.face(g, (13.6, -40.0)); g.keyframe_insert('rotation_euler', index=2, frame=1)
    on = CL.held(g, 'tablet_on', (0.32, 0.03, 0.22), '#8fd0ff', (0, -0.26, 0.95), tilt=-0.5, glow=6.0)
    off = CL.held(g, 'tablet_off', (0.32, 0.03, 0.22), '#1e2226', (0, -0.26, 0.95), tilt=-0.5)
    for ob, a, b in ((on, False, True), (off, True, False)):
        ob.hide_render = a; ob.keyframe_insert('hide_render', frame=1)
        ob.hide_render = b; ob.keyframe_insert('hide_render', frame=FREEZE)
    g.keyframe_insert('rotation_euler', index=2, frame=FREEZE + 8)
    CL.face(g, CL.DAD); g.keyframe_insert('rotation_euler', index=2, frame=FREEZE + 18)
