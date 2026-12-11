"""Bug-guard test (Dec 10, step 5): dad kneels and hugs his daughter (kid head vs adult head)."""
STORY = dict(
    frames=72, samples=12, room='living', variant='day',
    cast=[dict(id='dad', kind='man', hair='short', outfit='sweater', skin='light', hair_col='brown',
               colors=dict(top='#3f6a8a', bottom='#4a4038'), at=(0.165, -1.61), yaw=90),
          dict(id='girl', kind='kid', hair='pigtails', outfit='dress', skin='light', hair_col='dark_brown',
               colors=dict(top='#d9748a', bottom='#d9748a'), at=(0.585, -1.61), yaw=-90)],
    beats=[dict(f=6, who=['dad', 'girl'], do='hug', dur=14, hold=40, a_kneels=True)],
)
