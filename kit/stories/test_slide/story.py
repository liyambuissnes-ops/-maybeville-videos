"""Handling test (Dec 10, step 3): slide_down. A kid slides down the park slide, arms up at the bottom."""
STORY = dict(
    frames=72, samples=12, room='park', variant='sun',
    cast=[dict(id='kid', kind='kid', hair='bowl', outfit='tshirt_shorts', skin='brown', hair_col='black',
               colors=dict(top='#c4532f', print='star', bottom='#2f6b9a'), at=(1.6, 2.0), yaw=0)],
    beats=[dict(f=8, who='kid', do='slide_down', slide='@slide', dur=34)],
    camera=dict(start=(-0.6, -0.9, 1.5), aim=(1.4, 2.0, 0.7), lens=28),
)
