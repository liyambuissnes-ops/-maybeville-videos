"""Items test (Dec 10, step 4 A): carry_plate + set_plate_down + slide_plate. Mom carries pancakes from the counter to
the table, sets them down, slides the plate across to the boy."""
STORY = dict(
    frames=150, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='P.plate_food', name='plate', at='#top_1+-0.2,-0.15,0')],
    cast=[dict(id='mom', kind='woman', hair='bun', outfit='sweater', skin='tan', hair_col='black',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at=(0.2, 0.6), yaw=180),
          dict(id='boy', kind='kid', hair='bowl', outfit='tshirt', skin='tan', hair_col='black',
               colors=dict(top='#2f6b9a', print='star', bottom='#3a4a5a'), at='#seat_2')],
    beats=[dict(f=-6, who='boy', do='sit_chair', seat_world='#seat_2', dur=2),
           dict(f=1, who='mom', do='carry_plate', until=70, plate='@plate', path=[(0.2, 0.6), (0.05, 0.1), (-0.1, -0.45)]),
           dict(f=74, who='mom', do='set_plate_down', plate='@plate', spot='#table+0.2,0.1,0'),
           dict(f=100, who='mom', do='slide_plate', plate='@plate', to='#table+-0.3,0.1,0')],
)
