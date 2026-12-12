"""012 s5b (video f484-528 = local f52-96 of section 5): the loop ending, built exactly like s1 (same single camera,
same people, no Mom) so the seam into frame 1 matches. She holds the new photo out to us, smiles, then swipes at f84
(= video f516) and the old thumb photo slides in. Rendered as ('012_s5b', 52, 96) in video.py."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
CUT = 52
STORY = dict(
    frames=96, samples=12, room='living', variant='day', drop=DROP,
    props=room_props(17) + [dict(fn='P.phone', name='phone', at=(0.3, 0.2, 0.76))],
    cast=family(14) + [dict(TEEN, at=SPOT_TEEN, yaw=0), VIEWER],
    beats=family_beats() + [dict(f=CUT - 22, who=['teen', 'viewer'], do='show_phone', phone='@phone', hold=400),
                            dict(f=-4, who='teen', do='expr', name='soft'),
                            dict(f=CUT + 30, who='teen', do='expr', eyes='worried', mouth='neutral')],
    camera=CLOSE_CAM,
)


def extra(ctx):
    party(ctx['G'], ctx['MT']); hide_person(ctx, 'viewer')
    swipe(ctx['objs']['phone'], photo_png(17), photo_png(7), 84, 106)
