"""Handling test (Dec 9): phone_drop_to_lap. Mom reads the lock screen, lowers the phone face down onto her thigh,
lets go, the hand settles on her lap; the phone stays there."""
STORY = dict(
    frames=60, samples=12, room='living', variant='night',
    props=[dict(fn='P.phone', name='phone', at='#seat_3')],
    screens=[dict(on='phone', kind='lock', time='9:14', date='Tuesday, December 9',
                  notes=[dict(title='Leo', text="can't make it home for Christmas. sorry mom")])],
    cast=[dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
               colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf'), at='#seat_2')],
    beats=[dict(f=-40, who='mom', do='sit_chair', seat_world='#seat_2', dur=2),
           dict(f=-24, who='mom', do='phone_scroll', until=200, phone='@phone', flick=60),
           dict(f=14, who='mom', do='phone_drop_to_lap', phone='@phone', face_down=True, dur=18),
           dict(f=1, who='mom', do='expr', name='soft'), dict(f=10, who='mom', do='expr', name='sad'),
           dict(f=34, who='mom', do='look_at', target_world='#window_1+0,0,1.2', dur=14)],
    camera=dict(shots=[dict(f=1, on='mom', size='medium')]),
    light=dict(view_k=4.0),
)
