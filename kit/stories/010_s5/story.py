"""010 section 5 (day 14, golden hour): the crossing became one long cafe. Tables in the junction, strangers sitting
across from each other, bunting over the avenue, giant chalk drawings on the asphalt with kids next to them,
people strolling. Dead cars still at the curbs, screens dark."""
TABLES = [(x, y) for y in (-3.4, 3.4) for x in (-15.0, -19.5, -24.0, -28.5)]   # west cross street closed for the tables
STORY = dict(
    frames=120, samples=12, room='downtown', variant='outnight',
    props=[dict(fn='P2.dining_table2', name='tb%d' % k, at=(x, y, 0), w=1.2, d=0.8, wood=('#8a5530', '#9a6a3e')[k % 2])
           for k, (x, y) in enumerate(TABLES)],
    text=dict(captions=[dict(text='strangers became neighbours.', start=1, end=120)],
              label=dict(title='DAYS WITHOUT AI', counts=[[1, '14']]), brand='MAYBEVILLE'),
)


def extra(ctx):
    import math, random, city_life as CL, rk
    G, MT = ctx['G'], ctx['MT']
    CL.screens_mode('off', glow=0.2)
    CL.flow_traffic('car', 1, 120, seed=51, gap=(12, 20), speed=(6.5, 8.0))   # avenue still flows; side streets closed
    spots = []
    for (x, y) in TABLES:
        spots += [(x - 0.78, y, x, y), (x + 0.78, y, x, y)]
    sit = CL.seated('sit', spots, seed=8)
    for k, ob in enumerate(sit):                       # a little life: lean in and back, out of step
        z0 = ob.location.z
        for f in range(1, 121, 8):
            ob.location.z = z0 + 0.03 * math.sin(f * 0.21 + k); ob.keyframe_insert('location', index=2, frame=f)
    R = G.root('fiesta')
    for (y, z) in ((12.0, 6.0), (18.0, 6.4), (-12.0, 6.0), (24.0, 6.6)):
        rk.bunting(R, (-8.6, y, z), (8.6, y + 1.0, z), n=17)
    CR = G.root('chalk')   # chalk + kids get rotated onto the east cross street (closed) below
    ch = lambda h: MT.matte(h, 0.95, name='chalk_' + h.lstrip('#'))
    G.cyl(CR, 'chalk_sun', 1.6, 0.004, ch('#f6c453'), (-3.0, -24.0, 0.003), seg=32)
    for k in range(12):
        a = k * math.pi / 6
        G.box(CR, 'chalk_ray', (0.25, 1.1, 0.004), ch('#f6c453'), (-3.0 + 2.4 * math.cos(a), -24.0 + 2.4 * math.sin(a), 0.003), rot=(0, 0, a + math.pi / 2))
    for k, c in enumerate(('#e9573f', '#f6c453', '#7fd07a', '#6fb0f0', '#b48ae0')):
        G.torus(CR, 'chalk_rainbow', 3.2 - k * 0.38, 0.17, ch(c), (3.0, -30.0, 0.003), scale=(1, 1, 0.02), arc=math.pi)
    for k, (x, y) in enumerate(((-2.6, -32.0), (2.4, -20.0), (0.6, -36.0))):
        G.ball(CR, 'chalk_heart', 0.7, ch('#f2b6c4'), (x - 0.45, y, 0.002), scale=(1, 1, 0.01))
        G.ball(CR, 'chalk_heart', 0.7, ch('#f2b6c4'), (x + 0.45, y, 0.002), scale=(1, 1, 0.01))
        G.box(CR, 'chalk_heart', (1.0, 1.0, 0.004), ch('#f2b6c4'), (x, y - 0.55, 0.003), rot=(0, 0, math.radians(45)))
    for k, (x, y, fx, fy) in enumerate(((-5.2, -24.0, -3.0, -24.0), (-0.6, -26.5, -3.0, -24.0), (5.6, -28.5, 3.0, -30.0), (0.4, -30.0, 3.0, -30.0))):
        kd = CL.tiny_person('kid%d' % k, (x, y, 0), seed=800 + k, kid=True)
        kd.parent = CR
        kd.rotation_euler[2] = math.atan2(fy - y, fx - x) + math.pi / 2
        for f in range(1, 121, 10):
            kd.location.z = -0.25 * (0.5 + 0.5 * math.sin(f * 0.15 + k)); kd.keyframe_insert('location', index=2, frame=f)
    CR.rotation_euler[2] = math.pi / 2   # (x, y) -> (-y, x): drawings land at x 19..37 on the cross street
    CL.sidewalk_walkers('sw', 1, 120, seed=17, lanes=((10.4, 1), (11.7, -1)), gap=(5, 8), speed=0.9)
    # the thread: she draws her own chalk sun on the closed side street, dad stands by
    g, d = CL.family(girl_at=(16.0, -3.6), dad_at=(14.4, -5.4))
    CL.face(g, (16.0, -2.4)); CL.face(d, (16.0, -3.6))
    G.cyl(None, 'girl_sun', 0.5, 0.004, MT.matte('#f6c21a', 0.95, name='chalk_girl'), (16.0, -2.5, 0.003), seg=24)
    for f in range(1, 121, 10):
        g.location.z = -0.22 * (0.5 + 0.5 * math.sin(f * 0.17)); g.keyframe_insert('location', index=2, frame=f)
    CL.night_lights()
