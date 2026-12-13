"""013 s6a LOOP start (video f457-485): the hallway at night, the boy tiptoes back toward his room with the teddy."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/013/common013.py').read())
STORY = dict(
    frames=29, samples=12, room='hallway', variant='night', scan_ignore=('teddy',),
    cast=[dict(BOY, at=(0.1, 0.0), yaw=160)],
    beats=[dict(f=-4, who='boy', do='expr', eyes='glad', mouth='smile'),
           dict(f=1, who='boy', do='sneak', until=29, path=[(0.1, 0.0), (0.0, 0.45), (-0.15, 0.85)])],
    camera=dict(start=(0.25, -1.6, 1.05), aim=(-0.05, 0.6, 0.6), lens=26, fstop=4.0, focus='^boy'),
)


def extra(ctx):
    hug_teddy(ctx)
