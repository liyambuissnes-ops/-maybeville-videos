"""Step-1 check (Dec 9): every phone move, one shot each, joined by tools/join_shots.ps1 -Video test_phone."""
VIDEO = dict(
    shots=['test_phone_scroll', 'test_phone_type', 'test_phone_photo', 'test_show_phone', 'test_phone_drop', 'test_phone_call'],
    text=dict(captions=[dict(text='phone_scroll', start=1, end=48), dict(text='phone_type', start=49, end=96),
                        dict(text='phone_photo', start=97, end=156), dict(text='show_phone', start=157, end=216),
                        dict(text='phone_drop_to_lap', start=217, end=276), dict(text='phone_call', start=277, end=332)],
              label=dict(title='TEST: PHONE MOVES', counts=[[1, '1']], sub='DEC 9'), brand='MAYBEVILLE'),
)
