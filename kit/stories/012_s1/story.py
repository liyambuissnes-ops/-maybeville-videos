"""012 s1 (video f1-84): the hook. She holds her phone out toward us, puzzled face behind it; the swipe is already
moving and the old age-7 family photo with Mom's giant teal thumb slides in (continues the swipe that ends s5 = loop)."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
STORY = dict(
    frames=84, samples=12, room='living', variant='day', drop=DROP,
    props=room_props(17) + [dict(fn='P.phone', name='phone', at=(0.3, 0.2, 0.76))],
    cast=family(14) + [dict(TEEN, at=SPOT_TEEN, yaw=0), VIEWER],
    beats=family_beats() + [dict(f=-30, who=['teen', 'viewer'], do='show_phone', phone='@phone', hold=400),
           dict(f=-4, who='teen', do='expr', eyes='worried', mouth='neutral'),
           dict(f=34, who='teen', do='gaze', dx=8, dy=-8), dict(f=58, who='teen', do='gaze', dx=0, dy=0)],
    camera=CLOSE_CAM,
)


def extra(ctx):
    party(ctx['G'], ctx['MT']); hide_person(ctx, 'viewer')
    swipe(ctx['objs']['phone'], photo_png(17), photo_png(7), -12, 10)
