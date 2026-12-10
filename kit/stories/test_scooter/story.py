"""Handling test (Dec 10, step 3): ride_scooter. A kid kicks along the sidewalk on a scooter."""
STORY = dict(
    frames=120, samples=12, room='street', variant='sun',
    props=[dict(fn='RI.scooter3', name='scooter', at=(2.4, 1.6, 0.12), paint='#2f9a8a', s=0.85)],
    cast=[dict(id='kid', kind='kid', hair='short', outfit='tshirt_shorts', skin='tan', hair_col='dark_brown',
               colors=dict(top='#c4532f', print='planet', bottom='#3a4a5a'), at=(2.4, 1.6), yaw=90)],
    beats=[dict(f=1, who='kid', do='ride_scooter', until=120, scooter='@scooter', path=[(2.4, 1.6), (0.4, 1.75), (-2.0, 1.6)],
                z=0.12)],
    camera=dict(start=(1.8, -2.2, 1.0), end=(-1.2, -2.2, 1.0), aim=(2.0, 1.65, 0.7), aim_end=(-1.4, 1.65, 0.7), lens=30),
)
