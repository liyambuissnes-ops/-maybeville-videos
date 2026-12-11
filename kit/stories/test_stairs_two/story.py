"""Bug-guard test (Dec 10): dad and a kid climb the 1.04 m stair (single file) written SIDE BY SIDE on purpose.
The runner must put the kid 2 treads behind in dad's lane, and the scan must then read 0 clips / 0 room."""
STORY = dict(
    frames=120, samples=12, room='stairs', variant='day',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown',
               colors=dict(top='#3f6a8a', bottom='#4a4038'), at=(-0.9, -1.4), yaw=180),
          dict(id='kid', kind='kid', hair='bob', outfit='tshirt', skin='light', hair_col='dark_brown',
               colors=dict(top='mustard', bottom='navy'), at=(-0.75, -1.4), yaw=180)],
    beats=[dict(f=1, who='dad', do='stair_climb', until=120, climb=(5, 4, 5), frames_per_step=22),
           dict(f=1, who='kid', do='stair_climb', until=120, climb=(5, 4, 5), frames_per_step=22, lane_x=-0.62)],
)
