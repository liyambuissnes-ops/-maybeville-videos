"""Items test (Dec 10, step 4 A): sweep (dad) + water_plant (mom, plant on the counter)."""
STORY = dict(
    frames=110, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='IT.broom3', name='broom', at='#pair_a+0.25,0.1,0'),
           dict(fn='IT.watering_can3', name='can', at='#top_1+-0.35,-0.05,0', rot=90),
           dict(fn='P.plant', name='herbs', at='#top_1')],
    cast=[dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='light', hair_col='brown',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#pair_a'),
          dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#4d5d73'), at=(0.2, 0.72), yaw=180)],
    beats=[dict(f=1, who='dad', do='sweep', until=106, broom='@broom'),
           dict(f=4, who='mom', do='water_plant', can='@can', plant='#top_1+0,0,0.12')],
)
