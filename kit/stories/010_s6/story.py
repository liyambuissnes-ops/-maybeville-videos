"""010 section 6 (day 30, night): the screens are dark, but almost every window in the city is lit, and in the near
windows you see families at dinner (warm silhouettes: heads, shoulders, a table, a lamp). The street is nearly
empty: a few people walking home, streetlights on, the bunting still up."""
STORY = dict(
    frames=120, samples=12, room='downtown', variant='dusk',

    text=dict(captions=[dict(text='and every night, everyone came home.', start=1, end=120)],
              label=dict(title='DAYS WITHOUT AI', counts=[[1, '30']]), brand='MAYBEVILLE'),
)


def extra(ctx):
    import math, random, city_life as CL, rooms_city as RC, rk
    G, MT = ctx['G'], ctx['MT']
    CL.screens_mode('off', glow=0.05)
    CL.flow_traffic('car', 1, 120, seed=61, gap=(22, 40), speed=(7.0, 9.0))   # light evening traffic
    R = G.root('fiesta')
    for (y, z) in ((12.0, 6.0), (18.0, 6.4), (-12.0, 6.0), (24.0, 6.6)):
        rk.bunting(R, (-8.6, y, z), (8.6, y + 1.0, z), n=17)
    sil = MT.matte('#3a2418', 0.95, name='silhouette'); rnd = random.Random(30); n = 0
    F = G.root('families')
    for face, c, lit, _ in RC.WINDOWS:
        if not lit or c.z > 45 or c.y > 90 or rnd.random() > 0.6:
            continue
        if face == 'y-':
            pos = lambda u, z: (u, c.y - 0.06, z); along = 'x'
        else:
            sx = 1 if face == 'x+' else -1
            pos = lambda u, z, sx=sx: (c.x + sx * 0.06, u, z); along = 'y'
        uc = c.x if along == 'x' else c.y
        thin = (1, 0.15, 1) if along == 'x' else (0.15, 1, 1)
        tb = (0.9, 0.06, 0.08) if along == 'x' else (0.06, 0.9, 0.08)
        G.box(F, 'sil_table', tb, sil, pos(uc, c.z - 0.5))
        k_ppl = rnd.choice((2, 3, 3, 4))
        for i in range(k_ppl):
            u = uc - 0.45 + 0.9 * (i + 0.5) / k_ppl
            kid = rnd.random() < 0.35
            hr = 0.1 if kid else 0.13; top = c.z - 0.5 + (0.42 if kid else 0.6)
            G.ball(F, 'sil_head', hr, sil, pos(u, top), scale=thin, seg=12, rings=8)
            G.box(F, 'sil_body', (hr * 2.4, 0.04, top - hr - (c.z - 0.5)) if along == 'x' else (0.04, hr * 2.4, top - hr - (c.z - 0.5)),
                  sil, pos(u, (top - hr + c.z - 0.5) / 2))
        n += 1
    print('FAMILY WINDOWS', n)
    walk = []
    for k, (x, y0, y1) in enumerate(((10.2, -8.0, 0.0), (11.3, -8.6, -0.6), (-10.6, 20.0, 12.0), (-10.4, -16.0, -10.0))):
        p = CL.tiny_person('home%d' % k, (x, y0, 0), seed=900 + k); walk.append((p, [(x, y0), (x, y1)]))
    CL.crowd_walk([w[0] for w in walk], [w[1] for w in walk], 1, 120, speed=1.0)
    # the thread: she and her dad walk home past their spot
    g, d = CL.family(girl_at=(13.6, -34.0), dad_at=(14.7, -35.0))
    CL.crowd_walk([g, d], [[(13.6, -34.0), (13.6, -21.0)], [(14.7, -35.0), (14.7, -22.0)]], 1, 120, speed=0.95, seed=9)
