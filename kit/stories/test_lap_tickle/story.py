"""Handling test (Dec 9): sit_on_lap + tickle. Dad in the armchair, the toddler sits on his lap (his arms round her),
then he tickles her ribs and she laughs."""
STORY = dict(
    frames=84, samples=12, room='living', variant='golden',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='tan', hair_col='brown', beard=True,
               colors=dict(top='#3f5f62', bottom='#4d4a44'), at='#seat_1'),
          dict(id='kid', kind='toddler', hair='curly', outfit='overalls', skin='tan', hair_col='dark_brown',
               colors=dict(top='#e9c46a', bottom='#2f6b9a'), at='#seat_1')],
    beats=[dict(f=-40, who='dad', do='sit_chair', seat_world='#seat_1', dur=2),
           dict(f=-20, who=['dad', 'kid'], do='sit_on_lap', until=26),
           dict(f=30, who=['dad', 'kid'], do='tickle', until=80)],
    camera=dict(shots=[dict(f=1, on=['dad', 'kid'], size='two')]),
)
