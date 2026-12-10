"""Acting test (Dec 10, step 4 E): fall_asleep_sitting. Grandpa nods off in the armchair."""
STORY = dict(
    frames=110, samples=12, room='living', variant='golden',
    cast=[dict(id='gpa', kind='grandpa', hair='bald_fringe', outfit='cardigan', skin='light', hair_col='white', glasses=True,
               colors=dict(top='#7a6a4a', bottom='#4d5d73'), at='#seat_1')],
    beats=[dict(f=-6, who='gpa', do='sit_chair', seat_world='#seat_1', dur=2),
           dict(f=4, who='gpa', do='fall_asleep_sitting', until=110)],
    camera=dict(start=(0.9, -2.0, 1.15), aim=(-0.29, -0.83, 0.85), lens=32),
)
