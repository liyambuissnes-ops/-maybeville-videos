"""013 s5 TWIST (video f385-456): reverse shot from behind mom toward the hallway: the boy in pajamas peeks around the
doorframe holding his teddy. He was watching the whole time."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/013/common013.py').read())
kitchen_door()
STORY = dict(
    frames=72, samples=12, room='kitchen_night', variant='night', drop=KDROP, scan_ignore=('teddy',),
    props=[dict(fn='IT.letter3', name='note', at='#table+0.0,0.22,0.01', rot=0)],
    cast=[dict(MOM, at='#seat_1+0,0.07,0'), dict(BOY, at=(-2.22, -0.1), yaw=90)],
    beats=[dict(f=-6, who='mom', do='sit_chair', seat_world='#seat_1+0,0.07,0', yaw=0, dur=2),
           dict(f=-4, who='mom', do='expr', name='soft'),
           dict(f=-4, who='boy', do='expr', name='soft'),
           dict(f=-14, who='boy', do='peek', side='l', dur=12, hold=74),
           dict(f=30, who='boy', do='expr', eyes='glad', mouth='smile')],
    camera=dict(start=(0.45, -0.25, 1.3), aim=(-2.1, 0.05, 0.92), lens=30, fstop=4.0, focus='^boy'),
)


def extra(ctx):
    kitchen_light(); raise_pendant()
    lunchbox(ctx, at=(-0.95, -0.55, 0.75), lid_deg=0)
    hug_teddy(ctx)
