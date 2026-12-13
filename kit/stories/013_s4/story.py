"""013 s4 NOTE (video f265-384): mom seated at the table writes a note (write_note, untested: scanned first). Cut to the
close-up card f57-92 ("You're braver than you think. Love, Mom"), back to her: the note is in the lunchbox, she wipes her eye."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/013/common013.py').read())
kitchen_door()
STORY = dict(
    frames=120, samples=12, room='kitchen_night', variant='night', drop=KDROP,
    props=[dict(fn='IT.letter3', name='note', at='#table+0.0,0.27,0.01', rot=0),
           dict(fn='IT.pen3', name='pen', at='#table+0.15,0.25,0.01', rot=0)],
    cast=[dict(MOM, at='#seat_1+0,0.07,0')],
    beats=[dict(f=-6, who='mom', do='sit_chair', seat_world='#seat_1+0,0.07,0', yaw=0, dur=2),
           dict(f=-4, who='mom', do='expr', name='soft'),
           dict(f=1, who='mom', do='write_note', until=54, pen='@pen', paper='@note'),
           dict(f=96, who='mom', do='hold_back_tears', until=120, side='l')],
    camera=dict(shots=[dict(f=1, start=(0.15, -1.75, 1.3), aim=(-0.6, -0.15, 0.92), lens=30, fstop=4.0, focus='^mom'),
                       dict(f=57, **NOTE_CAM),
                       dict(f=93, start=(0.15, -1.75, 1.3), aim=(-0.6, -0.15, 0.92), lens=30, fstop=4.0, focus=(-0.6, 0.15, 1.15))]),   # fixed focus: a '^mom' focus re-evaluates the camera (kit bug) and the 3rd shot stuck on the card
)


def extra(ctx):
    kitchen_light(); raise_pendant()
    lb = lunchbox(ctx, at=(-0.95, -0.55, 0.75), note=True)
    vis(lb['note'], 93); vis(ctx['objs']['note'], None, 93)
    note_card(ctx)
