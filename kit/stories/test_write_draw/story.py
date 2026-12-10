"""Items test (Dec 10, step 4 A): write_note (mom) + kid_draw (the boy across the table)."""
STORY = dict(
    frames=110, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='IT.letter3', name='note', at='#table+0.2,0.0,0.01', rot=90),
           dict(fn='IT.pen3', name='pen', at='#table+0.3,0.15,0.01', rot=90),
           dict(fn='IT.letter3', name='drawing', at='#table+-0.22,0.0,0.01', rot=-90, lines=0),
           dict(fn='IT.pen3', name='crayon', at='#table+-0.3,-0.15,0.01', rot=-90, col='#c4322a', crayon=True)],
    cast=[dict(id='mom', kind='woman', hair='bob', outfit='sweater', skin='tan', hair_col='black',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#seat_1'),
          dict(id='boy', kind='kid', hair='bowl', outfit='tshirt', skin='tan', hair_col='black',
               colors=dict(top='#2f6b9a', print='star', bottom='#3a4a5a'), at='#seat_2')],
    beats=[dict(f=-6, who='mom', do='sit_chair', seat_world='#seat_1', dur=2),
           dict(f=-6, who='boy', do='sit_chair', seat_world='#seat_2', dur=2),
           dict(f=1, who='mom', do='write_note', until=106, pen='@pen', paper='@note'),
           dict(f=1, who='boy', do='kid_draw', until=106, crayon='@crayon', paper='@drawing')],
    camera=dict(start=(-0.55, -2.4, 1.6), aim=(-0.55, -0.55, 0.8), lens=30),
)
