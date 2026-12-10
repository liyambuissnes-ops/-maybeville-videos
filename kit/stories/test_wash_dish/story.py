"""Items test (Dec 10, step 4 A): wash_dish. Grandpa washes a plate at the counter."""
STORY = dict(
    frames=100, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='P.plate_food', name='dish', at='#top_1+-0.25,-0.15,0', food='none')],
    cast=[dict(id='gpa', kind='grandpa', hair='bald_fringe', outfit='sweater', skin='light', hair_col='white',
               colors=dict(top='#7a6a4a', bottom='#4d5d73'), at=(0.3, 0.66), yaw=180)],
    beats=[dict(f=1, who='gpa', do='wash_dish', until=96, dish='@dish', sink='#top_1+0,-0.05,-0.05')],
)
