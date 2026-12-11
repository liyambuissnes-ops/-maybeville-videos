"""Bug-guard test (Dec 10, step 5): kid on dad's shoulders, cheers (her body vs his head)."""
STORY = dict(
    frames=96, samples=12, room='living', variant='day',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown',
               colors=dict(top='#3f6a8a', bottom='#4a4038'), at=(0.4, -1.5), yaw=0),
          dict(id='kid', kind='kid', hair='pigtails', outfit='tshirt', skin='light', hair_col='dark_brown',
               colors=dict(top='mustard', bottom='navy'), at=(0.4, -1.0))],
    beats=[dict(f=1, who=['dad', 'kid'], do='shoulder_ride', until=96, cheer=(30, 70))],
)
