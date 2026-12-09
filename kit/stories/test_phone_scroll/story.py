"""Handling test (Dec 9): phone_scroll. Mom on the sofa at night scrolls a long chat (the screen scrolls), then a cut
to the screen insert shot (full-frame phone in her hand) so the words read."""
MOM = dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown',
           colors=dict(top='#b8573a', bottom='#4d5d73', accent='#efe4cf', shoe='#5b3b28'), at='#seat_2')

STORY = dict(
    frames=48, samples=12,
    room='living', variant='night',
    props=[dict(fn='P.phone', name='phone', at='#seat_3')],
    screens=[dict(on='phone', kind='chat', name='Leo', sub='last seen 9:12 PM', day='Today', scroll=(1, 48),
                  msgs=[dict(me=True, text='did you get there ok?', time='6:02 PM'), dict(me=True, text='call me when you land'),
                        dict(me=False, text='landed!! sorry phone died'), dict(me=True, text='oh thank god', emoji='heart'),
                        dict(me=False, text='the dorm is tiny lol'), dict(me=False, text='miss your cooking already'),
                        dict(me=True, text='i will send you the soup recipe'), dict(me=False, emoji='smile'),
                        dict(me=True, text='goodnight sweetheart', time='9:10 PM')], read='Read 9:12 PM')],
    cast=[MOM],
    beats=[
        dict(f=-40, who='mom', do='sit_chair', seat_world='#seat_2', dur=2),
        dict(f=-24, who='mom', do='phone_scroll', until=200, phone='@phone'),
        dict(f=1, who='mom', do='expr', name='soft'),
        dict(f=30, who='mom', do='expr', name='smile'),
    ],
    camera=dict(shots=[dict(f=1, on='mom', size='medium'), dict(f=25, insert='phone')]),
    light=dict(view_k=4.0),
)
