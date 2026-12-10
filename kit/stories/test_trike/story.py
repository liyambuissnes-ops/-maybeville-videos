"""Handling test (Dec 10, step 3): trike. A toddler pedals a tricycle along the sidewalk (ride_bike, gear=1)."""
STORY = dict(
    frames=96, samples=12, room='street', variant='sun',
    props=[dict(fn='RI.trike3', name='trike', at=(1.4, 1.6, 0.12), paint='#c4322a', s=1.0)],
    cast=[dict(id='tot', kind='toddler', hair='curly', outfit='overalls', skin='brown', hair_col='black',
               colors=dict(top='#e9c46a', bottom='#2f6b9a'), at=(1.4, 1.6), yaw=90)],
    beats=[dict(f=1, who='tot', do='ride_bike', until=96, bike='@trike', path=[(1.4, 1.6), (0.2, 1.75), (-0.8, 1.6)],
                gear=1.0, z=0.12, ramp=24)],
    camera=dict(start=(0.9, -1.6, 0.9), end=(-0.3, -1.6, 0.9), aim=(1.1, 1.65, 0.45), aim_end=(-0.6, 1.65, 0.45), lens=30),
)
