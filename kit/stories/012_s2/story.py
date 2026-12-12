"""012 s2 (video f85-216): one straight-on screen insert. Age-7 photo, then a cut to age 10: candles and smile change,
the teal thumb stays in the same corner."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
STORY = dict(
    frames=132, samples=12, room='living', variant='day', drop=DROP,
    props=room_props(17) + [dict(fn='P.phone', name='phone', at=(0.3, 0.2, 0.76))],
    cast=[dict(TEEN, at=SPOT_TEEN, yaw=0)],
    beats=[dict(f=-24, who='teen', do='phone_scroll', until=300, phone='@phone', flick=60)],
    camera=dict(shots=[dict(f=1, insert='phone', dist=0.17)]),
)


def extra(ctx):
    import screens as SC
    party(ctx['G'], ctx['MT'])
    SC.put_screen(ctx['objs']['phone'], photo_png(7), f=1)
    SC.put_screen(ctx['objs']['phone'], photo_png(10), f=62)
