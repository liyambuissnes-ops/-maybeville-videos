"""Items test (Dec 10, step 4 A): read_letter (grandma, sofa) + look_at_photo (grandpa, armchair)."""
STORY = dict(
    frames=110, samples=12, room='living', variant='golden',
    props=[dict(fn='IT.letter3', name='letter', at='#table+0.15,0.1,0', rot=-90),
           dict(fn='SC.polaroid', name='photo', at='#table+-0.15,-0.1,0', person=dict(id='kid', kind='kid', hair='pigtails',
                outfit='dress', skin='light', hair_col='auburn', colors=dict(top='#e9c46a', bottom='#e9c46a')))],
    cast=[dict(id='gma', kind='grandma', hair='bun', outfit='cardigan', skin='light', hair_col='white', glasses=True,
               colors=dict(top='#c47a9a', bottom='#4d5d73'), at='#seat_3'),
          dict(id='gpa', kind='grandpa', hair='bald_fringe', outfit='sweater', skin='light', hair_col='white',
               colors=dict(top='#7a6a4a', bottom='#4d5d73'), at='#seat_1')],
    beats=[dict(f=-8, who='gma', do='hold_phone', phone='@letter', style='flat', side='l'),
           dict(f=-8, who='gpa', do='hold_phone', phone='@photo', style='flat'),
           dict(f=-6, who='gma', do='sit_chair', seat_world='#seat_3', dur=2),
           dict(f=-6, who='gpa', do='sit_chair', seat_world='#seat_1', dur=2),
           dict(f=4, who='gma', do='read_letter', until=106, letter='@letter', side='l'),
           dict(f=4, who='gpa', do='look_at_photo', until=106, photo='@photo')],
)
