"""Handling test (Dec 9, step 3): drive. Dad drives (car_front, day): a gentle left curve, back straight, a glance at
the rear-view mirror. Seen through the windshield. The cabin is tight for a grown man (roof 1.28 m): he sits 6 cm
down in the cushion (#driver-z 0.06) so his head clears the roof."""
STORY = dict(
    frames=96, samples=12, room='car_front', variant='sun',
    cast=[dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='light', hair_col='brown',
               colors=dict(top='#2f6b9a', bottom='#3a4a5a'), at='#driver', yaw=0)],
    beats=[dict(f=-6, who='dad', do='sit_chair', seat_world='#driver+0,0,-0.06', dur=2),
           dict(f=1, who='dad', do='drive', until=96, steer=[(20, 0), (44, 35), (70, 0)], mirror=[74])],
    camera=dict(start=(0.05, -2.0, 1.2), aim=(0.34, -0.75, 0.92), lens=28),   # outside, through the windshield
)
