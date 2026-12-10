"""Handling test (Dec 10, step 3): wave_from_car. The kid in the back seat turns to the window and waves."""
STORY = dict(
    frames=72, samples=12, room='car_back', variant='sun',
    cast=[dict(id='kid', kind='kid', hair='pigtails', outfit='hoodie', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#2f6b9a'), at='#back_left', yaw=0)],
    beats=[dict(f=-6, who='kid', do='sit_chair', seat_world='#back_left', dur=2),
           dict(f=6, who='kid', do='wave_from_car', side='l', dur=44)],
    camera=dict(start=(-0.3, -0.35, 1.0), aim=(0.42, 0.55, 0.85), lens=22),
)
