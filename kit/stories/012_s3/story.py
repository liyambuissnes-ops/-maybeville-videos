"""012 s3 (video f217-368): today's birthday. She looks up from the phone toward whoever is taking the picture
(the photographer stays off screen = this camera). A sliver of the 17-candle cake at the bottom."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
EYE = (0.3, -0.25, 1.3)
STORY = dict(
    frames=152, samples=12, room='living', variant='day', drop=DROP,
    props=room_props(17) + [dict(fn='P.phone', name='phone', at=(0.3, 0.2, 0.76))],
    cast=family(14) + [dict(TEEN, at=SPOT_TEEN, yaw=0)],
    beats=family_beats() + [dict(f=-24, who='teen', do='phone_scroll', until=300, phone='@phone', look=False, flick=80),
           dict(f=-4, who='teen', do='look_at', target_world=(0.22, 0.42, 1.15), dur=2),
           dict(f=-4, who='teen', do='expr', eyes='worried', mouth='neutral'), dict(f=-4, who='teen', do='gaze', dx=0, dy=-14),
           dict(f=58, who='teen', do='look_at', target_world=EYE, dur=14),
           dict(f=60, who='teen', do='gaze', dx=0, dy=0), dict(f=84, who='teen', do='expr', name='soft')],
    camera=dict(start=(0.3, -0.75, 1.3), aim=(0.3, 0.72, 1.22), lens=32, fstop=4.0, focus='^teen'),
)


def extra(ctx):
    party(ctx['G'], ctx['MT'])
