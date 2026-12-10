"""Handling test (Dec 9, step 3): ride_bike. A kid rides a kid-size bike along the sidewalk (y 0.86-2.46, top z 0.12),
a gentle S-curve; the camera trucks along with him."""
STORY = dict(
    frames=120, samples=12, room='street', variant='sun',
    cast=[dict(id='kid', kind='kid', hair='short', outfit='tshirt_shorts', skin='tan', hair_col='dark_brown',
               colors=dict(top='#e9c46a', print='star', bottom='#2f6b9a'), at=(2.2, 1.5), yaw=90)],
    beats=[],
    camera=dict(start=(1.7, -2.3, 1.0), end=(-1.7, -2.3, 1.0), aim=(2.0, 1.6, 0.75), aim_end=(-2.0, 1.6, 0.75), lens=30),   # truck with him
)

PATH = [(2.2, 1.5), (0.7, 1.85), (-0.8, 1.5), (-2.2, 1.75)]


def extra(ctx):
    import riding as RI
    bike = RI.bike3('bike', loc=(PATH[0][0], PATH[0][1], 0.12), paint='#c4532f', s=0.72)
    ctx['objs']['bike'] = bike
    RI.ride_bike(ctx['cast']['kid'], 1, 120, bike, PATH, ramp=20, z=0.12)
