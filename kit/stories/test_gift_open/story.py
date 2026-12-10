"""Items test (Dec 10, step 4 A): unwrap_gift. The girl on the floor opens her present."""
STORY = dict(
    frames=84, samples=12, room='living', variant='golden',
    props=[dict(fn='P3.gift', name='gift', at='#pair_b+0,-0.35,0', col='#c4322a')],
    cast=[dict(id='girl', kind='kid', hair='pigtails', outfit='dress', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#e9c46a'), at='#pair_b', yaw=0)],
    beats=[dict(f=-8, who='girl', do='kneel', dur=4), dict(f=10, who='girl', do='unwrap_gift', gift='@gift')],
)
