"""Handling test (Dec 9): pick_up_crying_kid -> carry_on_hip. The girl cries in front of mom; mom bends, lifts her
onto her left hip; the crying calms."""
STORY = dict(
    frames=84, samples=12, room='living', variant='day',
    cast=[dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf'), at=(-0.13, -1.55), yaw=90),
          dict(id='girl', kind='toddler', hair='pigtails', outfit='dress', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#e9c46a'), at=(0.25, -1.55), yaw=-90)],
    beats=[dict(f=-4, who='girl', do='look_at', target_world='^mom', dur=1),
           dict(f=4, who=['mom', 'girl'], do='pick_up_crying_kid', dur=42, side='l', hold=36)],
    camera=dict(shots=[dict(f=1, on=['mom', 'girl'], size='two')]),
)
