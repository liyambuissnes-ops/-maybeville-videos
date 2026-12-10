"""Items test (Dec 10, step 4 A): flip_pancake (dad at the stove) + fold_laundry (grandma at the table)."""
STORY = dict(
    frames=110, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='IT.pan3', name='pan', at='#top_1+-0.1,-0.25,0.0', rot=180),
           dict(fn='IT.towel3', name='towel', at='#table+0,-0.52,0', s=0.6)],   # hand towel, near the table's end
    cast=[dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='light', hair_col='brown',
               colors=dict(top='#2f6b9a', bottom='#3a4a5a'), at=(0.35, 0.45), yaw=180),
          dict(id='gma', kind='grandma', hair='bun', outfit='cardigan', skin='light', hair_col='white',
               colors=dict(top='#c47a9a', bottom='#4d5d73'), at=(-0.55, -1.52), yaw=180)],     # at the table's short end (top x -0.95..-0.15, y -1.25..0.15)
    beats=[dict(f=4, who='dad', do='flip_pancake', pan='@pan'),
           dict(f=4, who='gma', do='fold_laundry', towel='@towel')],
)
