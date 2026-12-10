"""Acting test (Dec 10, step 4 E): sleep_on_couch. Dad asleep on the sofa under a throw."""
STORY = dict(
    frames=72, samples=12, room='living', variant='night',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown',
               colors=dict(top='#2f6b9a', bottom='#3a4a5a'), at='#seat_3')],
    beats=[dict(f=1, who='dad', do='sleep_on_couch', until=72, couch_top=(1.35, 0.4, 0.55), yaw=0)],   # middle of the sofa (seats y 0.05..0.77)
    light=dict(view_k=4.0),
)
