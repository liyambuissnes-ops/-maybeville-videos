"""012 s4 (video f369-432): the reveal. Cut across the cake to Mom lining up the photo with her own phone; her teal
thumbnail on the phone, just below her eyes."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
STORY = dict(
    frames=64, samples=12, room='living', variant='day', drop=DROP,
    props=room_props(17) + [dict(fn='P.phone', name='mphone', at=(0.3, -0.5, 0.76), case='#1b1d21'),
                            dict(fn='P.phone', name='phone', at=(0.3, 0.2, 0.76))],
    cast=[dict(TEEN, at=SPOT_TEEN, yaw=0), dict(MOM, at=(0.88, -0.42), yaw=-145)],
    beats=[dict(f=-24, who='teen', do='hold_phone', phone='@phone'),
           dict(f=-10, who='mom', do='phone_photo', phone='@mphone', at='^teen', dur=12, hold=70, shots=2),
           dict(f=-4, who='mom', do='expr', name='smile')],
    camera=dict(start=(0.05, 0.45, 1.4), aim=(0.88, -0.42, 1.35), lens=26, fstop=4.0, focus='^mom'),
)


def extra(ctx):
    party(ctx['G'], ctx['MT']); teal_nail(ctx)
