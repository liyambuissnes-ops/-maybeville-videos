"""010 section 2 (day 1): the frozen rush hour is still there, every car where it stopped. Dead drones on the road,
every screen AI OFFLINE. People stand around in clusters on the corners; a few wander the sidewalks. A cop in the
middle of the crossing waves the traffic on by hand (nothing moves)."""
STORY = dict(
    frames=120, samples=12, jt=0.13, room='downtown', variant='sun',
    cast=[dict(id='cop', kind='man', hair='short', outfit='tshirt', skin='brown', hair_col='black', wear=['cap'],
               colors=dict(top='#2a3550', print='none', bottom='#2a3550', hat='#2a3550'), at=(0.0, 0.0), yaw=0)],
    beats=[
        dict(f=1, who='cop', do='expr', name='worried'),
        dict(f=6, who='cop', do='wave', dur=36, side='r', waves=3),
        dict(f=46, who='cop', do='point', target_world=(-20, 0, 1.0), side='l', dur=10, hold=22),
        dict(f=80, who='cop', do='wave', dur=36, side='r', waves=3),
    ],
    text=dict(captions=[dict(text='no maps. no answers. no help.', start=1, end=120)],
              label=dict(title='DAYS WITHOUT AI', counts=[[1, '1']]), brand='MAYBEVILLE'),
)


def extra(ctx):
    import math, city_life as CL, rooms_city as RC
    CL.screens_mode('error')
    CL.stalled_cars(seed=11, clear=((0, 0, 5.0),))
    for k, (x, y, rz) in enumerate(((-3.6, 9.0, 0.7), (4.2, -9.5, 2.0), (-9.0, -3.0, 1.1), (9.4, 4.0, 2.6))):
        d = RC.drone('dead_drone%d' % k); d.scale = (2.0, 2.0, 2.0); d.location = (x, y, 0.75); d.rotation_euler = (0.3, 0.15, rz)
    # people stand in the dead junction around the cop (nobody knows what to do), others keep walking the sidewalks
    for k, (xa, xb) in enumerate(((-5.0, -1.6), (1.6, 5.0))):
        CL.crowd_spawn('stand%d_' % k, 9, (xa, xb, -3.5, 3.5), seed=40 + k)
    CL.sidewalk_walkers('sw', 1, 120, seed=12, lanes=((10.4, 1), (11.7, -1)), gap=(5, 8), speed=1.1)
    # the thread: same spot, the tablet is dead; she shakes it, then looks up at her dad
    g, d = CL.family()
    CL.held(g, 'tablet_off', (0.32, 0.03, 0.22), '#1e2226', (0, -0.26, 0.95), tilt=-0.5)
    CL.face(g, (13.6, -40.0))
    for f in range(1, 50, 4):
        g.rotation_euler[2] = 0.18 * math.sin(f * 0.9); g.keyframe_insert('rotation_euler', index=2, frame=f)
    CL.face(g, CL.DAD); g.keyframe_insert('rotation_euler', index=2, frame=62)
