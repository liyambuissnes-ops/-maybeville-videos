"""Acting test (Dec 10, step 4 E): wait_by_window + check_watch + sigh. Mom waits up at the night window."""
STORY = dict(
    frames=120, samples=12, room='living', variant='night',
    cast=[dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf'), at='#window_1', yaw=180)],
    beats=[dict(f=1, who='mom', do='wait_by_window', until=70, window='#window_1+0,0.25,1.5', side='r'),
           dict(f=76, who='mom', do='check_watch', side='l')],
    camera=dict(start=(0.95, -0.85, 1.35), aim=(-0.15, 0.7, 1.3), lens=28),
    light=dict(view_k=4.0),
)
