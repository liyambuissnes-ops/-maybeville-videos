"""Handling test (Dec 10, step 3): buckle_seatbelt. Mom in the driver seat pulls the belt across and clicks it."""
STORY = dict(
    frames=72, samples=12, room='car_front', variant='sun',
    cast=[dict(id='mom', kind='woman', hair='bob', outfit='sweater', skin='tan', hair_col='black',
               colors=dict(top='#7a3a4a', bottom='#3a4a5a'), at='#driver', yaw=0)],
    beats=[dict(f=-6, who='mom', do='sit_chair', seat_world='#driver+0,0,-0.04', dur=2),
           dict(f=6, who='mom', do='buckle_seatbelt', out='l', dur=44)],
    camera=dict(start=(0.05, -2.0, 1.2), aim=(0.36, -0.75, 0.88), lens=28),
)
